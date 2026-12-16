"""Report GC timing sensitivity, keeping every request including rare tails."""

import json
from math import ceil
from statistics import median, mean


def overlap(a, b, events):
    return (
        sum(
            max(0, min(b, e["end"]) - max(a, e["start"]))
            for e in events
            if e.get("event", "collection") == "collection"
        )
        / 1e6
    )


def percentile(v, p):
    return sorted(v)[ceil(len(v) * p / 100) - 1]


def result(path, table, compare):
    modes = ["stock", "collect", "threshold", "freeze"]
    data = list(map(json.loads, path.read_text().splitlines()))
    assert len(data) == 16
    values = {}
    for mode in modes:
        runs = [r for r in data if r["mode"] == mode]
        assert len(runs) == 4 and {r["block"] for r in runs} == set(range(4))
        rows = []
        p50 = []
        peaks = []
        for r in runs:
            assert (
                len(r["samples"]) == 300
                and r["backend"] == "full"
                and r["chunks"] == 512
            )
            assert r["pool"] == "rust" and not any(
                r[k] for k in ("sessions", "read_locks", "write_locks", "jobs")
            )
            before, active, shutdown = [
                x for x in r["server"] if x["event"] != "collection"
            ]
            assert bool(active["frozen"] > before["frozen"] + 1000) == (
                mode == "freeze"
            )
            assert active["threshold"][0] == before["threshold"][0] * (
                10 if mode == "threshold" else 1
            )
            peaks.append(shutdown["peak_kib"] / 1024)
            for a, b, c in r["samples"]:
                assert a < b < c
                rows.append(
                    (
                        (c - a) / 1e6,
                        overlap(a, c, r["server"]),
                        overlap(a, c, r["client"]),
                    )
                )
            p50.append(median(x[0] for x in rows[-300:]))
        elapsed, server, client = zip(*rows)
        values[mode] = [
            median(p50),
            mean(elapsed),
            percentile(elapsed, 95),
            percentile(elapsed, 99),
            max(elapsed),
            sum(x > 10 for x in server),
            sum(x > 10 for x in client),
            mean(server),
            mean(client),
            median(peaks),
        ]
    lines = []
    for i, name in enumerate(
        [
            "p50 ms",
            "Mean ms",
            "p95 ms",
            "p99 ms",
            "Max ms",
            "Reads overlapping >10 ms Server GC",
            "Reads overlapping >10 ms client GC",
            "Server GC overlap per read (ms)",
            "Client GC overlap per read (ms)",
            "Median peak Server RSS (MiB)",
        ]
    ):
        a = values["stock"][i]
        row = [name, f"{a:.4f}" if i not in (5, 6) else str(a)]
        for mode in modes[1:]:
            v = values[mode][i]
            row.extend([f"{v:.4f}" if i not in (5, 6) else str(v), compare(v, a, "↓")])
        lines.append(row)
    return table(
        [
            "512 chunks ↓",
            "Stock (line1)",
            *[
                k
                for m in ["Collect", "Threshold", "Freeze"]
                for k in (m + " (line1)", m + " (line1) vs Stock (line1)")
            ],
        ],
        lines,
    )
