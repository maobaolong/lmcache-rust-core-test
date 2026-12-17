"""Count backend wins within the same round and transfer mode."""

from pathlib import Path
import csv
from report import factor, delta, table, row


def main():
    with open("pairs.csv") as f:
        pairs = list(csv.DictReader(f))
    with open("metrics.csv") as f:
        overall = list(csv.DictReader(f))
    results = []
    for r in overall:
        if r["metric"] != "GPU ready p50" or r["backend"] != "full":
            continue
        group = [
            p
            for p in pairs
            if all(
                r[k] == p[k]
                for k in ("backend", "metric", "input", "tokens", "callers")
            )
        ]
        assert len(group) == 4
        cols = [r["callers"], r["input"], r["tokens"]]
        for arm in ("engine", "lmcache"):
            a, b = "line1_" + arm, "python_" + arm
            diffs = [delta(float(p[a]), float(p[b]), False) for p in group]
            cols.extend(
                [
                    factor(float(r[a]), float(r[b]), False),
                    f"{sum(x > 0 for x in diffs)}/4",
                    f"{min(diffs):+.2f}% to {max(diffs):+.2f}%",
                ]
            )
        results.append(row(*cols))
    text = """# GPU-ready p50 ↓ by round

[Overall results](README.md) · [Per-round values](pairs.csv)

Compare #75 Full (line1) with Python on the same transfer path. E = inline, L = CUDA IPC. A win means lower p50 in the same round. The range shows the lowest and highest percentage reduction across the four rounds. It is descriptive, without a significance test. The colored comparison uses the median of each arm's round medians. 🟢 favors #75 Full (line1), 🔴 favors Python.

"""
    columns = [
        "Callers",
        "Input",
        "Tokens",
        "#75 Full (line1) E vs Python E",
        "E wins",
        "E range",
        "#75 Full (line1) L vs Python L",
        "L wins",
        "L range",
    ]
    Path("stability.md").write_text(text + table(columns, results))


if __name__ == "__main__":
    main()
