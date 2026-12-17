"""Re-score GPU-ready reads from per-request monotonic timestamps."""

import csv
import gzip
import json
import math
from collections import defaultdict
from pathlib import Path
from statistics import median

E, L = "engine_driven", "lmcache_driven"
INPUT = {"token": "Token IDs", "hash": "Client hashes"}
NAME = {"full": "#75 Full (line1)", "rust": "#75 L1 only (line1)"}
SIZES = {1: 36, 4: 144, 16: 576}
RAW = Path("raw")


def load():
    groups = defaultdict(dict)
    with gzip.open(RAW / "requests.jsonl.gz", "rt") as f:
        rows = list(map(json.loads, f))
    with (RAW / "servers.csv").open() as f:
        servers = list(csv.DictReader(f))
    assert len(servers) == 48 and len(rows) == 240
    last = prev = 0
    pos = 0
    for i, s in enumerate(servers):
        assert last < int(s["start_ns"]) < int(s["end_ns"])
        last = int(s["end_ns"])
        trial = int(s["round"])
        assert s["order"] == ("LE" if trial % 2 else "EL")
        assert s["protocol"] == {"E": E, "L": L}[s["order"][i % 2]]
        if i % 2:
            assert all(s[k] == servers[i - 1][k] for k in ("round", "input", "backend"))
        b = s["backend"]
        assert s["l1"] == ("python" if b == "python" else "rust")
        assert s["policies"] == ("rust" if b == "full" else "python")
        for size in SIZES:
            for w in [1] if b == "rust" else [1, 4]:
                r = rows[pos]
                pos += 1
                assert (
                    r["round"] == trial
                    and r["phase"] == s["input"]
                    and r["backend"] == b
                    and r["protocol"] == s["protocol"]
                )
                assert r["chunks"] == size and r["bytes"] == SIZES[size] * 2**20
                assert r["cpus"] == list(range(100, 108)) and r["verified"]
                assert r["context"] == (
                    "AsyncEngineDrivenTransferContext"
                    if r["protocol"] == E
                    else "LMCacheDrivenTransferContext"
                )
                assert r["workers"] == len(r["samples"]) == w and r["warmup"] == (
                    2 if w == 1 else 1
                )
                count = ({1: 16, 4: 8, 16: 4} if w == 1 else {1: 5, 4: 3, 16: 2})[size]
                for lane in r["samples"]:
                    assert len(lane) == count
                    assert all(a < x < g < z for a, x, g, z in lane)
                    assert all(a[-1] < z[0] for a, z in zip(lane, lane[1:]))
                flat = [x for lane in r["samples"] for x in lane]
                assert min(x[0] for x in flat) > prev
                prev = max(x[-1] for x in flat)
                trials = groups[r["phase"], w, size, b, r["protocol"]]
                assert trial not in trials
                trials[trial] = flat
    assert pos == len(rows) and len(groups) == 60
    assert all(sorted(t) == [0, 1, 2, 3] for t in groups.values())
    return groups


def stats(runs, mib):
    scores = {}
    for label, start, stop in [
        ("GPU ready", 0, 2),
        ("Lookup", 0, 1),
        ("Retrieve + sync", 1, 2),
        ("Complete", 0, 3),
    ]:
        blocks = [[(x[stop] - x[start]) / 1e6 for x in run] for run in runs]
        samples = sorted(t for block in blocks for t in block)
        scores[label + " p50"] = median(map(median, blocks))
        for pct in (95, 99):
            scores[f"{label} p{pct}"] = samples[math.ceil(len(samples) * pct / 100) - 1]
        scores[label + " max"] = samples[-1]
    scores["Throughput"] = median(
        len(run) * 1e9 / (max(t[3] for t in run) - min(t[0] for t in run))
        for run in runs
    )
    scores["Payload rate"] = scores["Throughput"] * mib / 1024
    return scores


def delta(a, b, higher):
    return (100 if higher else -100) * (a - b) / b


def factor(a, b, higher):
    if a <= 0 or b <= 0:
        return "—"
    pct = delta(a, b, higher)
    if pct == 0:
        return "⚪ 1.00× (0%)"
    f = max(a, b) / min(a, b)
    win = "🟢" if pct > 0 else "🔴"
    digits = 2
    while round(f, digits) == 1 and digits < 7:
        digits += 1
    return f"{win} {f:.{digits}f}× ({pct:+.2f}%)"


def row(*cells):
    return "|" + "|".join(map(str, cells)) + "|\n"


def table(cols, rows):
    return row(*cols) + row(*(["---"] * len(cols))) + "".join(rows)


