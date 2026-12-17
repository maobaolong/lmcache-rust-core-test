"""Validate all matched cells, compute statistics and produce GitHub tables."""

from __future__ import annotations
import csv
import gzip
import json
import math
from collections import defaultdict
from pathlib import Path
from statistics import median

E, L = "engine_driven", "lmcache_driven"
SIZES = (4, 128, 512)
PHASES = {"single": (6, 1, 55), "concurrent": (4, 4, 40), "confirm": (4, 1, 300)}
LABEL = {
    "single": "Single caller",
    "concurrent": "Four callers",
    "confirm": "Longer single-caller confirmation",
}
INPUT = {"token": "Token IDs", "hash": "Client hashes"}
NAME = {"full": "#75 Full (line1)", "rust": "#75 L1 only (line1)"}
RAW = Path("raw")


def load():
    groups = defaultdict(dict)
    with gzip.open(RAW / "requests.jsonl.gz", "rt") as f:
        data = [json.loads(line) for line in f]
    with (RAW / "servers.csv").open() as f:
        servers = list(csv.DictReader(f))
    assert len(servers) == 136 and len(data) == 408
    prev_end = 0
    prev_stamp = 0
    for i, s in enumerate(servers):
        assert prev_end < int(s["start_ns"]) < int(s["end_ns"])
        prev_end = int(s["end_ns"])
        r = int(s["round"])
        order = "EL" if r % 2 == 0 else "LE"
        assert s["order"] == order
        assert s["protocol"] == {"E": E, "L": L}[order[i % 2]]
        if i % 2:
            for k in ("phase", "input", "round", "backend"):
                assert servers[i - 1][k] == s[k]
        assert s["storage_and_policies"] == (
            "rust" if s["backend"] == "full" else "python"
        )
        assert s["l1"] == ("python" if s["backend"] == "python" else "rust")
        for size, row in zip(SIZES, data[3 * i : 3 * i + 3], strict=True):
            assert (
                row["chunks"] == size
                and row["round"] == r
                and row["mode"] == s["input"]
            )
            assert row["trial"] == int(s["position"]) // 2
            assert all(row[k] == s[k] for k in ("phase", "backend", "protocol"))
            assert row["pool"] == s["l1"] and row["cpus"] == list(range(44, 52))
            assert not any(
                row[field]
                for field in ("read_locks", "write_locks", "sessions", "jobs")
            )
            n, w, rep = PHASES[row["phase"]]
            assert 0 <= r < n and row["workers"] == len(row["samples"]) == w
            for samples in row["samples"]:
                assert len(samples) == rep
                assert all(x < y < z for x, y, z in samples)
                assert all(a[2] < b[0] for a, b in zip(samples, samples[1:]))
            flat = [t for caller in row["samples"] for t in caller]
            assert min(t[0] for t in flat) > prev_stamp
            prev_stamp = max(t[2] for t in flat)
            group = groups[
                row["phase"], row["mode"], size, row["backend"], row["protocol"]
            ]
            assert r not in group
            group[r] = flat
    assert len(groups) == 84
    return groups


