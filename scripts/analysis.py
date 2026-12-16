"""Link outliers to individual trials, retaining all slow windows."""

import sys
from pathlib import Path

from report import collect, names, summarize, table, compare, display, val
from metrics import schema, pct


def main(src, out):
    data = collect(
        src.glob("0*-x-step*/raw/*/*/*.json")
        if (src / "01-x-step8").is_dir()
        else src.glob("*/*/*.json")
    )
    archive = out / "01-x-step8" / "archive"
    if not archive.is_dir():
        archive = Path(__file__).resolve().parents[1] / "01-x-step8" / "archive"
    data.update(collect(archive.glob("*/*/*.json")))
    data["matched"] = {
        g: {r: data["step7"][g][r] for r in runs} for g, runs in data["x8"].items()
    }
    bb = ["history", "step7", "matched"]
    summary = {k: summarize(data[k]) for k in ["x8", *bb]}
    rows = []
    for g, measures in summary["x8"].items():
        if g == "summary":
            continue
        for k, a in measures.items():
            direction = schema[g][k][1]
            if direction == "·":
                continue
            bs = [summary[b][g][k] for b in bb]
            if any(
                change is not None and change < -10
                for change in (pct(a, b, direction) for b in bs)
            ):
                rows.append(
                    [
                        g,
                        display(g, k),
                        val(a),
                        *map(val, bs),
                        *[compare(a, b, direction) for b in bs],
                    ]
                )
    tails = table(
        [
            "Suite",
            "Metric",
            names["x8"] + " A",
            *[names[b] for b in bb],
            *[names["x8"] + " vs " + names[b] for b in bb],
        ],
        rows,
    )
    stages = ["initial", "intermediate", "dense", "x8", "step7"]
    values = {k: summarize(data[k]) for k in stages}

    def show(title, key):
        g, k = key
        return [title, *[f"{values[s][g][k]:.5g}" for s in stages]]

    perf = table(
        ["Metric", *[names[k] for k in stages]],
        [
            show("Read (M key-ops/s) ↑", ("summary", "Read")),
            show("Write (M key-ops/s) ↑", ("summary", "Write")),
            show("Successful writes (M commits/s) ↑", ("summary", "Successful writes")),
            show("Batch latency (ms) ↓", ("summary", "Batch latency")),
            show("unsafe_read mean (ms) ↓", ("public", "unsafe_read mean_ms")),
            show("unsafe_read p99 (ms) ↓", ("public", "unsafe_read p99_ms")),
            show("Packed random view mean (ms) ↓", ("packed", "random views mean_ms")),
            show(
                "Packed overlapping view mean (ms) ↓",
                ("packed", "overlapping views mean_ms"),
            ),
            show(
                "Peak RSS after fill (MiB) ↓", ("public", "peak RSS after fill (MiB)")
            ),
            show("Full collections during scaling (s) ↓", ("public", "GC total (s)")),
        ],
    )
    rows = []
    for s in stages:
        for r, m in sorted(data[s]["public"].items()):
            prefix = "read overlapping 16T "
            duration = m[prefix + "seconds"]
            pause = m[prefix + "gc_seconds"]
            rows.append(
                [
                    names[s],
                    str(r),
                    f"{m[prefix + 'keys_per_s'] / 1e6:.4f}",
                    f"{duration:.4f}",
                    f"{pause:.4f}",
                    f"{100 * pause / duration:.2f}%",
                ]
            )
    intervals = table(
        [
            "Implementation",
            "Round",
            "M key-ops/s ↑",
            "Elapsed (s)",
            "Generation 2 GC (s) ↓",
            "Fraction of elapsed time ↓",
        ],
        rows,
    )
    (
        out / "01-x-step8" / "ANALYSIS.md"
    ).write_text(f"""# What changed during x-step8 (line1)

[Complete comparison](README.md) · [Interleaved trials of the intermediate build](PAIRED-intermediate.md) · [Dense layout trials](PAIRED-dense.md) · [Interleaved trials of the final build](PAIRED.md)

{perf}
## Where performance fell short

Every directional metric with a loss over 10% against at least one Step 7 control is shown below. The archive is a different measurement window on the same host. The paired column restricts the control to rounds that measured both builds on the same CPU set. Comparing those columns shows how much the control itself varied. No time correction has been applied. The measurements cannot distinguish CPU frequency changes from other host effects. A generation-2 collection in a different two-second window can create a large percentage change against a near-zero baseline. Check the seconds as well as the percentage.

{tails}
## Python result construction

The previous Step 7 #42 (line1) included Python key optimizations outside the new implementation boundary. The initial x-step8 (line1) kept the stock ObjectKey. Its hash method accesses the instance dictionary. A batch can therefore materialize many dictionaries before the caller consumes a single result. The [allocation diagnostic](../scripts/lifetime.py) isolates this effect on 1,000 cold keys following a 64,000-key fill. It records the generation-zero allocation counter and direct referents of the first key at each operation. The [outputs](allocations/) contain interpreter counters, not exact object sizes. Automatic GC is paused only in this separate allocation probe.

The intermediate version caches the exact identity hash without forcing a dictionary on every key. It preserves duplicates and independent leases. On CPython 3.12 with the required interpreter symbols, native dictionary operations reuse known hashes. Other builds take the portable path. The manager also checks slot generations before reusing an ordered plan, checks every owner before taking the single-pool path and avoids victim conversion when no observer or revoked writer needs it.

The next revision consults the existing cached hash at result group boundaries. It also keeps one immutable dense layout description per pool. It checks shape and dtype identity, valid size and allocation extent on every use. Each buffer retains its own block and pool. These changes landed together, so the table cannot attribute their separate effects from timing alone.

The final version records prefetched positions within each shard instead of copying the key into a second hash table. On swap removal it updates the position of the moved entry. A reentrant listener can change the index, so the reservation still has to match the original serial and lock epoch. Final release clears the mark. This change targets prefetch and does not change the public method signatures.

## Overlapping reads at 16 threads

The intermediate build incurred full collections inside several two-second measurement windows. The GC time comes from the generation-2 callback. It is part of elapsed time and has **not** been subtracted from the reported throughput. The breakdown shows when a loss coincides with a collection. It does not establish the cause of every slow trial.

{intervals}""")


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
