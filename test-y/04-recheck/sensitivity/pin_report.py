"""Secondary one-CPU comparisons. Do not normalize Gate values by frequency."""

from collections import defaultdict
from pathlib import Path
from statistics import median
import csv, json, sys

root = Path(__file__).resolve().parent
sys.path.insert(0, str(root.parents[2] / "scripts"))
from report import table, compare, display, val
from metrics import schema


def main(path):
    d = defaultdict(list)
    for lane in ("old", "new", "tuned"):
        for n in range(1, 13):
            f = path / "pinned" / f"{n}-{lane}"
            clocks = json.loads(f.with_suffix(".khz").read_text())
            assert clocks["cpu"] == 56 and len(clocks["marks"]) == 30
            data = json.loads(f.with_suffix(".json").read_text())
            v = {
                part + " " + s: ms
                for part, stat in data.items()
                for s, ms in stat.items()
            }
            assert v.keys() == schema["production"].keys()
            d[lane].append(
                dict(trial=n, lane=lane, mhz=clocks["median_khz"] / 1000, **v)
            )
    with (path / "single-cpu.csv").open("w") as f:
        writer = csv.DictWriter(f, fieldnames=list(d["old"][0]), lineterminator="\n")
        writer.writeheader()
        for block in d.values():
            writer.writerows(block)
    rows = []
    for k in ["mhz", *schema["production"]]:
        a, b, c = [median(x[k] for x in d[l]) for l in ("old", "new", "tuned")]
        label = display("production", k) if k != "mhz" else "CPU 56 median MHz"
        rows.append(
            [
                label,
                *map(val, [a, b, c]),
                *[compare(x, a, "↓") if k != "mhz" else "·" for x in (b, c)],
            ]
        )
    (path / "single-cpu.md").write_text(
        "# Single CPU control\n\n[Method](README.md) · [All trials](single-cpu.csv)\n\n"
        + table(
            [
                "Metric",
                "Before (line1)",
                "First (line1)",
                "Tuned (line1)",
                "First (line1) vs before (line1)",
                "Tuned (line1) vs before (line1)",
            ],
            rows,
        )
    )


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else root)
