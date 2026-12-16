"""Report complete elapsed time, disjoint stage costs and diagnostic counterfactuals."""

import csv
import sys
import json
from statistics import mean, median
from collections import defaultdict
from math import ceil
from pathlib import Path
import spans
from spans import buckets, ops

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parent.parent.parent / "scripts"))
from report import table, compare

labels = {"python": "Python", "rust": "Rust L1 (line1)", "full": "Full (line1)"}
modes = {
    "stock": "Stock",
    "batch": "Batch decoder",
    "blocking": "Blocking unary",
    "both": "Both",
}


def code(x):
    return f"{x:.4f}"


def timing(path, runs, variants=False):
    groups = defaultdict(list)
    lines = list(map(json.loads, path.read_text().splitlines()))
    assert len(lines) == runs * 3
    for i, d in enumerate(lines):
        assert d["pool"] == ("python" if d["backend"] == "python" else "rust")
        assert not any(d[k] for k in ("read_locks", "write_locks", "jobs", "sessions"))
        assert d["trial"] == i // 3 and d["chunks"] == [4, 128, 512][i % 3]
        assert d["medians"] == list(map(median, zip(*d["samples"])))
        assert len(d["samples"]) == 55
        k = (d["chunks"], d["backend"])
        if variants:
            k = k + (d["variant"],)
        groups[k].append(d)
    for g in groups.values():
        assert len(g) == (4 if variants else 6)
        if variants:
            assert {r["block"] for r in g} == set(range(4))
    return groups


def value(group, col, stat):
    if stat == 50:
        return median(r["medians"][col] for r in group)
    data = sorted(x[col] for d in group for x in d["samples"])
    return data[ceil(len(data) * 0.99) - 1]


def official(groups):
    rows = []
    for size in (4, 128, 512):
        for i, op in enumerate(["Lookup", "Complete read"]):
            for stat in (50, 99):
                b, r, f = [value(groups[size, k], i, stat) for k in labels]
                rows.append(
                    [
                        str(size),
                        op + f" p{stat}",
                        code(b),
                        code(r),
                        compare(r, b, "↓"),
                        code(f),
                        compare(f, b, "↓"),
                        compare(f, r, "↓"),
                    ]
                )
    return table(
        [
            "Chunks",
            "Metric ↓ (ms)",
            "Python",
            labels["rust"],
            labels["rust"] + " vs Python",
            labels["full"],
            labels["full"] + " vs Python",
            labels["full"] + " vs " + labels["rust"],
        ],
        rows,
    )


