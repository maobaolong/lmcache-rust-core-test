"""Reconstruct both discarded experiments from their original records."""
from pathlib import Path
import json
import sys

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parent))
from server_report import value, LANES, SIZES, table, compare

rows = []
for name in ("pilot/server", "pilot/optin", "beforemiss/server"):
    for chunks in SIZES:
        runs = []
        for lane in LANES:
            log = here / name / lane / "balanced.jsonl"
            group = [
                row for row in map(json.loads, log.read_text().splitlines())
                if row["backend"] == "full" and row["chunks"] == chunks
            ]
            assert len(group) == 6
            runs.append(group)
        for p in (50, 95, 99, 100):
            times = [value(group, 1, p) for group in runs]
            rows.append([name, str(chunks), "max" if p == 100 else "p" + str(p),
                         *[f"{v:.4f}" for v in times],
                         compare(times[1], times[0], "↓"),
                         compare(times[2], times[0], "↓"),
                         compare(times[2], times[1], "↓")])
(here / "pilot.md").write_text(
    "# Discarded experiments · Full Server (line1)\n\n"
    "[Reason for rejection](README.md). These are the earlier candidate patches only. "
    "Complete CPU read latency, 330 reads per row. A positive change favors the first named build.\n\n"
    + table(["Experiment", "Chunks", "Latency (ms) ↓", "y-step9 (line1)",
             "Batch pilot (line1)", "Session pilot (line1)", "Batch pilot (line1) vs y-step9 (line1)",
             "Session pilot (line1) vs y-step9 (line1)", "Session pilot (line1) vs Batch pilot (line1)"], rows).rstrip() + "\n"
)
