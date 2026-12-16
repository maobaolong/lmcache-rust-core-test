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
result={}
try:
    job._fill()
    job._check_occupancy()
    rng=random.Random(a.seed)
    for mode in ('random','overlapping'):
        banks=[job._keys(job.work.fill_batch(a.objects//2+i*a.batch)) for i in range(k.driver.OVERLAP_BATCHES)]
        samples={'reserve':[], 'storage':[], 'finish':[], 'cycle':[]}
        if hasattr(l,'read_locked_views'):
            samples['ordered']=[]
        for i in range(a.calls):
            keys=job._keys(job.work.fill_batch(rng.randrange(a.objects//2,a.objects-a.batch))) if mode=='random' else banks[i%len(banks)]
            owners=dict.fromkeys(keys,l.l1_manager_id)
            t0=time.perf_counter()
            hits=l.reserve_prefetch_hits(keys,1)
            t1=time.perf_counter()
            with s.read_prefetched_results(keys,owners) as objs:
                pass
            t2=time.perf_counter()
            s.finish_read_prefetched(keys,l1_owners=owners)
            t3=time.perf_counter()
            assert objs and len(objs)==len(hits)==a.batch
            assert all(x is not None for x in objs)
            samples['reserve'].append(t1-t0)
            samples['storage'].append(t2-t1)
            samples['finish'].append(t3-t2)
            samples['cycle'].append(t3-t0)
            if 'ordered' in samples:
                assert l.read_locked_views(keys) is None
                assert len(l.reserve_prefetch_hits(keys,1))==a.batch
                t4=time.perf_counter()
                views=l.read_locked_views(keys)
                t5=time.perf_counter()
                assert views and len(views)==a.batch
                assert all(x.data_ptr==y.data_ptr for x,y in zip(views,objs))
                s.finish_read_prefetched(keys,l1_owners=owners)
                samples['ordered'].append(t5-t4)
                del views
            del objs
        for label,v in samples.items():
            result[mode+' '+label]=dict(k.driver._summary_ms(v),p99_ms=k.driver._percentile(sorted(v),.99)*1000)
    job._check_occupancy()
    print(json.dumps(result))
finally:
    s.close()
