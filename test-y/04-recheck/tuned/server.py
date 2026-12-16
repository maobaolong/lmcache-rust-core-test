"""Compare the tuned revision to its own Python and Rust L1 Server controls."""

from pathlib import Path
import sys

folder = Path(__file__).resolve().parent
sys.path.insert(0, str(folder.parent / "profile"))
import report_server as r


def report(dest):
    values = r.timing(dest / "balanced.jsonl", 18)
    prior = r.timing(dest.parent / "profile/balanced.jsonl", 18)
    rows = []
    for n in (4, 128, 512):
        for i, op in enumerate(["Lookup", "Complete read"]):
            for stat in (50, 99):
                a = r.value(values[n, "full"], i, stat)
                b = r.value(prior[n, "full"], i, stat)
                rows.append(
                    [
                        str(n),
                        op + f" p{stat}",
                        r.code(a),
                        r.code(b),
                        r.compare(a, b, "↓"),
                    ]
                )
    diff = r.table(
        [
            "Chunks",
            "Metric ↓ (ms)",
            "Tuned Full (line1)",
            "First Full (line1)",
            "Tuned (line1) vs first pass (line1)",
        ],
        rows,
    )
    (dest / "server.md").write_text(
        "# Serial Server reads · tuned y-step8 (line1)\n\n[Same protocol](../profile/README.md) · [Samples](balanced.jsonl)\n\n"
        + r.official(values)
        + "\n## Cross-run context\n\nThe queue change requires deep contention. These single-client numbers are not a causal estimate of its effect.\n\n"
        + diff
    )


if __name__ == "__main__":
    report(Path(sys.argv[1]) if len(sys.argv) > 1 else folder)
