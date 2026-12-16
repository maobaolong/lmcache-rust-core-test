"""Keep the second NUMA sweep independent from the original decision."""

from pathlib import Path
import sys
import csv

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parent))
import check as c
from report import display, compare, table, val


def review(path=here):
    blocks = []
    stats = {}
    for g in ["workers", "production"]:
        for label, root in [("Gate", path.parent), ("Repeat", path)]:
            ds = c.collect((root / "raw").glob(f"*/*/{g}.json"))
            before = ds["old"][g]
            after = ds["new"][g]
            n = 14 if g == "workers" else 7
            assert len(before) == len(after) == n and before.keys() == after.keys()
            stats[g, label] = {key: c.summarize(ds[key])[g] for key in ("old", "new")}
        rows = []
        for name, (unit, direction) in c.schema[g].items():
            row = [display(g, name)]
            for label in ["Gate", "Repeat"]:
                s = stats[g, label]
                current = s["new"][name]
                base = s["old"][name]
                row.extend([val(current), val(base), compare(current, base, direction)])
            rows.append(row)
        md = table(
            [
                "Metric",
                *[
                    x
                    for t in ["Original", "Repeat"]
                    for x in (
                        t + " after (line1)",
                        t + " before (line1)",
                        t + " after (line1) vs before (line1)",
                    )
                ],
            ],
            rows,
        )
        blocks.extend(["## " + c.groups[g], md])
    with (path / "worker-runs.csv").open("w") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(
            [
                "sweep",
                "trial",
                "lane",
                "threads",
                "p50_ms",
                "p99_ms",
                "max_ms",
                "switches",
                "cycles",
            ]
        )
        for label, root in [("Gate", path.parent), ("Repeat", path)]:
            for lane, group in c.collect(
                (root / "raw").glob("*/*/workers.json")
            ).items():
                if lane not in ["old", "new"]:
                    continue
                for n, r in sorted(group["workers"].items()):
                    for k in (1, 2, 4, 8, 16):
                        w.writerow(
                            [
                                label,
                                n,
                                lane,
                                k,
                                *[
                                    r[str(k) + "T " + v]
                                    for v in [
                                        "p50_ms",
                                        "p99_ms",
                                        "max_ms",
                                        "switches",
                                        "total_cycles",
                                    ]
                                ],
                            ]
                        )
    (path / "tables.md").write_text(
        "# Order sensitivity (line1)\n\nThe original and repeat are separate. The worker suite is diagnostic in both. See the [method](README.md).\n\n"
        + "\n\n".join(t.strip() for t in blocks)
        + "\n"
    )


if __name__ == "__main__":
    review(Path(sys.argv[1]) if len(sys.argv) > 1 else here)
