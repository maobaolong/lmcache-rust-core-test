"""CPU RPC at each commit, plus a separate paged-GPU inline comparison."""

from score import *


def cpu():
    groups = defaultdict(list)
    for f in sorted((raw / "server").glob("*/rows.jsonl")):
        _, v = f.parent.name.split("-")
        for row in map(json.loads, f.read_text().splitlines()):
            assert row["backend"] == ("python" if v == "python" else "full")
            assert not any(
                row[k] for k in ("read_locks", "write_locks", "jobs", "sessions")
            )
            assert len(row["samples"]) == 55
            groups[row["chunks"], v].append(row["samples"])
    result = defaultdict(dict)
    for (n, v), runs in groups.items():
        assert len(runs) == 3
        for index, label in [(0, "Lookup"), (1, "Complete")]:
            samples = [[t[index] for t in b] for b in runs]
            flat = sorted(sum(samples, []))
            for name, value in [
                ("p50", median(map(median, samples))),
                ("p95", flat[math.ceil(0.95 * len(flat)) - 1]),
                ("p99", flat[math.ceil(0.99 * len(flat)) - 1]),
                ("max", flat[-1]),
            ]:
                result[n, label, name][v] = value
    assert len(result) == 24
    save(
        "rpc.md",
        [
            "# Engine-driven CPU RPC · inline read",
            "[Method](METHOD.md) · [Overview](README.md). Single caller, synthetic 2 KiB chunks, 55 timed full hits after eight warmups per fresh process. Statistics cover three independent processes per version. Complete includes lookup, retrieval, decoding, commit and END_SESSION.",
            grid(
                ["Chunks", "Interval", "Latency [ms ↓]"],
                [
                    ([str(n), label, name], d, "↓")
                    for (n, label, name), d in sorted(result.items())
                ],
                True,
            ),
        ],
    )
    for (n, label, name), d in sorted(result.items()):
        if name == "p50":
            print(n, label, [(v, round(d[v], 4)) for v in ["base", "tuned", "python"]])


def gpu():
    docs = [
        "# Engine-driven GPU transfer · token IDs",
        "[Method](METHOD.md) · [Overview](README.md). Supplementary single pass per endpoint with real paged buffers. Interpret tails cautiously. This includes inline serialization, temporary host pinning and synchronized GPU scatter. The separate CPU RPC table measures every stage with small payloads.",
    ]
    for op in ["read", "write"]:
        groups = defaultdict(dict)
        for v in ["base", "tuned", "python"]:
            f = (
                raw
                / ("engine" if v == "base" else "reference")
                / f"1-{v}-token-E"
                / "rows.jsonl"
            )
            for d in map(json.loads, f.read_text().splitlines()):
                assert (
                    d["verified"]
                    and d["phase"] == "token"
                    and d["protocol"] == "engine_driven"
                )
                if d.get("op", "read") != op:
                    continue
                for metric, x in stats([d["samples"]], d["bytes"] / 2**20, op).items():
                    groups[d["chunks"] * 256, d["workers"], metric][v] = x
        assert len(groups) == 108
        rows = []
        for (n, w, m), d in groups.items():
            unit = {"Throughput": "requests/s ↑", "Payload rate": "GiB/s ↑"}.get(
                m, "ms ↓"
            )
            rows.append(
                [
                    str(n),
                    str(w),
                    m + " [" + unit + "]",
                    val(d["python"]),
                    val(d["base"]),
                    val(d["tuned"]),
                    compare(d["tuned"], d["base"], unit[-1]),
                    compare(d["tuned"], d["python"], unit[-1]),
                ]
            )
        header = [
            "Tokens",
            "Callers",
            "Metric",
            "Python",
            "#78",
            "#80",
            "#80 vs #78",
            "#80 vs Python",
        ]
        highlights = [row for row in rows if row[2].startswith("GPU ready p50")]
        print(op, *highlights, sep="\n")
        docs += [
            "## " + op,
            table(header, highlights),
            "<details>\n<summary>All 108 metrics</summary>\n\n"
            + table(header, rows)
            + "\n</details>",
        ]
    save("engine.md", docs)


if __name__ == "__main__":
    cpu()
    gpu()
