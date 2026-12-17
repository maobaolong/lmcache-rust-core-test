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
        if name == "consume_token_lookup" and result:
            counts["reused"] += 1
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
for method in (
    "lookup_native_prefix",
    "_read_transfer_batch",
    "finish_native_read",
    "_try_token_batch",
    "_finish_token_batch",
):
    observe(RustDramL1Manager, method)
from lmcache.v1.multiprocess.rust_backend.session import Session

if hasattr(Session, "consume_token_lookup"):
    observe(Session, "consume_token_lookup")
from lmcache.v1.multiprocess.object_group_transfer import direct_copy

if hasattr(direct_copy, "_coalesce_nhd_blocks"):
    orig = direct_copy._coalesce_nhd_blocks

    def plan(shape, slots, ids):
        result = orig(shape, slots, ids)
        counts["input_blocks"] += len(ids)
        counts["output_blocks"] += len(result[1])
        return result

    direct_copy._coalesce_nhd_blocks = plan
execute = direct_copy.device_ops.execute_direct_copy_transfer


def check_plan(direction, device, alignment, groups, objects):
    if str(direction).endswith("H2D"):
        counts["direct_h2d"] += 1
        counts["copied"] += len(objects)
    return execute(direction, device, alignment, groups, objects)


direct_copy.device_ops.execute_direct_copy_transfer = check_plan
main()
