"""Record diagnostic batch clocks outside the stock inline measurements."""

import ctypes
import json
import gc
from pathlib import Path
import resource
import sys
import time

p = Path(__file__).resolve().parent
lane = sys.argv[1]
base = p / ("backend7" if lane == "old" else "candidate")
path = base / "inline.py"
source = path.read_text()
sys.path.insert(0, str(base))
sys.argv = [str(path), "rust"]
cpu = ctypes.CDLL(None).sched_getcpu
data = []
collections = [0, 0, 0]


def record_gc(phase, info):
    if phase == "start":
        record_gc.start = time.perf_counter_ns()
    else:
        collections[info["generation"]] += time.perf_counter_ns() - record_gc.start


def start_batch():
    global counters
    c = cpu()
    f = f"/sys/devices/system/cpu/cpu{c}/cpufreq/scaling_cur_freq"
    mhz = int(Path(f).read_text()) / 1000
    r = resource.getrusage(resource.RUSAGE_THREAD)
    counters = (c, mhz, r, collections[:], time.thread_time_ns())


def finish_batch(mode, i, t0, t1, t2):
    used = time.thread_time_ns()
    end = cpu()
    r = resource.getrusage(resource.RUSAGE_THREAD)
    start, mhz, prior, paused, work = counters
    data.append(
        [
            mode, i, start, end, mhz, (t2 - t0) * 1000, (t2 - t1) * 1000,
            (used - work) / 1e6, r.ru_nvcsw - prior.ru_nvcsw,
            r.ru_nivcsw - prior.ru_nivcsw, r.ru_minflt - prior.ru_minflt,
            *[(x - y) / 1e6 for x, y in zip(collections, paused)],
        ]
    )


for key, repl in [
    ("    rng=random.Random", "    gc.callbacks.append(record_gc)\n    rng=random.Random"),
    ("            t0=time.perf_counter()", "            start_batch()\n            t0=time.perf_counter()"),
    ("            t2=time.perf_counter()", "            t2=time.perf_counter()\n            finish_batch(mode,i,t0,t1,t2)"),
]:
    assert source.count(key) == 1
    source = source.replace(key, repl)
exec(compile(source, str(path), "exec"), {**globals(), "__file__": str(path)})
assert len(data) == 600
print("BATCHES " + json.dumps(data))
