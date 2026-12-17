"""Re-score GPU-ready reads from per-request monotonic timestamps."""

import csv
import gzip
import json
import math
from collections import defaultdict
from pathlib import Path
from statistics import median

E, L = "engine_driven", "lmcache_driven"
SIZES = {1: 36, 4: 144, 16: 576}
RAW = Path("raw")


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


def load(group):
    path = RAW / group
    with gzip.open(path / "requests.jsonl.gz", "rt") as f:
        rows = list(map(json.loads, f))
    with (path / "servers.csv").open() as f:
        servers = list(csv.DictReader(f))
    assert len(rows) == len(servers) * 6
    groups = defaultdict(dict)
    last = prev = 0
    for i, s in enumerate(servers):
        v = s["variant"]
        trial = int(s["round"])
        assert last < int(s["start_ns"]) < int(s["end_ns"])
        last = int(s["end_ns"])
        assert s["grpc"] == "aio" and s["policies"] == s["l1"] == (
            "python" if v == "python" else "rust"
        )
        for j, r in enumerate(rows[i * 6 : i * 6 + 6]):
            size, w = list(SIZES)[j // 2], (1, 4)[j % 2]
            assert (r["variant"], r["round"], r["phase"], r["protocol"]) == (
                v,
                trial,
                s["input"],
                s["protocol"],
            )
            assert r["chunks"] == size and r["bytes"] == SIZES[size] * 2**20
            assert r["cpus"] == list(range(100, 108)) and r["verified"]
            assert r["context"] == (
                "AsyncEngineDrivenTransferContext"
                if s["protocol"] == E
                else "LMCacheDrivenTransferContext"
            )
            assert r["workers"] == len(r["samples"]) == w and r["warmup"] == (
                2 if w == 1 else 1
            )
            for lane in r["samples"]:
                assert (
                    len(lane)
                    == ({1: 16, 4: 8, 16: 4} if w == 1 else {1: 5, 4: 3, 16: 2})[size]
                )
                assert all(a < b < c < d for a, b, c, d in lane)
                assert all(a[-1] < b[0] for a, b in zip(lane, lane[1:]))
            flat = [x for lane in r["samples"] for x in lane]
            assert min(x[0] for x in flat) > prev
            prev = max(x[-1] for x in flat)
            trials = groups[s["input"], s["protocol"], w, size, v]
            assert trial not in trials
            trials[trial] = flat
    assert all(sorted(t) == [0, 1, 2, 3] for t in groups.values())
    return groups


LEGEND = (
    "**A vs B** shows max(A, B) / min(A, B). 🟢 A wins, 🔴 B wins, ⚪ tie. "
    "Latency ↓ uses (B − A) / B. Rates ↑ use (A − B) / B. Positive means better. "
    "All comparisons use unrounded values. Wins count paired rounds for GPU-ready p50. "
    "P95, p99 and max pool all requests, p50 and rates use the median of four round scores. "
    "P99 can equal the maximum.\n\n"
)


def build(group, variants, labels):
    groups = load(group)
    scores = []
    pairs = []
    pages = []
    summaries = []
    a = variants[-1]
    baselines = variants[:-1]
    assert {key[-1] for key in groups} == set(variants)
    cols = [labels[v] for v in variants] + [
        labels[a] + " vs " + labels[v] for v in baselines
    ]
    for mode, protocol in sorted({k[:2] for k in groups}):
        rows = []
        summary = []
        for w in [1, 4]:
            for c, mib in SIZES.items():
                runs = {
                    v: list(groups[mode, protocol, w, c, v].values()) for v in variants
                }
                sc = {v: stats(x, mib) for v, x in runs.items()}
                for metric, value in sc[a].items():
                    higher = metric in ("Throughput", "Payload rate")
                    unit = {"Throughput": "req/s ↑", "Payload rate": "GiB/s ↑"}.get(
                        metric, "ms ↓"
                    )
                    comp = [factor(value, sc[v][metric], higher) for v in baselines]
                    numeric = [sc[v][metric] for v in variants]
                    display = [f"{x:.3f}" for x in numeric]
                    run_scores = [
                        [stats([runs[v][i]], mib)[metric] for v in variants]
                        for i in range(4)
                    ]
                    key = [mode, protocol, w, 256 * c, mib, metric, unit]
                    scores.append(
                        key
                        + numeric
                        + [delta(value, sc[v][metric], higher) for v in baselines]
                    )
                    for i, rr in enumerate(run_scores):
                        pairs.append(
                            key + [i] + rr + [delta(rr[-1], x, higher) for x in rr[:-1]]
                        )
                    rows.append(
                        row(w, 256 * c, metric + " [" + unit + "]", *display, *comp)
                    )
                    if metric == "GPU ready p50":
                        wins = sum(t[-1] < t[0] for t in run_scores)
                        summary.append(row(w, 256 * c, *display, *comp, f"{wins}/4"))
        title = f"## {mode} · `{protocol}`\n\n"
        summaries.append(
            title + table(["Callers", "Tokens", *cols, "Wins vs Python"], summary)
        )
        pages.append(title + table(["Callers", "Tokens", "Metric", *cols], rows))
    header = ["input", "protocol", "callers", "tokens", "MiB", "metric", "unit"]
    for name, rr, extra in [("metrics", scores, []), ("rounds", pairs, ["round"])]:
        with Path(f"{group}-{name}.csv").open("w") as f:
            writer = csv.writer(f, lineterminator="\n")
            writer.writerow(
                header + extra + variants + [f"{a}_vs_{v}_pct" for v in baselines]
            )
            writer.writerows(rr)
    Path(f"{group}.md").write_text(
        f"# {group} · GPU-ready p50 [ms ↓]\n\n[Method](METHOD.md) · [Raw timestamps](raw/{group}/requests.jsonl.gz) · [Metrics]({group}-metrics.csv) · [Rounds]({group}-rounds.csv)\n\n"
        + (
            "**Disturbed GPU Desk window. See the [clean repeat](repeat.md).**\n\n"
            if group == "fifth"
            else ""
        )
        + LEGEND
        + "\n".join(summaries + ["# Complete comparison\n"] + pages)
    )
    for name in (
        "GPU ready p50",
        "Lookup p50",
        "Retrieve + sync p50",
        "Complete p50",
        "Throughput",
        "GPU ready p99",
        "all",
    ):
        rows = [r for r in scores if name == "all" or r[5] == name]
        print(
            group,
            name,
            [
                (
                    sum(r[j] > 0 for r in rows),
                    round(min(r[j] for r in rows), 2),
                    round(max(r[j] for r in rows), 2),
                )
                for j in range(-len(baselines), 0)
            ],
        )


if __name__ == "__main__":
    assert __debug__
    for group, variants in json.loads(Path("groups.json").read_text()).items():
        if (RAW / group).is_dir():
            build(group, list(variants), variants)
