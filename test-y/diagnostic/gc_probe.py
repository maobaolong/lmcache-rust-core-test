"""Trace pauses in the packed driver. This is separate from acceptance."""

from pathlib import Path
import sys

script = Path("backend7/packed.py").resolve()
src = script.read_text().replace(
    "clock=time.perf_counter",
    """
clock=time.perf_counter
def callback(phase, info):
    events.append((clock(),phase,info["generation"]))
events=[]
gc.callbacks.append(callback)
""",
)
src = src.replace(
    "    return views,[t1-t0",
    """    samples.append([t0,t1,t2,t3,t4,t5])
    return views,[t1-t0""",
).replace(
    "        data=[]", "        data=[]\n        samples=[]\n        events.clear()"
)
src = src.replace(
    "        for key,times in",
    """        gc.callbacks.remove(callback)
        print('TRACE',json.dumps(dict(mode=mode,samples=samples,events=events)))
        gc.callbacks.append(callback)
        for key,times in""",
)
assert "samples.append" in src
sys.argv = [str(script), "rust"]
exec(
    compile(src, str(script), "exec"), {"__name__": "__main__", "__file__": str(script)}
)
