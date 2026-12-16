"""One-core control. Capture overlap-window clocks outside the timed API calls."""

from pathlib import Path
import os, sys, json, statistics

root = Path(__file__).resolve().parent
lane = sys.argv[1]
base = root / ("backend7" if lane == "old" else "candidate")
path = base / "production.py"
src = path.read_text()
sys.path.insert(0, str(base))
sys.argv = [str(path), "rust"]
(cpu,) = os.sched_getaffinity(0)
freq = Path(f"/sys/devices/system/cpu/cpu{cpu}/cpufreq/scaling_cur_freq")
marks = []


def sample(mode, i):
    if mode == "overlapping" and i % 10 == 0:
        marks.append([i, int(freq.read_text())])


key = "            t0=time.perf_counter()"
assert src.count(key) == 1
src = src.replace(key, "            sample(mode,i)\n" + key)
exec(
    compile(src, str(path), "exec"),
    dict(__name__="__main__", __file__=str(path), sample=sample),
)
print(
    "CLOCK "
    + json.dumps(
        dict(cpu=cpu, marks=marks, median_khz=statistics.median(x[1] for x in marks))
    )
)
