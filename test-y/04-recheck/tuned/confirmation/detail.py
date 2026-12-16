"""Keep CPU counters separate from the uninstrumented gate."""

import csv
import json
import sys
from statistics import median, mean
from pathlib import Path

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parents[3] / "scripts"))
from report import table


def summarize(root):
    fields = "pattern idx start_cpu end_cpu mhz cycle_ms clone_ms thread_ms voluntary involuntary minor gen0_ms gen1_ms gen2_ms".split()
    parts = []
    runs = []
    for n in range(1, 7):
        for key in ["new", "old"]:
            data = json.loads((root / "batches" / f"{n}-{key}.json").read_text())
            assert len(data) == 600
            rows = []
            for sample in data:
                r = dict(zip(fields, sample, strict=True))
                r.update(
                    trial=n,
                    lane=key,
                    gc_ms=sum(sample[-3:]),
                    wall_minus_cpu_ms=r["cycle_ms"] - r["thread_ms"],
                )
                rows.append(r)
            for pattern in ["overlapping", "random"]:
                block = [r for r in rows if r["pattern"] == pattern]
                assert [r["idx"] for r in block] == list(range(300))
                block.sort(key=lambda x: x["cycle_ms"])
                for i, r in enumerate(block):
                    r["rank_group"] = (
                        "slowest 3" if i >= 297 else "p99" if i == 296 else "other 296"
                    )
                runs.append(
                    [
                        str(n),
                        "Tuned (line1)" if key == "new" else "Before (line1)",
                        pattern,
                        *[f"{r['cycle_ms']:.4f}" for r in block[-4:]],
                    ]
                )
            parts.extend(rows)
    with (root / "batches.csv").open("w") as f:
        w = csv.DictWriter(f, fieldnames=list(parts[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(parts)
    rows = []
    for pattern in ["overlapping", "random"]:
        for lane in ["old", "new"]:
            for tail in ["other 296", "p99", "slowest 3"]:
                xs = [
                    x
                    for x in parts
                    if x["pattern"] == pattern
                    and x["lane"] == lane
                    and x["rank_group"] == tail
                ]
                rows.append(
                    [
                        pattern,
                        "Tuned (line1)" if lane == "new" else "Before (line1)",
                        tail,
                        str(len(xs)),
                        *[
                            f"{mean(x[k] for x in xs):.4f}"
                            for k in (
                                "cycle_ms",
                                "clone_ms",
                                "thread_ms",
                                "wall_minus_cpu_ms",
                                "gc_ms",
                                "gen2_ms",
                            )
                        ],
                        *[
                            str(sum(bool(x[k]) for x in xs))
                            for k in ("involuntary", "voluntary", "gen2_ms")
                        ],
                        str(sum(x["start_cpu"] != x["end_cpu"] for x in xs)),
                        f"{median(x['mhz'] for x in xs):.1f}",
                    ]
                )
    (root / "batches.md").write_text(
        "# Diagnostic CPU time per inline batch\n\n[Method](README.md) · [Every batch](batches.csv)\n\nAll times are means in ms. Events count batches with at least one occurrence. The slowest three batches are selected separately in each process and pattern. Thread CPU includes a few extra clock calls, so a small negative residual is possible. GC time overlaps thread CPU.\n\n"
        + table(
            [
                "Pattern",
                "Revision",
                "Group",
                "Batches",
                "Cycle",
                "Clone and finish",
                "Thread CPU",
                "Wall minus CPU",
                "GC",
                "Gen 2 GC",
                "Preempted",
                "Voluntary switch",
                "Gen 2",
                "CPU changed",
                "Median MHz",
            ],
            rows,
        )
        + "\n\n## Four slowest batches in each group (ms)\n\n"
        + table(["Pair", "Revision", "Pattern", "4th", "3rd", "2nd", "Slowest"], runs)
    )


if __name__ == "__main__":
    summarize(Path(sys.argv[1]) if len(sys.argv) > 1 else here)
