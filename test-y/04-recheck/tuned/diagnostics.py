"""Inspect the two distributions that moved most between measurement windows."""

import csv
import sys
from pathlib import Path

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parents[2] / "scripts"))
from report import table, compare, val


def cases(pairs, keys):
    trials = {}
    with pairs.open() as f:
        for r in csv.DictReader(f):
            if r["metric"] in keys:
                trials.setdefault(r["trial"], {})[r["metric"]] = [
                    float(r[k]) for k in ("new", "old")
                ]
    return trials


def report(root):
    output = [
        "# Tail and throughput diagnostics",
        "[Full report](README.md) · [First pass pairs](../pairs.csv) · [Tuned pairs](pairs.csv)",
    ]
    for label, folder in [("First pass (line1)", root.parent), ("Tuned (line1)", root)]:
        for section, keys, count in [
            (
                "16-thread disjoint writes",
                {
                    "write disjoint 16T keys_per_s": ("key-ops/s", "↑"),
                    "write disjoint 16T gc_seconds": ("Gen 2 GC (s)", "↓"),
                },
                7,
            ),
            (
                "8-thread worker diagnostics",
                {
                    "8T p50_ms": ("p50 (ms)", "↓"),
                    "8T p99_ms": ("p99 (ms)", "↓"),
                    "8T total_cycles": ("Total cycles", "↑"),
                },
                14,
            ),
        ]:
            rows = []
            head = ["Pair"]
            for metric, direction in keys.values():
                head.extend(
                    [
                        f"{metric} {direction} {label}",
                        f"{metric} {direction} Before (line1)",
                        f"{label} vs Before (line1)",
                    ]
                )
            for n, v in cases(folder / "pairs.csv", keys).items():
                row = [n]
                for k, (metric, direction) in keys.items():
                    a, b = v[k]
                    row.extend([val(a), val(b), compare(a, b, direction)])
                rows.append(row)
            assert len(rows) == count
            output.extend(["## " + section + " · " + label, table(head, rows)])
    (root / "diagnostics.md").write_text("\n\n".join(t.strip() for t in output) + "\n")


if __name__ == "__main__":
    report(Path(sys.argv[1]) if len(sys.argv) > 1 else here)
