"""Exclusive wall time on both sides of a sequence of blocking RPCs."""

import bisect
from collections import Counter, defaultdict
from pathlib import Path
import json
from statistics import median, mean
import gzip
import sys

ops = [
    "lookup",
    "wait_prefetch_status",
    "prepare_retrieve",
    "decode",
    "commit_retrieve",
    "end_session",
]
buckets = {
    "transport": "Client, RPC and scheduling outside dispatch",
    "dispatch": "Server dispatch and protobuf outside handlers",
    "hash": "Lookup hashing",
    "session_update": "Session token updates",
    "lookup_keys": "Lookup ObjectKey construction",
    "resolve_keys": "Retrieve key resolution",
    "prefetch": "Submit prefetch outside L1",
    "prefetch_result": "Consume prefetch result",
    "l1_reserve": "L1 reservation",
    "l1_read": "L1 result access",
    "l1_finish": "L1 read release",
    "storage_read": "Storage read orchestration",
    "storage_finish": "Storage finish orchestration",
    "views": "Collect inline views",
    "encode_frames": "Build response frames",
    "encode_envelope": "Encode response envelope",
    "decode_frames": "Client tensor validation and reconstruction",
    "decode": "Client envelope decode and residual",
    "server_other": "Remaining server handlers",
    "gc_server": "Server GC overlap",
    "gc_client": "Client GC overlap",
}


def intervals(path):
    records = []
    with gzip.open(path, "rt") if path.suffix == ".gz" else path.open() as f:
        for line in f:
            a, b, key = line.split()
            records.append((int(a), int(b), key))
    records.sort()
    return records, [r[0] for r in records]


def visible(source, a, b, side):
    span, starts = source
    # Include GC that may already be running when an RPC begins.
    i = bisect.bisect_left(starts, a - 1_000_000_000)
    for x, y, key in span[i : bisect.bisect_left(starts, b)]:
        if y <= a:
            continue
        if key.startswith("gc"):
            key = "gc_" + side
        yield max(x, a), min(b, y), key


def apportion(sample, client, server):
    start, end = sample[0], sample[-1]
    assert len(sample) == 7 and sorted(sample) == sample
    raw = list(visible(client, start, end, "client")) + list(
        visible(server, start, end, "server")
    )
    details = Counter()
    row = Counter()
    for a, b, op in zip(sample[:-1], sample[1:], ops, strict=True):
        subset = [(max(a, x), min(b, y), k) for x, y, k in raw if x < b and y > a]
        handler = "handler." + op
        assert sum(k == handler for x, y, k in subset) == (op != "decode"), (op, subset)
        assert sum(k == "dispatch" for x, y, k in subset) == (op != "decode"), (
            op,
            subset,
        )
        cuts = sorted({a, b, *[x for x, y, k in subset], *[y for x, y, k in subset]})
        for l, r in zip(cuts, cuts[1:]):
            active = [
                (0 if k.startswith("gc_") else 1, y - x, k)
                for x, y, k in subset
                if x <= l and y >= r
            ]
            name = (
                min(active)[2]
                if active
                else ("decode" if op == "decode" else "transport")
            )
            if name.startswith("handler."):
                name = "server_other"
            assert name in buckets, name
            row[name] += r - l
        details[op] = b - a
    assert sum(row.values()) == sum(details.values()) == end - start
    return (
        {k: round(row[k] / 1e6, 6) for k in buckets}
        | {("rpc_" + k): round(v / 1e6, 6) for k, v in details.items()}
        | {"total": (end - start) / 1e6}
    )


def load(path):
    def name(file):
        return (
            path / (file + ".gz") if (path / (file + ".gz")).exists() else path / file
        )

    client = intervals(name("timeline.client"))
    servers = {}
    groups = defaultdict(list)
    for line in (path / "trace.jsonl").read_text().splitlines():
        d = json.loads(line)
        lane = d["backend"]
        assert d["pool"] == ("python" if lane == "python" else "rust")
        assert not any(d[k] for k in ("read_locks", "write_locks", "jobs", "sessions"))
        tag = f"{lane}-{d['trial']}"
        if tag not in servers:
            servers[tag] = intervals(name(tag + ".server"))
        for i, sample in enumerate(d["samples"]):
            groups[d["chunks"], lane].append(
                dict(
                    trial=d["trial"], index=i, **apportion(sample, client, servers[tag])
                )
            )
    return groups


def render(groups, path):
    for (size, lane), samples in sorted(groups.items()):
        top = sorted(
            [(round(mean(x[k] for x in samples), 3), k) for k in buckets], reverse=True
        )
        print(
            size,
            lane,
            len(samples),
            round(median(x["total"] for x in samples), 3),
            round(mean(x["total"] for x in samples), 3),
            top[:6],
        )


if __name__ == "__main__":
    root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent
    render(load(root), root)
