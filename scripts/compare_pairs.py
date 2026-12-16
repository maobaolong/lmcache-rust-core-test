"""Compare complete alternating blocks separately, without trimming the all-run tables."""

import csv
import sys
from pathlib import Path
from statistics import median

from metrics import iscore, pct, schema
from report import collect, compare, display, groups, names, sections, table


def compare_pairs(src, dst, lane):
    runs = collect(
        src.glob("0*-x-step*/raw/*/*/*.json")
        if (src / "01-x-step8").exists()
        else src.glob("*/*/*.json")
    )
    suffix = "" if lane == "x8" else "-" + lane
    target = dst / "01-x-step8"
    before = names["step7"]
    after = names[lane]
    overview = []
    blocks = []
    with (target / f"paired{suffix}.csv").open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(
            [
                "Suite",
                "Run",
                "Metric",
                "Unit",
                "Direction",
                after,
                before,
                after + " vs " + before + " (%)",
            ]
        )
        for section in sections:
            fresh = runs["step7"][section]
            test = runs[lane].get(section, {})
            # Rounds 1-3 (1-7 in the diagnostic) were measured in separate blocks.
            ids = sorted(
                i
                for i in fresh.keys() & test.keys()
                if i > (7 if section == "workers" else 3)
            )
            if not ids:
                continue
            rows = []
            diff = {}
            for m, (unit, d) in schema[section].items():
                for i in ids:
                    a, b = test[i][m], fresh[i][m]
                    w.writerow([section, i, m, unit, d, a, b, pct(a, b, d)])
                a = median(test[i][m] for i in ids)
                b = median(fresh[i][m] for i in ids)
                change = pct(a, b, d)
                if (section != "public" or iscore(m)) and change is not None:
                    diff[m] = change
                rows.append(
                    [display(section, m), f"{a:.6g}", f"{b:.6g}", compare(a, b, d)]
                )
            worst = min(diff, key=diff.get)
            overview.append(
                [
                    groups[section],
                    ",".join(map(str, ids)),
                    str(len(diff)),
                    str(sum(v > 0 for v in diff.values())),
                    str(sum(v < 0 for v in diff.values())),
                    str(sum(v < -10 for v in diff.values())),
                    f"{worst} ({diff[worst]:+.2f}%)",
                ]
            )
            blocks.append(
                "## "
                + groups[section]
                + "\n\n"
                + table(["Metric", after + " A", before, after + " vs " + before], rows)
            )
    intro = f"""# Interleaved runs of {after} vs {before}

[All trials](README.md) · [Individual pairs](paired{suffix}.csv) · [Run timeline](../timeline.csv)

Only rounds containing both builds on the same CPU set appear below. The first control block predates all of these pairs. Even rounds ran the control first. Odd rounds ran the candidate first. This table compares the medians in that block. All of these trials also count in the main report. The ObjectKey summary counts the 58 core rows. Worker timings are scheduling diagnostics. See the [measurement rules](../METHOD.md).
"""
    (target / f"PAIRED{suffix}.md").write_text(
        "\n".join(
            [
                intro,
                table(
                    [
                        "Suite",
                        "Round IDs",
                        "Comparable",
                        "Faster",
                        "Slower",
                        "Loss >10%",
                        "Lowest change",
                    ],
                    overview,
                ),
                *blocks,
            ]
        )
    )


if __name__ == "__main__":
    for lane in ["x8", "intermediate", "dense"]:
        compare_pairs(Path(sys.argv[1]), Path(sys.argv[2]), lane)