def diagnostic(groups, results):
    blocks = []
    items = []
    for n in (4, 128, 512):

        def costs(lane, keys):
            data = groups[n, lane]
            assert len(data) == 330
            ms = mean(sum(x[k] for k in keys) for x in data)
            return ms, ms / mean(x["total"] for x in data) * 100

        sections = {
            "Outside Server dispatch": ["transport"],
            "Server dispatch outside handlers": ["dispatch"],
            "Hashing, sessions and keys": [
                "hash",
                "lookup_keys",
                "resolve_keys",
                "session_update",
            ],
            "Prefetch and storage outside L1": [
                "prefetch",
                "prefetch_result",
                "storage_read",
                "storage_finish",
            ],
            "L1 reserve, access and release": ["l1_reserve", "l1_read", "l1_finish"],
            "Views and Server encoding": ["views", "encode_envelope", "encode_frames"],
            "Client decode": ["decode_frames", "decode"],
            "Remaining handler work": ["server_other"],
            "GC overlap": ["gc_client", "gc_server"],
        }
        assert sorted(k for v in sections.values() for k in v) == sorted(buckets)

        def render(title, fields):
            rows = []
            for title2, keys in fields.items():
                values = [costs(key, keys) for key in labels]
                rows.append(
                    [
                        title2,
                        *[f"{v:.4f} ({p:.2f}%)" for v, p in values],
                        compare(values[2][0], values[0][0], "↓"),
                        compare(values[2][0], values[1][0], "↓"),
                    ]
                )
                items.extend(
                    [
                        dict(
                            chunks=n,
                            group=title,
                            phase=title2,
                            backend=key,
                            mean_ms=ms,
                            share_pct=p,
                        )
                        for key, (ms, p) in zip(labels, values)
                    ]
                )
            blocks.extend(
                [
                    f"### {n} chunks · {title}",
                    table(
                        [
                            "Mean ms ↓ (% of elapsed)",
                            *labels.values(),
                            labels["full"] + " vs Python",
                            labels["full"] + " vs " + labels["rust"],
                        ],
                        rows,
                    ),
                ]
            )

        render("By function", sections | {"Total": ["total"]})
        render("Client boundaries", {op: ["rpc_" + op] for op in ops})
        render("By exclusive span", {label: [k] for k, label in buckets.items()})
    with (results / "costs.csv").open("w") as f:
        w = csv.DictWriter(f, fieldnames=list(items[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(items)
    return blocks


def overhead(groups, official_rows):
    rows = []
    for (n, k), samples in sorted(groups.items()):
        actual = value(official_rows[n, k], 1, 50)
        med = median(
            median(x["total"] for x in samples if x["trial"] == i)
            for i in {x["trial"] for x in samples}
        )
        gen = [x for x in samples if x["gc_server"] + x["gc_client"] > 10]
        rows.append(
            [
                str(n),
                labels[k],
                code(actual),
                code(med),
                compare(med, actual, "↓"),
                code(mean(x["total"] for x in samples)),
                str(len(gen)),
                str(len(samples)),
            ]
        )
    return table(
        [
            "Chunks",
            "Configuration",
            "Uninstrumented p50 (ms) ↓",
            "Instrumented p50 (ms) ↓",
            "Instrumented vs uninstrumented",
            "Instrumented mean (ms)",
            "GC overlap >10 ms",
            "Samples",
        ],
        rows,
    )


def experiments(groups):
    blocks = []
    for lane in ("python", "full"):
        rows = []
        for n in (4, 128, 512):
            for i, label in enumerate(("Lookup", "Complete read")):
                for p in (50, 99):
                    values = [value(groups[n, lane, m], i, p) for m in modes]
                    rows.append(
                        [
                            str(n),
                            label + f" p{p}",
                            code(values[0]),
                            *[
                                s
                                for x in values[1:]
                                for s in [code(x), compare(x, values[0], "↓")]
                            ],
                        ]
                    )
        tag = " (line1)" if lane == "full" else ""
        blocks += [
            f"### {labels[lane]}",
            table(
                [
                    "Chunks",
                    "Latency (ms) ↓",
                    "Stock" + tag,
                    *[
                        s
                        for mode in list(modes.values())[1:]
                        for s in [mode + tag, mode + tag + " vs Stock" + tag]
                    ],
                ],
                rows,
            ),
        ]
    return blocks


def write(path, baseline=None):
    official_rows = timing(baseline or path / "balanced.jsonl", 18)
    groups = spans.load(path)
    assert set(groups) == set(official_rows)
    text = [
        "# Standard Server · CPU loopback",
        "[Protocol, limitations and replay](README.md) · [Machine-readable breakdown](costs.csv)",
        "## Uninstrumented reads",
        official(official_rows),
        "## Separate diagnostic run",
        "Every stage table uses total duration across all reads divided by sample count. Shares divide by the mean of the same configuration. The three views of each size describe the same requests. Never sum across views. Residual includes client work, request and response transfer, scheduling and instrumentation. GC denotes overlapping elapsed time and may coincide with unrelated work.",
        "### Cross-run sensitivity",
        overhead(groups, official_rows),
    ]
    spike_rows = []
    for (n, k), xs in sorted(groups.items()):
        stall = [x for x in xs if x["gc_client"] + x["gc_server"] > 10]
        rest = [x for x in xs if x["gc_client"] + x["gc_server"] <= 10]
        spike_rows.append(
            [
                str(n),
                labels[k],
                str(len(stall)),
                str(sum(x["gc_server"] > 10 for x in xs)),
                code(median(x["gc_client"] + x["gc_server"] for x in stall))
                if stall
                else "—",
                code(median(x["total"] for x in stall)) if stall else "—",
                code(median(x["total"] for x in rest)),
            ]
        )
    text += [
        "### Reads overlapping long collections",
        table(
            [
                "Chunks",
                "Configuration",
                "GC >10 ms",
                "Server GC >10 ms",
                "Median overlap within long group (ms)",
                "Median read with >10 ms overlap (ms)",
                "Median read with ≤10 ms overlap (ms)",
            ],
            spike_rows,
        ),
    ]
    text.extend(diagnostic(groups, path))
    if (path / "trials.jsonl").exists():
        text += [
            "## Client experiments · separate controls",
            "Stock is the original client within this experiment. These probes do not change the Server or the gate. The serial blocking variant cannot replace an asynchronous client that needs overlap.",
        ]
        text += experiments(timing(path / "trials.jsonl", 32, True))
    if (path / "gc.jsonl").exists():
        import gc_report

        text.extend(
            [
                "## Server GC probes · separate controls",
                "Each process starts a new Server. These diagnostic modes change only the Server before registration. The original gate and full Server run use ordinary GC.",
                gc_report.result(path / "gc.jsonl", table, compare),
            ]
        )
    (path / "tables.md").write_text("\n\n".join(s.strip() for s in text) + "\n")


if __name__ == "__main__":
    write(*([Path(arg) for arg in sys.argv[1:]] or [here]))
