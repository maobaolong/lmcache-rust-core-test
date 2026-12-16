import argparse,gc,sys,os
from pathlib import Path
sys.path.insert(0,str(Path('driver/runner' if os.environ['LANE']=='step7' else 'backend7/runner').resolve()))
import production_keys as k
p=argparse.ArgumentParser()
k.driver._add_run_args(p)
a=p.parse_args([])
a.objects=64000
j=k._ManagerRun(a)
m=j.manager
j._fill()
keys=j._keys(j.work.fill_batch(1000))
# Diagnostics only, independent of the timed driver.
def count(label):
 print(label, gc.get_count(),[type(o).__name__ for o in gc.get_referents(keys[0])])
for i in range(5):
 m.reserve_read(keys);m.unsafe_read(keys);m.finish_read(keys)
keys=j._keys(j.work.fill_batch(3000))
gc.disable()
count('cold')
r=m.reserve_read(keys);count('r')
m.touch_keys(keys);count('t')
u=m.unsafe_read(keys);count('u')
f=m.finish_read(keys);count('f')
del r,u,f
count('released')
keys=j._keys(j.work.write_hashes(0),9999)
count('w0')
w=m.reserve_write(keys,j.flags,k.baseline._LAYOUT);count('w1')
f=m.finish_write(keys);count('w2')
del w,f
count('end')
gc.enable()
m.close()
