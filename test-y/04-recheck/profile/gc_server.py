"""One-process GC probes. Change only the test Server, before any model registration."""

import atexit
from functools import wraps
import gc
import json
import os
import resource
import time
from lmcache.v1.multiprocess.modules.engine_driven_transfer import (
    EngineDrivenTransferModule as Engine,
)
from lmcache.cli.main import main

mode = os.environ["GC_MODE"]
output = open(os.environ["GC_TRACE"], "w")
atexit.register(output.close)
original = Engine.register_kv_cache_engine_driven_context
clock = time.perf_counter_ns


def record(event, **kw):
    output.write(json.dumps(dict(event=event, mode=mode, **kw)) + "\n")


def snapshot(phase):
    record(
        phase,
        threshold=gc.get_threshold(),
        frozen=gc.get_freeze_count(),
        peak_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
    )


def monitor(phase, info):
    if phase == "start":
        monitor.ts = clock()
    elif getattr(monitor, "ts", 0):
        end = clock()
        if info["generation"] == 2 or end - monitor.ts >= 10000000:
            record("collection", start=monitor.ts, end=end, **info)
        monitor.ts = 0


@wraps(original)
def register(*a, **kw):
    snapshot("before")
    if mode in ("collect", "freeze"):
        gc.collect(2)
    if mode == "freeze":
        gc.freeze()
    elif mode == "threshold":
        n, y, z = gc.get_threshold()
        gc.set_threshold(n * 10, y, z)
    snapshot("active")
    gc.callbacks.append(monitor)
    return original(*a, **kw)


def finish():
    if monitor in gc.callbacks:
        gc.callbacks.remove(monitor)
    snapshot("shutdown")
    if mode == "freeze":
        gc.unfreeze()


atexit.register(finish)
Engine.register_kv_cache_engine_driven_context = register
if __name__ == "__main__":
    main()