def main():
    assert __debug__
    groups = load()
    lines = []
    pairs = []
    sections = []
    intro = "E = `engine_driven` inline. L = `lmcache_driven` CUDA IPC. A vs B uses max(A,B) / min(A,B). 🟢 A wins, 🔴 B wins, ⚪ tie. Percent change uses B as the denominator and positive means better. Latency ↓ and throughput ↑. Each Python comparison uses the same transfer mode."
    paths = "[Method](METHOD.md) · [Raw timestamps](raw/requests.jsonl.gz) · [Unrounded results](metrics.csv) · [Individual rounds](pairs.csv)"
    highlights = []
    for backend, w in [("full", 1), ("full", 4), ("rust", 1)]:
        label = NAME[backend]
        headers = [
            "Tokens",
            "Metric",
            "Python E",
            "Python L",
            label + " E",
            label + " L",
            label + " E vs Python E",
            label + " L vs Python L",
            label + " L vs " + label + " E",
            "Python L vs Python E",
        ]
        for inp, desc in INPUT.items():
            data = []
            for size, mib in SIZES.items():
                trials = [
                    groups[inp, w, size, b, p]
                    for b in ("python", backend)
                    for p in (E, L)
                ]
                overall = [stats(list(t.values()), mib) for t in trials]
                rounds = [[stats([t[i]], mib) for t in trials] for i in range(4)]
                count = sum(map(len, trials[0].values()))
                for metric in overall[0]:
                    unit = {"Throughput": "reads/s", "Payload rate": "GiB/s"}.get(
                        metric, "ms"
                    )
                    up = unit != "ms"
                    metric_desc = f"{metric} [{unit}] {'↑' if up else '↓'}"
                    vals = [t[metric] for t in overall]
                    pe, pl, e, lm = vals
                    comp = [(e, pe), (lm, pl), (lm, e), (pl, pe)]
                    fmt = [factor(a, b, up) for a, b in comp]
                    data.append(
                        row(size * 256, metric_desc, *[f"{x:.4f}" for x in vals], *fmt)
                    )
                    key = [backend, inp, w, size, size * 256, mib, metric, unit]
                    wins = 0
                    for i, trial in enumerate(rounds):
                        v = [t[metric] for t in trial]
                        gain = delta(v[3], v[2], up)
                        pairs.append([*key, i, "LE" if i % 2 else "EL", *v, gain])
                        wins += gain > 0
                    lines.append(
                        [*key, count, *vals, *[delta(a, b, up) for a, b in comp], wins]
                    )
                    if metric == "GPU ready p50" and backend == "full":
                        highlights.append(
                            row(
                                w,
                                desc,
                                size * 256,
                                mib,
                                f"{e:.3f}",
                                f"{lm:.3f}",
                                *fmt[:3],
                                f"{wins}/4",
                            )
                        )
            title = f"{label} · {desc} · {w} caller" + ("s" if w > 1 else "")
            sections.append(
                f"<details>\n<summary>{title}</summary>\n\n"
                + table(headers, data)
                + "\n</details>"
            )
    assert len(lines) == 324 and len(pairs) == 1296
    keys = "backend input callers chunks tokens MiB metric unit".split()
    values = "python_engine python_lmcache line1_engine line1_lmcache".split()
    for file, head, results in [
        (
            "metrics.csv",
            keys
            + ["reads_per_arm"]
            + values
            + "engine_vs_python_pct lmcache_vs_python_pct line1_L_vs_E_pct python_L_vs_E_pct line1_L_wins".split(),
            lines,
        ),
        ("pairs.csv", keys + ["round", "order"] + values + ["line1_L_vs_E_pct"], pairs),
    ]:
        with open(file, "w") as f:
            writer = csv.writer(f, lineterminator="\n")
            writer.writerow(head)
            writer.writerows(results)
    Path("tables.md").write_text(
        "# All GPU transfer results\n\n"
        + paths
        + "\n\n"
        + intro
        + "\n\n"
        + "\n\n".join(sections)
        + "\n"
    )
    label = NAME["full"]
    Path("summary.md").write_text(
        "# GPU ready p50 · ms ↓\n\n"
        + paths
        + "\n\n"
        + intro
        + " Wins count paired rounds with lower L latency.\n\n"
        + table(
            [
                "Callers",
                "Input",
                "Tokens",
                "MiB",
                label + " E",
                label + " L",
                label + " E vs Python E",
                label + " L vs Python L",
                label + " L vs " + label + " E",
                "L wins",
            ],
            highlights,
        )
    )
    print(
        len(lines),
        "metric comparisons",
        sum(len(t) for g in groups.values() for t in g.values()),
        "measured reads",
    )


if __name__ == "__main__":
    main()
