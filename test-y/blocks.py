"""Retain block-level comparisons and all individual threshold failures."""

import csv
from gather import LANES
from analyze import (
    GATED,
    GMS,
    groups,
    load,
    names,
    schema,
    scores,
    summarize,
    table,
    BASE,
)
import sys
from pathlib import Path


def analyze_blocks(root, stage):
    c = LANES[stage]
    data, s = load(root, stage, True)
    if not s:
        return []
    rows = []
    report = []
    for g in GATED:
        block = {"inline": 3}.get(g, 7)
        trials = list(data[c].get(g, {}))
        if len(trials) < block:
            continue
        for start in range(0, len(trials), block):
            ids = trials[start : start + block]
            if not ids:
                continue
            subset = {
                v: summarize({g: {i: data[v][g][i] for i in ids}}) for v in [c, "x8"]
            }
            for t in [g, "summary"] if g == "public" else [g]:
                delta = scores(subset, c, "x8", t)
                if t == "summary":
                    delta = {m: delta[m] for m in GMS}
                cutoff = -3 if t == "summary" else -10
                minimum = min(delta, key=delta.get)
                failures = [f"{m} {d:+.2f}%" for m, d in delta.items() if d < cutoff]
                report.append(
                    [
                        groups[t],
                        f"{ids[0]}–{ids[-1]}",
                        f"{minimum} {delta[minimum]:+.2f}%",
                        ", ".join(failures) or "None",
                    ]
                )
                for m, p in delta.items():
                    rows.append(
                        [
                            c,
                            "x8",
                            t,
                            ids[0],
                            ids[-1],
                            m,
                            *schema[t][m],
                            subset[c][t][m],
                            subset["x8"][t][m],
                            p,
                            cutoff,
                        ]
                    )
    return rows, report


def write(root):
    with (root / "blocks.csv").open("w") as output:
        writer = csv.writer(output, lineterminator="\n")
        writer.writerow(
            [
                "A",
                "B",
                "suite",
                "first",
                "last",
                "metric",
                "unit",
                "direction",
                "A_median_or_GM",
                "B_median_or_GM",
                "change_pct",
                "cutoff_pct",
            ]
        )
        doc = [
            "# Checks by collection block\n",
            "Use the [complete results](README.md) for acceptance. Each row below describes one block without earlier samples. Thresholds are −3% for the four geometric means and −10% for individual measurements. A supplementary block may regress on a different metric. [Exact values](blocks.csv) include every gated measurement in each block.\n",
        ]
        for stage in (1, 2, 3):
            result = analyze_blocks(root, stage)
            if not result:
                continue
            rows, report = result
            doc.append("## " + names[LANES[stage]] + " vs " + names["x8"] + "\n")
            doc.append(
                table(
                    [
                        "Suite",
                        "Trials",
                        "Lowest change",
                        "Below threshold in this block",
                    ],
                    report,
                )
            )
            writer.writerows(rows)
        (root / "BLOCKS.md").write_text("\n".join(doc))


if __name__ == "__main__":
    write(Path(sys.argv[1]) if len(sys.argv) > 1 else BASE)