def stats(trials):
    values = {}
    for name, idx in (("Read", 2), ("Lookup", 1)):
        durations = [[(t[idx] - t[0]) / 1e6 for t in run] for run in trials]
        all_reads = sorted(v for arr in durations for v in arr)
        values[name + " p50"] = median(median(run) for run in durations)
        for p in (95, 99):
            values[f"{name} p{p}"] = all_reads[math.ceil(len(all_reads) * p / 100) - 1]
        values[name + " max"] = all_reads[-1]
    values["Throughput"] = median(
        len(run) * 1e9 / (max(t[2] for t in run) - min(t[0] for t in run))
        for run in trials
    )
    return values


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
    results = []
    pairs = []
    sections = []
    highlights = []
    for phase, (n, w, repeat) in PHASES.items():
        for inp in INPUT:
            for backend in ["full", "rust"] if phase == "single" else ["full"]:
                label = NAME[backend]
                title = f"{LABEL[phase]} · {INPUT[inp]} · {label} · {n * w * repeat} reads per cell"
                headers = [
                    "Chunks",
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
                lines = []
                for size in SIZES:
                    sets = [
                        groups[phase, inp, size, b, p]
                        for b in ("python", backend)
                        for p in (E, L)
                    ]
                    assert all(sorted(a) == list(range(n)) for a in sets)
                    totals = [stats(list(a.values())) for a in sets]
                    rounds = [[stats([a[j]]) for a in sets] for j in range(n)]
                    for metric in totals[0]:
                        up = metric == "Throughput"
                        unit = "reads/s" if up else "ms"
                        desc = f"{metric} [{unit}] {'↑' if up else '↓'}"
                        pe, pl, e, lm = [t[metric] for t in totals]
                        comparisons = [(e, pe), (lm, pl), (lm, e), (pl, pe)]
                        lines.append(
                            row(
                                size,
                                desc,
                                *[f"{t:.4f}" for t in (pe, pl, e, lm)],
                                *[factor(a, b, up) for a, b in comparisons],
                            )
                        )
                        key = [phase, inp, backend, size, metric, unit]
                        wins = 0
                        for j, trial in enumerate(rounds):
                            vals = [t[metric] for t in trial]
                            relative = delta(vals[3], vals[2], up)
                            wins += relative > 0
                            pairs.append(
                                [*key, j, "LE" if j % 2 else "EL", *vals, relative]
                            )
                        results.append(
                            [
                                *key,
                                pe,
                                pl,
                                e,
                                lm,
                                *[delta(a, b, up) for a, b in comparisons],
                                wins,
                                n,
                            ]
                        )
                        if backend == "full" and metric in (
                            "Read p50",
                            "Read p99",
                            "Throughput",
                        ):
                            highlights.append(
                                row(
                                    LABEL[phase],
                                    INPUT[inp],
                                    size,
                                    desc,
                                    f"{e:.3f}",
                                    f"{lm:.3f}",
                                    factor(lm, e, up),
                                    f"{wins}/{n}",
                                )
                            )
                sections.append((title, table(headers, lines)))
    assert len(results) == 216
    base = ["study", "input", "configuration", "chunks", "metric", "unit"]
    names = ["python_engine", "python_lmcache", "line1_engine", "line1_lmcache"]
    for path, header, rows in [
        (
            "metrics.csv",
            base
            + names
            + [
                "engine_vs_python_pct",
                "lmcache_vs_python_pct",
                "line1_L_vs_E_pct",
                "python_L_vs_E_pct",
                "line1_L_wins",
                "pairs",
            ],
            results,
        ),
        ("pairs.csv", base + ["round", "order"] + names + ["line1_L_vs_E_pct"], pairs),
    ]:
        with open(path, "w") as f:
            writer = csv.writer(f, lineterminator="\n")
            writer.writerow(header)
            writer.writerows(rows)
    legend = "E = `engine_driven` (inline). L = `lmcache_driven` (CPU SHM). Read covers lookup through END_SESSION. Lookup includes prefetch wait. For A vs B, 🟢 favors A, 🔴 favors B and ⚪ marks a tie. The factor is the larger value divided by the smaller. The signed percentage uses B as denominator, with positive meaning better. Latency ↓ and throughput ↑."
    detail = "\n\n".join(
        f"<details>\n<summary>{title}</summary>\n\n{body}\n</details>"
        for title, body in sections
    )
    Path("tables.md").write_text(
        "# All paired RPC metrics\n\n[Overview](README.md) · [Method](METHOD.md) · [Unrounded values](metrics.csv) · [Paired trials](pairs.csv)\n\n"
        + legend
        + "\n\n"
        + detail
        + "\n"
    )
    Path("summary.md").write_text(
        "# Mode comparison · #75 Full (line1)\n\n[All metrics and Python controls](tables.md) · [Raw samples](raw/requests.jsonl.gz)\n\n"
        + legend
        + " Wins count individual trial pairs favoring L.\n\n"
        + table(
            [
                "Study",
                "Input",
                "Chunks",
                "Metric",
                "#75 Full (line1) E",
                "#75 Full (line1) L",
                "#75 Full (line1) L vs #75 Full (line1) E",
                "L wins",
            ],
            highlights,
        )
    )
    print(
        len(results),
        "metrics,",
        len(pairs),
        "individual comparisons,",
        sum(len(q) for group in groups.values() for q in group.values()),
        "reads",
    )


if __name__ == "__main__":
    main()
