"""Build the short group index and leave individual comparisons in each report."""

import sys
from pathlib import Path

from metrics import iscore, pct, schema
from report import collect, names, order, purpose, summarize, table


def overview(root):
    data = {
        k: summarize(t)
        for k, t in collect(root.glob("0*-x-step*/raw/*/*/*.json")).items()
    }
    rows = []
    for c in order:
        if c not in data or "public" not in data[c]:
            continue
        item = data[c]
        name = names[c]
        link = f"{order.index(c) + 1:02d}-x-step{c[1]}/"
        pr = f"https://github.com/maobaolong/LMCache/pull/{61 + int(c[1])}"

        def score(b):
            return [
                pct(v, data[b]["public"][k], schema["public"][k][1])
                for k, v in item["public"].items()
                if iscore(k)
            ]

        good = sum(x > 0 for x in score("python"))
        worse = sum(x < -10 for x in score("step7"))
        rows.append(
            [f"[{name}]({link}) · [PR]({pr})", purpose[c], f"{good}/58", str(worse)]
        )
    content = """# LMCache Rust Core tests

CPU-only runs on yotta-26. Each folder contains its full comparison, measurements and raw data. Both counts below cover the 58 core ObjectKey metrics. Open a report for production paths, tail latency, memory and worker diagnostics.

"""
    content += table(
        ["Report", "What changed", "Wins vs Python", "Losses >10% vs #42 (line1)"], rows
    )
    content += "\n[How to reproduce](METHOD.md) · [Run order](timeline.csv) · [x-step8 investigation](01-x-step8/ANALYSIS.md) · [Issue #54](https://github.com/maobaolong/LMCache/issues/54)\n"
    (root / "README.md").write_text(content)


if __name__ == "__main__":
    overview(Path(sys.argv[1]))
