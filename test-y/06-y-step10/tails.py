"""Independent wall and thread CPU clock diagnostic around each storage operation."""
from pathlib import Path
import resource
import sys
import time

path = Path(__file__).resolve().parent / "driver" / "production.py"
sys.path.insert(0, str(path.parent))
sys.argv = [str(path), "rust"]
program = path.read_text()
data = []
collections = []


def mark():
    cpu = time.thread_time_ns()
    now = time.perf_counter_ns()
    usage = resource.getrusage(resource.RUSAGE_THREAD)
    return now, cpu, usage.ru_nvcsw, usage.ru_nivcsw, usage.ru_minflt, len(collections)


def record(mode, i, stamps):
    for op, a, b in zip(("reserve", "storage", "finish", "ordered"),
                        stamps[:3] + stamps[4:5], stamps[1:4] + stamps[5:], strict=True):
        data.append([mode, i, op] + [j-k for k,j in zip(a,b,strict=True)])


for j in range(6):
    old = f"t{j}=time.perf_counter()"
    assert program.count(old) == 1
    program = program.replace(old, f"s{j}=mark();{old}")
key = "            del objs"
assert program.count(key) == 1
program = program.replace(key, "            record(mode,i,[s0,s1,s2,s3,s4,s5])\n" + key)
import gc
gc.callbacks.append(lambda phase, info: collections.append(phase))
exec(compile(program, str(path), "exec"), dict(__name__="__main__", __file__=str(path), mark=mark, record=record))
assert len(data) == 2400
for row in data:
    print("TRACE", *row)
