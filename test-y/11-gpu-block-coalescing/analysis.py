"""Compare a full factorial 2x2 copy-plan ablation on matched groups of rounds."""

import csv
import sys
from pathlib import Path
from report import stats, load, delta, factor, table, row

names = {
    "P0": "Python off",
    "R0": "#79 (line1) off",
    "P1": "Python on",
    "R1": "#79 (line1) on",
}
contrasts = [("R1", "P1"), ("P1", "P0"), ("R1", "R0"), ("R0", "P0"), ("R1", "P0")]
group = sys.argv[1]
assert __debug__ and group in ("paired", "confirm", "combined")
groups = [load(g) for g in (["paired", "confirm"] if group == "combined" else [group])]
for g in groups:
    assert len(g) == 24
labels = [names[a] + " vs " + names[b] for a, b in contrasts]
allrows = []
summary = []
details = []
paired = []
for w in (1, 4):
    for size in (1, 4, 16):
        runs = {
            v: [
                g["token", "lmcache_driven", w, size, v][i]
                for g in groups
                for i in range(4)
            ]
            for v in names
        }
        scores = {v: stats(runs[v], size * 36) for v in names}
        for metric in scores["R1"]:
            high = metric in {"Throughput", "Payload rate"}
            units = {"Throughput": "req/s ↑", "Payload rate": "GiB/s ↑"}.get(
                metric, "ms ↓"
            )
            prefix = [w, size * 256, size * 36, metric, units]
            values = [scores[v][metric] for v in names]
            display = [f"{x:.3f}" for x in values]
            diffs = [
                delta(scores[a][metric], scores[b][metric], high) for a, b in contrasts
            ]
            factors = [
                factor(scores[a][metric], scores[b][metric], high) for a, b in contrasts
            ]
            wins = 0
            for i in range(len(groups) * 4):
                s = {v: stats([runs[v][i]], size * 36)[metric] for v in names}
                rr = [delta(s[a], s[b], high) for a, b in contrasts]
                wins += rr[0] > 0
                paired.append(prefix + [i + 1] + list(s.values()) + rr)
            allrows.append(prefix + values + diffs + [wins])
            details.append(
                row(
                    w,
                    size * 256,
                    metric + " [" + units + "]",
                    *display,
                    *factors,
                    f"{wins}/{len(groups) * 4}",
                )
            )
            if metric in [
                "Throughput",
                "GPU ready p50",
                "Lookup p50",
                "Retrieve + sync p50",
                "GPU ready p99",
                "Complete p50",
            ]:
                if metric == "GPU ready p50":
                    summary.append(
                        row(
                            w,
                            size * 256,
                            *display,
                            factors[0],
                            factors[1],
                            factors[4],
                            f"{wins}/{len(groups) * 4}",
                        )
                    )
                print(
                    w, size * 256, metric, *display, *(f"{x:+.2f}" for x in diffs), wins
                )
header = ["Callers", "Tokens", "MiB", "Metric", "Unit"]
base = list(names.values()) + [a + " (%)" for a in labels]
for suffix, rows, cols in [
    ("metrics", allrows, header + base + ["On vs on wins"]),
    ("rounds", paired, header + ["Round"] + base),
]:
    with open(
        group + "-" + suffix + ".csv", "w", encoding="utf-8-sig", newline=""
    ) as f:
        wr = csv.writer(f, lineterminator="\n")
        wr.writerow(cols)
        wr.writerows(rows)
Path(group + ".md").write_text(
    f"# {group} · GPU-ready p50 [ms ↓]\n\n"
    + "On and off refer to contiguous NHD block coalescing. A vs B uses max(A,B)/min(A,B). 🟢 A wins, 🔴 B wins, ⚪ tie. Latency savings = (B−A)/B. Rate gains = (A−B)/B. Positive percentages favor A. Wins compare #79 (line1) on with Python on in the same round.\n\n"
    + table(
        ["Callers", "Tokens", *names.values(), labels[0], labels[1], labels[4], "Wins"],
        summary,
    )
    + "\n## All 108 metrics\n\n"
    + "\n".join(
        f"### {w} caller{'s' if w > 1 else ''} · {tokens:,} tokens · {tokens * 36 // 256} MiB\n\n"
        + table(
            ["Metric", *names.values(), *labels, "Wins"],
            ["|" + r.split("|", 3)[3] for r in details[i * 18 : (i + 1) * 18]],
        )
        for i, (w, tokens) in enumerate(
            (w, t) for w in (1, 4) for t in (256, 1024, 4096)
        )
    )
)
print("wins", *[sum(r[9 + i] > 0 for r in allrows) for i in range(len(contrasts))])
print(
    "worst",
    [
        (x[0], x[1], x[3], round(x[9], 2))
        for x in sorted(allrows, key=lambda r: r[9])[:5]
    ],
)
