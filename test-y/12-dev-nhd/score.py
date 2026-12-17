"""Generate all benchmark statistics from the CLI's unrounded per-sequence results."""

from pathlib import Path
import collections
import csv
import json
import math
import statistics as stats

data = [json.loads(line) for line in Path("samples.jsonl").read_text().splitlines()]
assert len(data) == 32
cases = [
    (256, "sequential"),
    (1024, "sequential"),
    (4096, "sequential"),
    (4096, "random"),
]
assert [(r["round"], r["variant"], r["tokens"], r["allocation"]) for r in data] == [
    (i, v, t, a)
    for i in range(1, 5)
    for v in (["dev", "pr"] if i % 2 else ["pr", "dev"])
    for t, a in (cases if i % 2 else reversed(cases))
]
n = data[0]["completed_runs"]
checks = set(data[0]["checks"])
assert {
    "cold_full_miss",
    "warm_full_hit",
    "checksum_match",
    "warm_retrieve_succeeded",
} <= checks
ops = ["cold.lookup", "cold.store", "warm.lookup", "warm.retrieve"]
values = collections.defaultdict(list)
for r in data:
    assert r["completed_runs"] == n and not r["interrupted"]
    assert set(r["checks"]) == checks and all(
        v == [True] * n for v in r["checks"].values()
    )
    assert set(r["latencies_ms"]) == set(ops)
    numbers = {
        "Loop [s ↓]": r["elapsed_seconds"],
        "Cold + warm pairs [pairs/s ↑]": n / r["elapsed_seconds"],
    }
    for op in ops:
        v = sorted(r["latencies_ms"][op])
        assert len(v) == n and all(math.isfinite(x) and x > 0 for x in v)
        for k, x in [
            ("mean", stats.mean(v)),
            ("min", v[0]),
            ("max", v[-1]),
            ("p50", v[math.ceil(n * 0.5) - 1]),
            ("p95", v[math.ceil(n * 0.95) - 1]),
            ("p99", v[math.ceil(n * 0.99) - 1]),
        ]:
            numbers[f"{op} {k} [ms ↓]"] = x
    for k, v in numbers.items():
        values[r["tokens"], r["allocation"], k, r["variant"]].append(v)

notation = (
    "A is the Python PR. B is Python dev. Values are medians of four run statistics. "
    "🟢 favors A, 🔴 favors B, ⚪ marks a tie. The ratio is larger / smaller. "
    "For lower-is-better metrics the percentage is (B − A) / B. For rates it is (A − B) / B. "
    "Wins count paired rounds. Percentiles use the CLI nearest rank. We add p95. "
    "When there are fewer than 100 samples per run, p99 is the maximum."
)


def render(stem, body, values, numbers):
    rows = []
    for t, a in cases:
        body += [
            f"## {t} tokens · {a}",
            "",
            "|Metric|B · dev|A · PR|A vs B|A wins|",
            "|---|---:|---:|---:|---:|",
        ]
        for k in numbers:
            x, y = [values[t, a, k, v] for v in ("pr", "dev")]
            A, B = stats.median(x), stats.median(y)
            sign = 1 if "↑" in k else -1
            pct = 100 * sign * (A - B) / B
            ratio = max(A, B) / min(A, B)
            w = sum((i - j) * sign > 0 for i, j in zip(x, y, strict=True))
            color = "🟢" if pct > 0 else ("🔴" if pct < 0 else "⚪")
            body.append(
                f"|{k}|{B:.4f}|{A:.4f}|{color} {ratio:.2f}× ({pct:+.2f}%)|{w}/4|"
            )
            rows.append([t, a, k, B, A, pct, ratio, w, *y, *x])
        body.append("")
    Path(f"{stem}.md").write_text("\n".join(body))
    with open(f"{stem}.csv", "w", newline="") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(
            [
                "tokens",
                "allocation",
                "metric",
                "dev",
                "pr",
                "gain_pct",
                "factor",
                "wins",
            ]
            + [f"{v}_{i}" for v in ("dev", "pr") for i in range(1, 5)]
        )
        out.writerows(rows)


body = [
    "# All LMCache Server benchmark metrics",
    "",
    f"Each of the 32 runs completed {n} cold/warm pairs. All {len(data) * n} pairs passed each check. "
    "Each of the four operations has one latency sample per pair.",
    "",
    ", ".join(f"`{k}`" for k in sorted(checks)),
    "",
    notation,
    "",
]
render("metrics", body, values, numbers)
# Repeated hits with a fresh instance registration, after CLI measurement.
hits = [json.loads(line) for line in Path("hits.jsonl").read_text().splitlines()]
values.clear()
for r, cli in zip(hits, data, strict=True):
    assert all(r[k] == cli[k] for k in ["tokens", "allocation", "round", "variant"])
    assert len(r["samples_ms"]) == 110 and r["warmup"] == 10
    m = r["samples_ms"][10:]
    assert all(
        0 < lookup + transfer <= ready <= end and math.isfinite(end)
        for lookup, transfer, ready, end in m
    )
    numbers = {
        "Serial hit throughput [req/s ↑]": 1000 / stats.mean(row[3] for row in m)
    }
    for op, seq in zip(r["columns"], zip(*m, strict=True), strict=True):
        v = sorted(seq)
        for k, x in [
            ("mean", stats.mean(v)),
            ("min", v[0]),
            ("max", v[-1]),
            ("p50", v[49]),
            ("p95", v[94]),
            ("p99", v[98]),
        ]:
            numbers[f"{op} {k} [ms ↓]"] = x
    for k, v in numbers.items():
        values[r["tokens"], r["allocation"], k, r["variant"]].append(v)
body = [
    "# Repeated hits",
    "",
    "Each run reuses the last stored key with a fresh client and unique request IDs. "
    "We omit ten warm-ups and time 100 hits. See the README for timing boundaries.",
    "",
    notation,
    "",
]
render("hits", body, values, numbers)
