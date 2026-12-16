"""Show how much of each fixed time window was spent in generation-2 GC."""

import csv
import sys
from pathlib import Path
from gather import LANES, ROUNDS
from analyze import BASE, load, names, table
from statistics import median


def write(root):
    document = [
        "# Generation-2 GC in the scaling tests\n",
        "The official rates include GC. A nonzero observation means the process recorded a generation-2 collection inside the measurement window. Counts and conditional medians below are diagnostic. Different rates can themselves change collection frequency. The association alone cannot establish causality. [Every interval](gc_windows.csv) includes elapsed time, collection time and operations per second.\n",
    ]
    with (root / "gc_windows.csv").open("w") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(
            [
                "round",
                "lane",
                "trial",
                "point",
                "elapsed_s",
                "gc_s",
                "gc_pct",
                "ops_s",
                "committed_s",
            ]
        )
        for stage in (1, 2, 3):
            c = LANES[stage]
            data, s = load(root, stage, True)
            if c not in data or "public" not in data[c]:
                continue
            document.append(f"## Round {ROUNDS[stage]} · {names[c]} vs {names['x8']}\n")
            rows = []
            for k in s[c]["public"]:
                if not k.endswith(" gc_seconds"):
                    continue
                prefix = k.removesuffix("gc_seconds")
                for lane in [c, "x8"]:
                    samples = data[lane]["public"]
                    pauses = []
                    active = []
                    uninterrupted = []
                    for trial, r in samples.items():
                        elapsed = r[prefix + "seconds"]
                        gc = r[k]
                        rate = r[prefix + "keys_per_s"]
                        w.writerow(
                            [
                                ROUNDS[stage],
                                lane,
                                trial,
                                prefix.strip(),
                                elapsed,
                                gc,
                                100 * gc / elapsed,
                                rate,
                                r.get(prefix + "committed/s"),
                            ]
                        )
                        if gc:
                            pauses.append(gc)
                            active.append(rate)
                        else:
                            uninterrupted.append(rate)
                    rows.append(
                        [
                            prefix.strip(),
                            names[lane],
                            f"{len(pauses)}/{len(samples)}",
                            f"{median(pauses) * 1000:.2f}" if pauses else "—",
                            *[
                                f"{median(v) / 1e6:.3f}" if v else "—"
                                for v in (active, uninterrupted)
                            ],
                        ]
                    )
            document.append(
                table(
                    [
                        "Workload",
                        "Variant",
                        "Windows with GC",
                        "GC time in affected windows (ms)",
                        "With GC (M key-ops/s)",
                        "Without gen-2 GC (M key-ops/s)",
                    ],
                    rows,
                )
            )
    (root / "GC.md").write_text("\n".join(document))


if __name__ == "__main__":
    write(Path(sys.argv[1]) if len(sys.argv) > 1 else BASE)
