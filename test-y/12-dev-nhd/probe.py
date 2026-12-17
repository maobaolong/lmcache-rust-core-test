"""Smoke only. Record planner input and output sizes in a separate server."""
from lmcache.cli.main import main
from lmcache.v1.multiprocess.object_group_transfer import direct_copy

original = direct_copy._coalesce_nhd_blocks


def traced(shape, slots, ids):
    out, starts = original(shape, slots, ids)
    with open("probe.csv", "a") as f:
        print(len(ids), len(starts), shape.bs, out.bs, sep=",", file=f)
    return out, starts


direct_copy._coalesce_nhd_blocks = traced
main()
