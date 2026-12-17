"""Validate the archived CPU SHM runs and regenerate all comparison tables."""

import csv
import gzip
import json
import math
from collections import defaultdict
from pathlib import Path
from statistics import median

assert __debug__
raw = Path("raw")
groups = defaultdict(dict)
traces = {}
with gzip.open(raw / "samples.jsonl.gz", "rt") as stream:
    for line in stream:
        r = json.loads(line)
        assert not any(r[f] for f in ("read_locks", "write_locks", "jobs", "sessions"))
        assert r["pool"] == ("python" if r["backend"] == "python" else "rust")
        samples = r["samples"]
        group, trial = r["group"].split("/")
        assert len(samples) == r["workers"]
        for lane in samples:
            assert len(lane) == (
                15
                if group == "probe"
                else 300
                if group.endswith("-long")
                else 55
                if r["workers"] == 1
                else 40
            )
            assert all(x < y < z for x, y, z in lane)
            assert all(a[2] < b[0] for a, b in zip(lane, lane[1:]))
        flat = [v for lane in samples for v in lane]
        if group == "probe":
            traces[trial, r["chunks"]] = flat
        else:
            block, version = trial.split("-")
            assert group in (
                "recheck",
                f"{r['mode']}-long",
                f"{r['mode']}-{r['workers']}",
            )
            cell = groups[group, r["chunks"], r["backend"], version]
            assert int(block) not in cell
            cell[int(block)] = flat
sizes = [4, 128, 512]
labels = {"full": "Full", "rust": "Rust L1", "python": "Python"}


def stats(cell, n):
    assert sorted(cell) == list(range(n))
    blocks = [cell[i] for i in range(n)]
    values = {}
    for metric, idx in (("Complete", 2), ("Lookup", 1)):
        trials = [[(a[idx] - a[0]) / 1e6 for a in b] for b in blocks]
        flat = sorted(v for b in trials for v in b)
        values[metric + " p50"] = median(map(median, trials))
        for q in (95, 99):
            values[metric + f" p{q}"] = flat[math.ceil(q * len(flat) / 100) - 1]
        values[metric + " max"] = flat[-1]
    values["Throughput"] = median(
        len(b) * 1e9 / (max(x[2] for x in b) - min(x[0] for x in b)) for b in blocks
    )
    return values


def change(a, b, up):
    return (1 if up else -1) * 100 * (a - b) / b


def fmt(a, b, up):
    d = change(a, b, up)
    if d == 0:
        return "⚪ 1.00× (0.00%)"
    ratio = max(a / b, b / a)
    digits = 3 if ratio < 1.005 else 2
    return f"{'🟢 +' if d > 0 else '🔴 −'}{ratio:.{digits}f}× ({d:+.2f}%)"


def table(columns, rows):
    return (
        "\n".join(
            "|" + "|".join(map(str, r)) + "|"
            for r in [columns, ["---"] * len(columns), *rows]
        )
        + "\n\n"
    )


def pct(a, b, up=False):
    return f"{change(a, b, up):+.2f}%"


report = "# LMCache-driven read results\n\n[Protocol](README.md) · [All samples](raw/samples.jsonl.gz) · [Unrounded values](metrics.csv) · [Coverage](coverage.md)\n\nEach Python comparison uses the same revision, input type and number of callers. Positive favors the candidate. Throughput measures complete reads/s. Other metrics use ms.\n\n"
short = []
exact = []
total = 0
for mode in ("token", "hash"):
    for w in (1, 4):
        g = f"{mode}-{w}"
        n = 6 if w == 1 else 4
        for backend in ["full", "rust", "python"] if w == 1 else ["full", "python"]:
            report += (
                f"## {mode} · {w} caller{'s' if w > 1 else ''} · {labels[backend]}\n\n"
            )
            rows = []
            columns = ["Chunks", "Metric", "#75", "#76", "#76 vs #75"]
            if backend != "python":
                columns += ["#75 vs Python", "#76 vs Python"]
            for size in sizes:

                def pick(b, v):
                    return groups[g, size, b, v]

                a, b, pa, pb = [
                    stats(pick(x, y), n)
                    for x in (backend, "python")
                    for y in ("y8", "y9")
                ]
                total += sum(
                    len(block)
                    for v in ("y8", "y9")
                    for block in pick(backend, v).values()
                )
                for k in a:
                    up = k == "Throughput"
                    item = [
                        size,
                        k + (" ↑" if up else " ↓"),
                        f"{a[k]:.4f}",
                        f"{b[k]:.4f}",
                        fmt(b[k], a[k], up),
                    ]
                    if backend != "python":
                        item.extend([fmt(a[k], pa[k], up), fmt(b[k], pb[k], up)])
                    rows.append(item)
                    exact.append(
                        [
                            mode,
                            w,
                            backend,
                            size,
                            k,
                            a[k],
                            b[k],
                            pa[k],
                            pb[k],
                            change(b[k], a[k], up),
                            change(a[k], pa[k], up),
                            change(b[k], pb[k], up),
                        ]
                    )
                if backend == "full":
                    k = "Complete p50"
                    count = sum(
                        stats({0: pick("full", "y9")[j]}, 1)[k]
                        < stats({0: pick("full", "y8")[j]}, 1)[k]
                        for j in range(n)
                    )
                    short.append(
                        [
                            mode,
                            w,
                            size,
                            f"{a[k]:.3f}",
                            f"{b[k]:.3f}",
                            pct(a[k], pa[k]),
                            pct(b[k], pb[k]),
                            pct(b[k], a[k]),
                            f"{count}/{n}",
                            pct(b["Complete p99"], a["Complete p99"]),
                            pct(b["Throughput"], a["Throughput"], True),
                        ]
                    )
            report += table(columns, rows)
