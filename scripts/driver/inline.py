"""Additional production-path timings. No changes to the public driver."""
import argparse,json,random,sys,time,gc
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent/'runner'))
import production_keys as k
from lmcache.v1.distributed.config import get_arg_parser, parse_args_to_config
from lmcache.v1.distributed.storage_manager import StorageManager

p=argparse.ArgumentParser()
k.driver._add_run_args(p)
a=p.parse_args([])
job=k._ManagerRun(a)
job.manager.close()
settings=dict(type="DRAM",tag="ordered",implementation=sys.argv[1],
    size_gb=(a.objects+2*a.batch)*k.baseline._OBJECT_BYTES/(1<<30),
    eviction={"trigger_watermark":1.0},use_lazy=False,align_bytes=k.baseline._OBJECT_BYTES)
config=parse_args_to_config(get_arg_parser().parse_args(
    ["--eviction-policy","noop","--l1-manager",json.dumps(settings)]))
s=StorageManager(config)
(job.manager,)=s.l1_managers()
l=job.manager
from lmcache.v1.multiprocess.modules.server_transfer import InlineTransferStrategy
from inline61 import Consumer61
import torch,inspect
consumer=InlineTransferStrategy(s)
if hasattr(consumer,'_read_group'):
    assert inspect.getsource(consumer._read_group).strip()==inspect.getsource(Consumer61._read_group).strip()
    copy_group=consumer._read_group
else:
    # #59 uses an aliasing context. Use exactly the #61 copy operation for comparability.
    copy_group=Consumer61._read_group.__get__(consumer)
result={}
try:
    for start in range(0,a.objects,a.batch):
        keys=job._keys(job.work.fill_batch(start))
        reserved=l.reserve_write(keys,job.flags,k.baseline._LAYOUT)
        for i,(code,obj) in enumerate(reserved.values()):
            assert code is k.L1Error.SUCCESS and obj is not None
            obj.tensor.fill_(start+i)
        finished=l.finish_write(keys)
        assert len(finished)==a.batch and all(v is k.L1Error.SUCCESS for v in finished.values())
        del obj,reserved,finished
    job._check_occupancy()
    rng=random.Random(a.seed)
    for mode in ('random','overlapping'):
        banks=[job._keys(job.work.fill_batch(a.objects//2+i*a.batch)) for i in range(k.driver.OVERLAP_BATCHES)]
        samples={'clone and finish':[], 'inline cycle':[]}
        for i in range(a.calls):
            start=rng.randrange(a.objects//2,a.objects-a.batch) if mode=='random' else a.objects//2+(i%len(banks))*a.batch
            keys=job._keys(job.work.fill_batch(start)) if mode=='random' else banks[i%len(banks)]
            owners=dict.fromkeys(keys,l.l1_manager_id)
            t0=time.perf_counter()
            hits=l.reserve_prefetch_hits(keys,1)
            t1=time.perf_counter()
            chunks=copy_group(keys,owners)
            t2=time.perf_counter()
            assert chunks and len(chunks)==len(hits)==a.batch
            assert torch.equal(torch.stack(chunks),torch.arange(start,start+a.batch,dtype=torch.float32)[:,None].expand(-1,16))
            if hasattr(l,'read_locked_views'):assert l.read_locked_views(keys) is None
            samples['clone and finish'].append(t2-t1)
            samples['inline cycle'].append(t2-t0)
            del chunks
        for label,v in samples.items():
            result[mode+' '+label]=dict(k.driver._summary_ms(v),p99_ms=k.driver._percentile(sorted(v),.99)*1000)
    job._check_occupancy()
    print(json.dumps(result))
finally:
    s.close()
