import sys,os,time,argparse,gc,json,collections,random
from pathlib import Path
sys.path.insert(0,str(Path('driver/runner' if os.environ['LANE']=='step7' else 'backend7/runner').resolve()))
import production_keys as k
p=argparse.ArgumentParser()
k.driver._add_run_args(p)
a=p.parse_args([])
j=k._ManagerRun(a)
j._fill()
counts=collections.Counter()
def record(phase,info):
 if phase=='start':
    f=sys._getframe(1)
    while f and f.f_code.co_name not in ('_latency','_point','worker','_fill'):
        f=f.f_back
    if f:counts[(f.f_lineno,info['generation'])]+=1
gc.callbacks.append(record)
s=j._latency()
gc.callbacks.remove(record)
print('latency',s['unsafe_read'],counts)
counts.clear()
k.driver._gc()
gc.callbacks.append(record)
lookup=j._keys(j.work.hashes[(a.objects // 2) * a.hash_len:])
for th in (1,2,4,8):
 counts.clear()
 point,_=j._point(lookup,'disjoint',th,0)
 print(th,point['gc_seconds'],point['keys_per_s'],counts)
gc.callbacks.remove(record)
j.manager.close()
