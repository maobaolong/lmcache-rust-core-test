import argparse
import sys
import os
from pathlib import Path

sys.path.insert(0, str(Path.cwd() / "backend7" / "runner"))
import production_keys as k

parser = argparse.ArgumentParser()
k.driver._add_run_args(parser)
args = parser.parse_args([])
args.objects = 64_000
args.scaling_seconds = 1.5
driver = k._ManagerRun(args)
try:
    driver._fill()
    rank = k.driver.WRITE_RANK_BASE + args.calls
    for pat in ("overlapping", "disjoint"):
        for n in (8, 16):
            point, rank = driver._point([], pat, n, rank)
            print(
                "RESULT",
                os.environ["LANE"],
                pat,
                n,
                round(point["keys_per_s"] / 1e6, 4),
                round(point["committed_keys"] / point["seconds"]),
                round(point["gc_seconds"], 4),
            )
finally:
    driver.manager.close()
