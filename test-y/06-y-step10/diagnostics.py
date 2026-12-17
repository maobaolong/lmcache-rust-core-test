"""Keep per-window GC and observed throughput aligned. No GC correction."""

import sys
from pathlib import Path
from score import LABELS, HERE, load, table, compare
from report import val


def run(folder):
    raw = load(folder / "raw")
    notes = [
        "# Write throughput and generation-2 GC",
        "[Acceptance](gates.md) · [Driver](../../scripts/driver/runner/production_keys.py) · [Raw measurements](raw/)",
        "Rows show unadjusted results with the GC time observed in that same scaling window. The callbacks record generation 2 only. The driver does not collect per-batch GC for finish_write latency. Zero reference GC time has no finite ratio for a nonzero sample.",
    ]
    for k, u, d in [
        ("finish_write p99_ms", "ms", "↓"),
        ("write overlapping 8T keys_per_s", "key-ops/s", "↑"),
        ("write overlapping 8T gc_seconds", "s", "↓"),
        ("write overlapping 16T committed/s", "keys/s", "↑"),
        ("write overlapping 16T gc_seconds", "s", "↓"),
    ]:
        rows = []
        for i in range(301, 308):
            vals = [raw[t]["public"][i][k] for t in LABELS]
            rows.append(
                [str(i), *map(val, vals), *[compare(a, vals[0], d) for a in vals[1:]]]
            )
        notes.extend(
            [
                f"## {k} [{u}] {d}",
                table(
                    [
                        "Trial",
                        *LABELS.values(),
                        *[f"{LABELS[t]} vs {LABELS['y9']}" for t in list(LABELS)[1:]],
                    ],
                    rows,
                ),
            ]
        )
    (folder / "windows.md").write_text("\n\n".join(t.strip() for t in notes) + "\n")


if __name__ == "__main__":
    run(Path(sys.argv[1]) if len(sys.argv) > 1 else HERE)
