"""Measure the interval after lookup directly from each recorded request."""

from pathlib import Path
from statistics import median

from report import E, L, INPUT, LABEL, NAME, SIZES, factor, load, row, table


def main():
    groups = load()
    intro = """# Time after lookup · p50 in ms ↓

[Full read and lookup](tables.md) · [Timing boundaries](METHOD.md) · [Source samples](raw/requests.jsonl.gz)

For each read, subtract the return time of WAIT_PREFETCH_STATUS from the return time of END_SESSION. Compute the median in each trial, then take the median across trials. This avoids subtracting independently aggregated percentiles. The interval includes RPC, scheduling and cleanup as well as data movement. E includes inline decode and commit. L includes placement into shared paged buffers and event synchronization.

E = `engine_driven`. L = `lmcache_driven`. For A vs B, 🟢 means A wins and 🔴 means B wins. The factor divides the larger value by the smaller. Percentage reduction is 100 × (B − A) / B.
"""
    sections = []
    for backend, label in NAME.items():
        rows = []
        for phase, study in LABEL.items():
            if backend == "rust" and phase != "single":
                continue
            for inp, desc in INPUT.items():
                for size in SIZES:
                    vals = []
                    for b, p in (
                        ("python", E),
                        ("python", L),
                        (backend, E),
                        (backend, L),
                    ):
                        runs = groups[phase, inp, size, b, p].values()
                        vals.append(
                            median(
                                median((z - y) / 1e6 for x, y, z in samples)
                                for samples in runs
                            )
                        )
                    pe, pl, e, lm = vals
                    rows.append(
                        row(
                            study,
                            desc,
                            size,
                            *[f"{v:.4f}" for v in vals],
                            *[
                                factor(a, b, False)
                                for a, b in ((e, pe), (lm, pl), (lm, e), (pl, pe))
                            ],
                        )
                    )
        headers = [
            "Study",
            "Input",
            "Chunks",
            "Python E",
            "Python L",
            label + " E",
            label + " L",
            label + " E vs Python E",
            label + " L vs Python L",
            label + " L vs " + label + " E",
            "Python L vs Python E",
        ]
        sections.append("## " + label + "\n\n" + table(headers, rows))
    Path("breakdown.md").write_text(intro + "\n" + "\n".join(sections))


if __name__ == "__main__":
    main()
