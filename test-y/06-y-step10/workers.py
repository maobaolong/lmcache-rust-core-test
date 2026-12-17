"""Compare per-process worker statistics in two disjoint trial sets."""

from statistics import median
import sys
from pathlib import Path

from score import HERE, compare, load, table
from report import val
from metrics import schema


def run(folder):
    base = load(folder / "raw")
    extra = load(
        folder / "extra-workers",
        counts={"workers": 16},
        first=401,
        lanes=("y9", "native"),
    )
    notes = [
        "# Worker diagnostics",
        "[Driver](../../scripts/driver/fairness.py) · [Second schedule](worker_check.sh) · [Additional samples](extra-workers/) · [Acceptance](gates.md)",
        "The initial 14 rounds rotated three builds. After observing large early four-thread p50 differences we ran 16 more pairs alternating the order of the base and final build. The two sets are reported separately. Each value is the median of per-process statistics. Max measures the single longest worker cycle within a process. Switch counts measure voluntary context switches summed across worker threads during the sampled cycles. The test does not invoke the Server. None of these rows affect the 162 acceptance checks.",
    ]
    for title, data in (
        ("Three builds · 14 rounds", base),
        ("Two builds · 16 rounds", extra),
    ):
        rows = []
        for key, (unit, direction) in schema["workers"].items():
            a, b = [data[l]["workers"] for l in ("native", "y9")]
            assert set(a) == set(b)
            v, w = [median(row[key] for row in d.values()) for d in (a, b)]
            rows.append(
                [
                    f"{key} [{unit}] {direction}",
                    val(v),
                    val(w),
                    compare(v, w, direction),
                    str(sum(a[i][key] < b[i][key] for i in a))
                    if direction == "↓"
                    else "—",
                ]
            )
        notes.extend(
            [
                "## " + title,
                table(
                    [
                        "Metric",
                        "Rust Session (line1)",
                        "y-step9 (line1)",
                        "Rust Session (line1) vs y-step9 (line1)",
                        "Pairs favoring Rust Session (line1) vs y-step9 (line1)",
                    ],
                    rows,
                ),
            ]
        )
    (folder / "workers.md").write_text("\n\n".join(t.strip() for t in notes) + "\n")


if __name__ == "__main__":
    run(Path(sys.argv[1]) if len(sys.argv) > 1 else HERE)
