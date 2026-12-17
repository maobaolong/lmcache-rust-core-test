"""Server counters for a separate, unscored loopback run."""

import atexit
import json
import time
from collections import Counter
from pathlib import Path
from functools import wraps
from lmcache.cli.main import main
from lmcache.v1.platform.devices.cpu.cache_context import CPUCacheContext
from lmcache.v1.distributed.l1_manager.rust_dram import RustDramL1Manager
from lmcache.v1.multiprocess.session import Session
from lmcache.v1.multiprocess.object_group_transfer import dispatch

counts = Counter()
spans = []


def count(cls, method):
    original = getattr(cls, method)

    @wraps(original)
    def wrapper(self, *args, **kw):
        if (
            method == "_compute_hash"
            and getattr(self, "_lookup_hashes", ())
            and not self.num_chunks_processed
        ):
            counts["prefix_reuse"] += 1
        result = original(self, *args, **kw)
        counts[method] += 1
        return result

    setattr(cls, method, wrapper)


orig = CPUCacheContext.transfer_object_group


@wraps(orig)
def transfer(self, ids, objs, **kw):
    begin = time.perf_counter_ns()
    result = orig(self, ids, objs, **kw)
    end = time.perf_counter_ns()
    spans.append([begin, end, str(kw["direction"]), len(objs), type(objs).__name__])
    return result


@atexit.register
def save():
    Path("path.json").write_text(
        json.dumps(dict(counts=counts, spans=spans), indent=2) + "\n"
    )


CPUCacheContext.transfer_object_group = transfer
for method in ("lookup_native_prefix", "_read_transfer_batch", "finish_native_read"):
    count(RustDramL1Manager, method)
count(Session, "_compute_hash")
count(dispatch, "run_direct_transfer")
main()
