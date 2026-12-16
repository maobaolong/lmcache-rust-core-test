"""Additional production-path timings. No changes to the public driver."""
import argparse,json,random,sys,time,gc
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent/'runner'))
import production_keys as k
from lmcache.v1.distributed.config import get_arg_parser, parse_args_to_config
from lmcache.v1.distributed.storage_manager import StorageManager

p=argparse.ArgumentParser()
k.driver._add_run_args(p)
a=p.parse_args(sys.argv[2:])
job=k._ManagerRun(a)
job.manager.close()
settings=dict(type="DRAM",tag="ordered",implementation=sys.argv[1],
    size_gb=(a.objects+2*a.batch)*k.baseline._OBJECT_BYTES/(1<<30),
    eviction={"trigger_watermark":1.0},use_lazy=False,align_bytes=k.baseline._OBJECT_BYTES)
stage=0 if sys.argv[1]=='python' else 7
if stage: settings["eviction_implementation"]="rust"
flags=[]
if stage>=5:flags += ['--storage-controllers','rust']
if stage>=6:flags += ['--storage-manager','rust']
if stage==7:flags += ['--native-request-keys']
config=parse_args_to_config(get_arg_parser().parse_args(
    ["--eviction-policy","LRU","--l1-manager",json.dumps(settings),*flags]))
assert getattr(config,'controller_implementation','python')==('rust' if stage>=5 else 'python')
assert getattr(config,'storage_implementation','python')==('rust' if stage>=6 else 'python')
assert getattr(config,'native_request_keys',False)==(stage==7)
s=StorageManager(config)
(job.manager,)=s.l1_managers()
l=job.manager
assert isinstance(l,k.DramL1Manager if sys.argv[1]=="python" else k.RustDramL1Manager)
from lmcache.v1.distributed.api import ipc_key_to_object_keys, DEFAULT_SHARD_REPLICATION_DESC, _lookup_kv_ranks
from lmcache.v1.common.custom_types import IPCCacheServerKey
import torch
if stage==7:
    from lmcache.v1.distributed.api import ipc_key_to_native_batch
    assert s.native_request_read_l1() is l
def packet(start,seq):
    packed=job.work.fill_batch(start)
    return IPCCacheServerKey(k._MODEL,1,None,b'',0,a.batch*256,str(seq),chunk_hashes=packed)
def decode(msg):
    return ipc_key_to_object_keys(msg,msg.split_chunk_hashes(),[0],DEFAULT_SHARD_REPLICATION_DESC)[0]
clock=time.perf_counter
def cycle(msg):
    t0=clock()
    if stage==7:
        keys=ipc_key_to_native_batch(msg,msg.chunk_hashes,0,a.batch,0,_lookup_kv_ranks(msg,1,1))
        assert not keys.has_duplicates()
        t1=clock()
        deadline=time.monotonic()+l.config.read_ttl_seconds
        native_deadline=l.new_native_read_deadline()
        hits=l.lookup_native_prefix(keys,0)
        t2=clock()
        objs=l.read_native_batch(keys,deadline,native_deadline)
        t3=clock()
    else:
        keys=decode(msg)
        t1=clock()
        result=l.reserve_read(keys)
        held=[key for key,(code,_) in result.items() if code is k.L1Error.SUCCESS]
        hits=len(held)
        l.track_prefetch_locked(held)
        l.touch_keys(held)
        del result
        t2=clock()
        rows=l.unsafe_read(keys)
        objs=[v for code,v in rows.values() if code is k.L1Error.SUCCESS]
        del rows
        t3=clock()
    assert hits==a.batch and objs and len(objs)==a.batch
    views=[v.tensor.cpu() for v in objs]
    t4=clock()
    if stage==7:
        l.finish_native_read(keys,deadline,native_deadline)
    else:
        finished=l.finish_read(keys)
        assert len(finished)==a.batch and all(v is k.L1Error.SUCCESS for v in finished.values())
    t5=clock()
    return views,[t1-t0,t2-t1,t3-t2,t4-t3,t5-t4,t5-t0]
try:
    for start in range(0,a.objects,a.batch):
        batch=decode(packet(start,start))
        reserved=l.reserve_write(batch,job.flags,k.baseline._LAYOUT)
        for i,(code,obj) in enumerate(reserved.values()):
            assert code is k.L1Error.SUCCESS
            obj.tensor.fill_(start+i)
        finished=l.finish_write(batch)
        assert len(finished)==a.batch and all(x is k.L1Error.SUCCESS for x in finished.values())
        del obj,batch,reserved,finished
    job._check_occupancy()
    rng=random.Random(a.seed)
    output={}
    for mode in ['random','overlapping']:
        data=[]
        for i in range(a.calls):
            start=rng.randrange(a.objects//2,a.objects-a.batch) if mode=='random' else a.objects//2+(i%16)*a.batch
            msg=packet(start,i)
            views,row=cycle(msg)
            assert torch.equal(torch.stack(views),torch.arange(start,start+a.batch,dtype=torch.float32)[:,None].expand(-1,16))
            assert l.get_prefetch_locked_bytes()==0
            del views
            data.append(row)
        for key,times in zip(['decode','reserve','read','views','finish','cycle'],zip(*data)):
            output[mode+' '+key]=dict(k.driver._summary_ms(times),p99_ms=k.driver._percentile(sorted(times),.99)*1000)
    job._check_occupancy()
    print(json.dumps(output))
finally:
    s.close()
