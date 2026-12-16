"""Four in-flight callers on the same registered client. Timed unit is one request."""

import json
from collections import defaultdict
from pathlib import Path
from math import ceil
from statistics import median
import sys
from score import compare, table, HERE


def report(p):
    data = defaultdict(list)
    fields = [
        "Complete p50 [ms] ↓",
        "Complete p95 [ms] ↓",
        "Complete p99 [ms] ↓",
        "Max [ms] ↓",
        "Lookup p50 [ms] ↓",
        "Throughput [reads/s] ↑",
    ]
    for i, lane in enumerate(
        ["y8", "frames", "frames", "y8", "frames", "y8", "y8", "frames"], 1
    ):
        rows = (p / "concurrent" / f"{i}-{lane}" / "raw.jsonl").read_text().splitlines()
        for n, r in zip((4, 128, 512), map(json.loads, rows), strict=True):
            assert n == r["size"] and r["backend"] == "full"
            x = r["samples"]
            assert len(x) == 4 and all(len(y) == 40 for y in x)
            reads = [z for worker in x for z in worker]
            assert all(t0 < t1 < t2 for t0, t1, t2 in reads)
            data[n, lane].append(reads)

    def values(blocks):
        assert len(blocks) == 4
        all_ms = sorted((z - x) / 1e6 for b in blocks for x, _, z in b)
        p50 = median(median((z - x) / 1e6 for x, _, z in b) for b in blocks)
        lookup = median(median((y - x) / 1e6 for x, y, _ in b) for b in blocks)
        rates = [
            len(b) * 1e9 / (max(z[2] for z in b) - min(z[0] for z in b)) for b in blocks
        ]
        return [
            p50,
            all_ms[ceil(0.95 * len(all_ms)) - 1],
            all_ms[ceil(0.99 * len(all_ms)) - 1],
            max(all_ms),
            lookup,
            median(rates),
        ]

    output = []
    for n in (4, 128, 512):
        old, new = (values(data[n, k]) for k in ("y8", "frames"))
        for field, a, b in zip(fields, new, old, strict=True):
            output.append(
                [str(n), field, f"{a:.4f}", f"{b:.4f}", compare(a, b, field[-1])]
            )
    result = table(
        [
            "Chunks",
            "Metric",
            "Batch export (line1)",
            "y-step8 (line1)",
            "Batch export (line1) vs y-step8 (line1)",
        ],
        output,
    )
    (p / "concurrent.md").write_text(
        "# Shared client with four callers\n\n[Protocol](README.md) · [Driver](concurrent_reads.py) · [Raw reads](concurrent/)\n\nFour trials per build. Each uses four threads, eight warmups per thread and a barrier before 40 reads per thread, with distinct session IDs. 640 samples per revision and size. Median of trial medians and trial rates, pooled nearest-rank p95/p99. The rate includes client construction of keys and correctness checks between requests. Individual latency excludes those checks. No adjustment for GC pauses.\n\n"
        + result
    )
    print(result)


if __name__ == "__main__":
    report(Path(sys.argv[1]) if len(sys.argv) > 1 else HERE)
