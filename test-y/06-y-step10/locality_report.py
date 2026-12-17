"""Controlled-affinity diagnostics. Each table uses the same original sample counts."""
from pathlib import Path
from statistics import median
import sys
from score import HERE, LABELS, check, compare, load, table
from report import display, val


def run(root):
    data = load(root / "locality" / "evidence", counts={"production": 7, "inline": 17})
    notes = [
        "# Same-node CPU placement check",
        "[Raw observations](locality/evidence/) · [Schedule](locality.sh) · [Method](METHOD.md)",
        "The original single-threaded jobs could run on any CPU from 8 to 39. This diagnostic fixes them to CPU 7 on the same node, with the same memory policy and input. Each build repeats all 7 StorageManager and 17 inline trials. P99 is the median of process p99 values. These samples remain separate from all unpinned results.",
    ]
    for suite, name in [("production","StorageManager"),("inline","Inline CPU copy")]:
        rows = []
        for key in check.schema[suite]:
            times = [median(r[key] for r in data[k][suite].values()) for k in LABELS]
            rows.append([display(suite, key), *map(val,times),
                         compare(times[1],times[0],"↓"),compare(times[2],times[0],"↓"),
                         compare(times[2],times[1],"↓")])
        y,b,n = LABELS.values()
        notes.extend(["## " + name, table(["Metric",y,b,n,f"{b} vs {y}",f"{n} vs {y}",f"{n} vs {b}"],rows)])
    (root / "locality.md").write_text("\n\n".join(notes).rstrip()+"\n")


if __name__ == "__main__":
    run(Path(sys.argv[1]) if len(sys.argv)>1 else HERE)
