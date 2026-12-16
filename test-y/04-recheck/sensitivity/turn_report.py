"""No exploratory measurements are pooled into the 162 acceptance metrics."""

import sys
from pathlib import Path
from collections import defaultdict
import json
from statistics import median

base = Path(__file__).resolve().parent
sys.path.insert(0, str(base.parents[2] / "scripts"))
from report import compare, table, val


def read(files):
    out = []
    for file in files:
        groups = defaultdict(list)
        for row in map(json.loads, file.read_text().splitlines()):
            groups[row["workers"], row["budget"]].append(row)
        stats = {}
        for k in sorted(groups):
            trials = groups[k]
            stats[k] = [
                median(r[name] for r in trials)
                for name in ("p50_ms", "p99_ms", "max_ms", "switches", "over7")
            ]
            stats[k] += [median(op(r["calls"]) for r in trials) for op in (sum, min)]
        for (n, b), values in stats.items():
            controls = stats[n, 4000]
            row = [file.stem, str(n), f"{b / 1000:.1f}", str(len(groups[n, b]))]
            for i, v in enumerate(values):
                row.append(val(v))
                row.append(compare(v, controls[i], "↓" if i < 5 else "↑"))
            out.append(row)
    return out


if __name__ == "__main__":
    root = Path(sys.argv[1]) if len(sys.argv) > 1 else base
    rows = read([root / (f + ".data") for f in ("turns", "fine", "checkturn")])
    head = ["Sweep", "Threads", "Budget (line1) ms", "Trials"]
    for field in (
        "p50 (ms) ↓",
        "p99 (ms) ↓",
        "Max (ms) ↓",
        "Switches ↓",
        "Cycles over 7 ms ↓",
        "Total cycles ↑",
        "Min cycles per worker ↑",
    ):
        head.extend([field, "A (line1) vs 4.0 (line1)"])
    (root / "turns.md").write_text(
        "# Exploratory reader handoff windows\n\n[Method](README.md). Each comparison uses the same sweep and thread count. All values are medians of per-run statistics.\n\n"
        + table(head, rows)
    )