assert total == 27240
with open("metrics.csv", "w") as f:
    wr = csv.writer(f, lineterminator="\n")
    wr.writerow(
        [
            "input",
            "callers",
            "backend",
            "chunks",
            "metric",
            "75",
            "76",
            "75_python",
            "76_python",
            "76_vs_75_pct",
            "75_vs_python_pct",
            "76_vs_python_pct",
        ]
    )
    wr.writerows(exact)
Path("summary.md").write_text(
    "# Full Server · complete read\n\n[Protocol](README.md) · [Full tables](tables.md)\n\nAll Python comparisons are p50 vs the same revision. The last four columns compare #76 against #75. Wins count paired trials with lower p50. Positive means better.\n\n"
    + table(
        [
            "Input",
            "Callers",
            "Chunks",
            "#75 ms",
            "#76 ms",
            "#75 vs Py",
            "#76 vs Py",
            "p50",
            "Wins",
            "p99",
            "Reads/s",
        ],
        short,
    )
)
long_rows = []
for mode in ("token", "hash"):
    for size in sizes:
        blocks = [groups[mode + "-long", size, "full", v] for v in ("y8", "y9")]
        a, b = [stats(cell, 4) for cell in blocks]
        for metric in a:
            up = metric == "Throughput"
            values = [
                [stats({0: cell[j]}, 1)[metric] for j in range(4)] for cell in blocks
            ]
            won = sum(change(y, x, up) > 0 for x, y in zip(*values))
            long_rows.append(
                [
                    mode,
                    size,
                    metric,
                    f"{a[metric]:.4f}",
                    f"{b[metric]:.4f}",
                    fmt(b[metric], a[metric], up),
                    f"{won}/4",
                ]
            )
report += (
    "## Longer single-caller confirmation · Full\n\nFour trials of 300 reads per size per build and input. The last column counts wins for the specified metric on individual trial pairs. Aggregate p95 and p99 use pooled samples.\n\n"
    + table(
        ["Input", "Chunks", "Metric", "#75", "#76", "#76 vs #75", "Wins"], long_rows
    )
)
extra = []
for size in sizes:
    for v in ("y8", "y9"):
        old = stats(groups["token-4", size, "python", v], 4)
        new = stats(groups["recheck", size, "python", v], 2)
        for m in old:
            extra.append(
                [
                    size,
                    "#75" if v == "y8" else "#76",
                    m,
                    f"{old[m]:.4f}",
                    f"{new[m]:.4f}",
                    fmt(new[m], old[m], m == "Throughput"),
                ]
            )
report += (
    "## Supplementary Python control · token · four callers\n\nTwo clean trials per revision vs the original four. These timings are separate from the main comparison.\n\n"
    + table(["Chunks", "Revision", "Metric", "Main", "Repeat", "Repeat vs main"], extra)
)
Path("tables.md").write_text(report)
coverage = []
for variant in ("y8-token", "y9-token", "y8-hash", "y9-hash"):
    path = json.loads((raw / (variant + ".json")).read_text())
    counts = path["counts"]
    packed = variant.endswith("hash")
    for event in ("lookup_native_prefix", "_read_transfer_batch", "finish_native_read"):
        assert counts.get(event, 0) == (69 if packed else 0)
    assert counts.get("prefix_reuse", 0) == (69 if variant == "y9-token" else 0)
    for size in sizes:
        rows = traces[variant, size]
        spans = [
            (a, b, t)
            for a, b, d, n, t in path["spans"]
            if d.endswith("H2D") and n == size
        ]
        assert len(spans) == 23
        for (start, lookup, end), (a, b, t) in zip(rows, spans[8:], strict=True):
            assert start < lookup <= a < b <= end
            assert t == ("RustTransferBatch" if packed else "list")
        total_ns = sum(z - x for x, _, z in rows)
        lookup_ns = sum(y - x for x, y, _ in rows)
        transfer_ns = sum(b - a for a, b, _ in spans[8:])
        coverage.append(
            [
                variant,
                size,
                spans[0][-1],
                f"{total_ns / len(rows) / 1e6:.3f}",
                *[
                    f"{v * 100 / total_ns:.2f}%"
                    for v in (
                        lookup_ns,
                        transfer_ns,
                        total_ns - lookup_ns - transfer_ns,
                    )
                ],
            ]
        )
Path("coverage.md").write_text(
    "# Separate path check · Full\n\n[Protocol](README.md) · [Counters and timestamps](raw/) · [Probe](probe.py)\n\nEach configuration handled 69 full-hit reads, including warmups. Each hash configuration made 69 native prefix lookups, 69 transfer batch reads and 69 native read completions. Token runs used lists. Only #76 token reused 69 lookup prefixes.\n\nAfter eight warmups per size, 15 requests contribute to each traced mean. The transfer column covers the CPU transfer_object_group call including dispatch, object handling and copies. The H2D direction label indicates a retrieve even on the CPU backend. The final column includes other Server work, RPC and client costs. Each row partitions the same wall time.\n\n"
    + table(
        [
            "Build and input",
            "Chunks",
            "Transfer input",
            "Mean ms",
            "Lookup + wait",
            "Transfer",
            "Remainder",
        ],
        coverage,
    )
)
for output in ("summary.md", "coverage.md", "tables.md"):
    path = Path(output)
    path.write_text(path.read_text().rstrip() + "\n")
print("Verified", total, "primary reads,", len(exact), "comparisons")
