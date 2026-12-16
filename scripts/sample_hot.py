"""Short diagnostic. Exercise the overlapping public read without timing write-bank preparation."""
import argparse
import os
import sys
from pathlib import Path

base = "driver" if os.environ["LANE"] == "step7" else "backend7"
sys.path.insert(0, str(Path.cwd() / base / "runner"))
import production_keys as k

parser = argparse.ArgumentParser()
k.driver._add_run_args(parser)
args = parser.parse_args([])
args.objects = 64_000
driver = k._ManagerRun(args)
try:
    driver._fill()
    work = driver.work
    keys = driver._keys(work.hashes[(work.n // 2) * work.hash_len :])
    for i in range(3):
        for n in (8, 16):
            point, _ = driver._point(keys, "overlapping", n, 0)
            print(os.environ["LANE"], n, round(point["keys_per_s"] / 1e6, 3))
finally:
    driver.manager.close()
