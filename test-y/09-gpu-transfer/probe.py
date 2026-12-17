"""Non-timed server-side route check for the same CUDA workload."""

import atexit
import json
import sys
from collections import Counter
from functools import wraps
from pathlib import Path
from lmcache.cli.main import main
from lmcache.v1.distributed.l1_manager.rust_dram import RustDramL1Manager
from lmcache.v1.multiprocess.modules.server_transfer import InlineTransferStrategy
from lmcache.v1.platform.devices.cuda.cache_context import GPUCacheContext

counts = Counter()
mode = sys.argv[sys.argv.index("--supported-transfer-mode") + 1]


def observe(cls, name):
    origin = getattr(cls, name)

    @wraps(origin)
    def check(self, *args, **kw):
        result = origin(self, *args, **kw)
        counts[name] += 1
        if name == "transfer_object_group" and str(kw["direction"]).endswith("H2D"):
            counts[type(args[1]).__name__] += 1
            counts["chunks"] += len(args[1])
        return result

    setattr(cls, name, check)


@atexit.register
def write():
    Path(mode + ".json").write_text(json.dumps(counts, sort_keys=True, indent=2) + "\n")


observe(InlineTransferStrategy, "prepare_retrieve")
observe(GPUCacheContext, "transfer_object_group")
for method in ("lookup_native_prefix", "_read_transfer_batch", "finish_native_read"):
    observe(RustDramL1Manager, method)
main()
