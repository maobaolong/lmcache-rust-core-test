from score import *


def sample(folder, lane, reps):
    series = []
    for n in (1, 2):
        path = raw / folder / f"{n}-{lane}-token-L" / "rows.jsonl"
        row = next(
            d
            for d in map(json.loads, path.read_text().splitlines())
            if d.get("op") == "write" and d["workers"] == d["chunks"] == 1
        )
        assert row["verified"] and len(row["samples"][0]) == reps
        series.append(row["samples"])
    return stats(series, 36, "write")


results = []
for name, base, head, n in [
    ("Original", "main", "extra", 10),
    ("Repeat", "tail", "tail", 128),
]:
    a1 = sample(base, "base", n)
    a2 = sample(head, "tuned", n)
    for key, v in a1.items():
        d = "↑" if key in ("Throughput", "Payload rate") else "↓"
        unit = {"Throughput": "requests/s", "Payload rate": "GiB/s"}.get(key, "ms")
        results.append(
            [
                name,
                str(n * 2),
                f"{key} [{unit}] {d}",
                val(v),
                val(a2[key]),
                compare(a2[key], v, d),
            ]
        )
save(
    "tail.md",
    [
        "# One-caller token STORE · 256 tokens",
        "The first comparison contained one 1.434 ms submission among 20 final samples. Its nearest-rank p99 equals the maximum. This client interval includes event export, RPC submission and future bookkeeping. It does not measure the time in select. The follow-up repeats this case in ABBA order with 128 writes per process. The two populations stay separate.",
        table(
            ["Run", "Samples per variant", "Metric", "#78", "#80", "#80 vs #78"],
            results,
        ),
    ],
)
