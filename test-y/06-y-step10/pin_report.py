"""Independent CPU 44 diagnostic. These samples cannot replace any acceptance pair."""

from pathlib import Path
import csv
import sys
import json
from statistics import median

from score import HERE, LABELS, check
from report import compare, display, table, val


def run(root):
    count = range(1, 13)
    values = {}
    rows = []
    for lane in LABELS:
        block = []
        for i in count:
            name = root / "pinned" / f"{i}-{lane}"
            freq = json.loads(name.with_suffix(".khz").read_text())
            assert freq["cpu"] == 44 and len(freq["marks"]) == 30
            assert freq["median_khz"] == median(v for k, v in freq["marks"])
            data = json.loads(name.with_suffix(".json").read_text())
            metrics = {
                f"{k} {s}": x for k, stats in data.items() for s, x in stats.items()
            }
            assert metrics.keys() == check.schema["production"].keys()
            block.append({"mhz": freq["median_khz"] / 1000, **metrics})
            rows.append({"trial": i, "lane": lane, **block[-1]})
        values[lane] = {key: median(b[key] for b in block) for key in block[0]}
    with (root / "pinned.csv").open("w") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    comparison = []
    for k in ["mhz", *check.schema["production"]]:
        current = [values[l][k] for l in LABELS]
        comparison.append(
            [
                "Median MHz" if k == "mhz" else display("production", k),
                *map(val, current),
                *[
                    compare(x, current[0], "↓") if k != "mhz" else "·"
                    for x in current[1:]
                ],
            ]
        )
    out = table(
        [
            "Metric",
            *LABELS.values(),
            *[f"{v} vs {LABELS['y9']}" for k, v in LABELS.items() if k != "y9"],
        ],
        comparison,
    )
    (root / "pinned.md").write_text(
        "# Single CPU control · StorageManager\n\n[Method](README.md) · [All trials](pinned.csv) · [Samples](pinned/)\n\n"
        + out
    )


if __name__ == "__main__":
    run(Path(sys.argv[1]) if len(sys.argv) > 1 else HERE)
