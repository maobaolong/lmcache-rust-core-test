"""Rebuild the tables, checking every trial and recorded status counter."""

import json
from collections import defaultdict
from math import ceil
from pathlib import Path
from statistics import median


def change(a, b):
    pct = 100 * (b - a) / b
    if a == b:
        return "1.00× (0.00%)"
    ratio = f"🟢 +{b / a:.2f}" if a < b else f"🔴 −{a / b:.2f}"
    return f"{ratio}× ({pct:+.2f}%)"


def report(name, title):
    rows = [json.loads(s) for s in Path(name + ".jsonl").read_text().splitlines()]
    count, trials = (55, 6) if name == "formal" else (45, 3)
    if name == "small":
        count, trials = 500, 6
    lanes = ["python", "rust"] if name == "s3" else ["python", "rust", "full"]
    sizes = [4] if name == "small" else [4, 128, 512]
    groups = defaultdict(list)
    assert len(rows) == len(sizes) * len(lanes) * trials
    for i, r in enumerate(rows):
        assert r["trial"] == i // len(sizes) and r["chunks"] == sizes[i % len(sizes)]
        assert r["backend"] == rows[i - i % len(sizes)]["backend"]
        assert len(r["samples"]) == count
        assert r["medians"] == list(map(median, zip(*r["samples"])))
        assert all(0 < lookup < total for lookup, total in r["samples"])
        if name in ("formal", "small"):
            assert r["pool"] == ("python" if r["backend"] == "python" else "rust")
            assert all(
                r[k] == 0 for k in ("sessions", "jobs", "read_locks", "write_locks")
            )
        groups[r["backend"], r["chunks"]].append(r)
    print(f"## {title} (line1)\n")
    columns = [
        "Chunks",
        "Metric ↓ (ms)",
        "Python",
        "Rust L1 (line1)",
        "Rust L1 (line1) vs Python",
    ]
    if "full" in lanes:
        columns += [
            "Full (line1)",
            "Full (line1) vs Python",
            "Full (line1) vs Rust L1 (line1)",
        ]
    print("|" + "|".join(columns) + "|")
    print("|" + "---|" * len(columns))
    for size in sizes:
        for i, metric in enumerate(["Lookup", "Complete read"]):
            for stat in ["p50", "p99"]:
                values = []
                for lane in lanes:
                    block = groups[lane, size]
                    assert len(block) == trials
                    if stat == "p50":
                        v = median(r["medians"][i] for r in block)
                    else:
                        samples = sorted(x[i] for r in block for x in r["samples"])
                        v = samples[ceil(len(samples) * 0.99) - 1]
                    values.append(v)
                b, a = values[:2]
                cells = [
                    str(size),
                    metric + " " + stat,
                    f"{b:.4f}",
                    f"{a:.4f}",
                    change(a, b),
                ]
                if "full" in lanes:
                    c = values[2]
                    cells += [f"{c:.4f}", change(c, b), change(c, a)]
                print("|" + "|".join(cells) + "|")
    if name != "s8":
        print()


report("formal", "y-step8 · balanced run")
report("small", "y-step8 · four-chunk repeat")
for n in (3, 7, 8):
    report(f"s{n}", f"y-step{n} · pilot")
