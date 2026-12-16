"""Arrange fresh evidence by step so all the Markdown report links resolve."""

import csv
import shutil
import sys
from pathlib import Path

from analysis import main as explain
from compare_pairs import compare_pairs
from overview import overview
from report import main as report
from report import order


def organize(source, dest, reference):
    dest.mkdir()
    folders = {s: dest / f"{i:02d}-x-step{s[1]}" for i, s in enumerate(order, 1)}
    shared = folders["x8"]
    for path in source.glob("*/*/*.json"):
        lane = path.parent.name
        folder = folders.get(lane, shared) / "raw" / path.parent.parent.name / lane
        folder.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, folder)
        shutil.copy2(path.parent / "SHA256SUMS", folder)
    for c, folder in folders.items():
        shutil.copy2(source / f"test{c[1]}.txt", folder / "tests.txt")
    shutil.copytree(reference / "01-x-step8" / "archive", shared / "archive")
    shutil.copytree(
        reference / "scripts",
        dest / "scripts",
        ignore=shutil.ignore_patterns("__pycache__"),
    )
    (shared / "allocations").mkdir()
    shutil.copytree(source / "diagnostic", shared / "diagnostic")
    for f in source.glob("*-lifetime.txt"):
        shutil.copy2(f, shared / "allocations" / (f.name.replace("-lifetime", "")))
    for f in ["machine.txt", "installed.txt"]:
        shutil.copy2(source / f, dest / f)
    shutil.copy2(reference / "METHOD.md", dest / "METHOD.md")
    starts = {}
    with (dest / "timeline.csv").open("w", newline="") as fp:
        w = csv.writer(fp, lineterminator="\n")
        w.writerow(
            "start_utc end_utc run lane suite start_load_1 start_load_5 start_load_15 end_load_1 end_load_5 end_load_15".split()
        )
        for line in (source / "timeline").read_text().splitlines():
            ts, run, lane, suite, state, *load = line.split()
            key = run, lane, suite
            if state == "start":
                starts[key] = ts, load
            elif state == "done":
                start, initial = starts.pop(key)
                w.writerow([start, ts, *key, *initial, *load])
            else:
                raise RuntimeError(line)
    assert not starts
    report(dest, dest)
    for lane in ["intermediate", "dense", "x8"]:
        compare_pairs(dest, dest, lane)
    explain(dest, dest)
    overview(dest)


if __name__ == "__main__":
    organize(*map(Path, sys.argv[1:]))
