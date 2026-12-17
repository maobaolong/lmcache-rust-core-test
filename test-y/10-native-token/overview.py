"""Build the stage scorecard and the combined comparison table."""

import csv
import json
from pathlib import Path

from report import L, E, LEGEND, factor, row, table, build

groups = json.loads(Path("groups.json").read_text())
links = []
parts = []
rollup = []
for group, labels in groups.items():
    if not Path("raw", group).is_dir():
        continue
    build(group, list(labels), labels)
    current = list(labels)[-1]
    with open(group + "-metrics.csv") as f:
        data = list(csv.DictReader(f))
    title = group + (" (disturbed)" if group == "fifth" else "")
    parts.append(
        "<details>\n<summary>"
        + title.capitalize()
        + " · "
        + labels[current]
        + " · "
        + str(len(data))
        + " metrics</summary>\n\n"
        + Path(group + ".md").read_text().split("# Complete comparison\n\n")[-1]
        + "\n</details>\n"
    )
    for protocol in (L, E):
        rows = [r for r in data if r["protocol"] == protocol]
        if not rows:
            continue
        assert len(rows) == 108
        for b in list(labels)[:-1]:
            col = f"{current}_vs_{b}_pct"

            def rng(m):
                a = [float(r[col]) for r in rows if r["metric"] == m]
                return f"{sum(x > 0 for x in a)}/6 ({min(a):+.2f}% to {max(a):+.2f}%)"

            rollup.append(
                row(
                    f"[{title}]({group}.md)",
                    protocol,
                    labels[current] + " vs " + labels[b],
                    rng("GPU ready p50"),
                    rng("GPU ready p99"),
                    rng("Throughput"),
                    f"{sum(float(r[col]) > 0 for r in rows)}/108",
                )
            )
    links.append(
        f"[{title}]({group}.md) · [Metrics]({group}-metrics.csv) · [Round pairs]({group}-rounds.csv) · [Raw requests](raw/{group}/requests.jsonl.gz) · [Servers](raw/{group}/servers.csv)"
    )
Path("tables.md").write_text(
    "# All measurements\n\n" + LEGEND + "\n\n".join(links) + "\n\n" + "\n".join(parts)
)
Path("scorecard.md").write_text(
    "# Stage comparisons\n\nEach cell counts wins for A in A vs B. Ranges cover all six loads including regressions. A win in one run does not establish statistical significance. Each 108 includes p99 and max as separate reported statistics, and both rate units.\n\n"
    + table(
        [
            "Group",
            "Mode",
            "A vs B",
            "GPU ready p50",
            "GPU ready p99",
            "Throughput",
            "All",
        ],
        rollup,
    )
    + "\n[All rows](tables.md) · [Method](METHOD.md)\n"
)
