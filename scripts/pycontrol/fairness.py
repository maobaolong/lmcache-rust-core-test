"""Non-scoring diagnostic. Report per-worker progress under the public read driver."""
import sys,time,random,threading,resource,json,argparse
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,str(Path(__file__).resolve().parent/'runner'))
import production_keys as d
p=argparse.ArgumentParser()
d.driver._add_run_args(p)
a=p.parse_args([])
a.objects=64000
j=d._ManagerRun(a)
j._fill()
m=j.manager
keys=[j._keys(j.work.fill_batch(i*1000)) for i in range(16)]
for _ in range(5):
 for b in keys:
    m.reserve_read(b);m.touch_keys(b);m.unsafe_read(b);m.finish_read(b)
clock=time.perf_counter_ns
cs=lambda:resource.getrusage(resource.RUSAGE_THREAD).ru_nvcsw
for nt in (1,2,4,8,16):
 def start():
    global deadline
    deadline=clock()+2_000_000_000
 barrier=threading.Barrier(nt,action=start)
 def worker(t):
    rng=random.Random(t)
    samples=[]
    barrier.wait()
    c=cs()
    last=deadline-2_000_000_000
    while clock()<deadline:
        b=keys[rng.randrange(16)]
        m.reserve_read(b);m.touch_keys(b);m.unsafe_read(b);f=m.finish_read(b)
        assert len(f)==1000 and all(v is d.L1Error.SUCCESS for v in f.values())
        now=clock();samples.append(now-last);last=now
    return cs()-c,samples
 with ThreadPoolExecutor(max_workers=nt) as pool:
    rows=list(pool.map(worker,range(nt)))
 times=sorted(sum((x[1]for x in rows),[]))
 print(json.dumps(dict(workers=nt,calls=[len(r[1])for r in rows],switches=sum(x[0] for x in rows),p50_ms=times[len(times)//2]/1e6,p99_ms=times[len(times)*99//100]/1e6,max_ms=times[-1]/1e6)))
j.manager.close()
