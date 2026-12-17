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
    assert len(servers) == 16 and len(rows) == len(servers) * 6
    orders = ["P0 R0 R1 P1", "R0 P1 P0 R1", "P1 R1 R0 P0", "R1 P0 P1 R0"]
    if group == "confirm":
        orders.reverse()
    for trial, order in enumerate(orders):
        assert [
            s["variant"] for s in servers if int(s["round"]) == trial
        ] == order.split()
    groups = defaultdict(dict)
    last = prev = 0
    for i, s in enumerate(servers):
        v = s["variant"]
        trial = int(s["round"])
        assert s["input"] == "token" and s["protocol"] == L
        assert last < int(s["start_ns"]) < int(s["end_ns"])
        last = int(s["end_ns"])
        assert s["grpc"] == "aio" and s["policies"] == s["l1"] == (
            "python" if v.startswith("P") else "rust"
        )
        for j, r in enumerate(rows[i * 6 : i * 6 + 6]):
            assert r["backend"] == ("python" if v.startswith("P") else "full")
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
