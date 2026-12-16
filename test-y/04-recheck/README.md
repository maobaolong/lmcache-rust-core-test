# y-step8 · Server refactor and L1 performance

[First pass and all losses](tables.md) · [Handoff candidate](tuned/) · [Order and CPU checks](sensitivity/) · [Server cost breakdown](profile/) · [Issue #54](https://github.com/maobaolong/LMCache/issues/54)

## Decision

**PASS in the [extended confirmation](tuned/confirmation/tables.md).** Of the 162 metrics, 74 improved and 88 regressed vs the paired pre-refactor build. The worst loss was 8.93%. The [first integrated run](tables.md) and the [first tuned run](tuned/tables.md) both failed. No samples were dropped. [Server times](tuned/server.md) and the [breakdown](tuned/profile/tables.md) use separate CPU gRPC workloads.

## First pass

**FAIL.** The first integrated revision kept the large gains over Python. Of 162 gates, 154 have a Python equivalent. All 154 improved. It won 160 of 162 against #59 (line2). Relative to the pre-refactor head, read and write throughput improved 2.61% and 1.48%. Four medians in the overlapping StorageManager case exceeded the 10% limit.

|Latency (ms) ↓|After (line1)|Before (line1)|After (line1) vs before (line1)|
|---|---|---|---|
|overlapping storage median_ms [ms] ↓|0.115277|0.100888|🔴 −1.14× (-14.26%)|
|overlapping finish median_ms [ms] ↓|0.204484|0.175051|🔴 −1.17× (-16.81%)|
|overlapping cycle median_ms [ms] ↓|0.410056|0.364452|🔴 −1.13× (-12.51%)|
|overlapping ordered median_ms [ms] ↓|0.077721|0.0667581|🔴 −1.16× (-16.42%)|

The same builds also showed two latency clusters within each revision. Trial 303 reversed the ordering of the first pair. Reversing the starting order on the other NUMA node produced a worst loss of 2.94% across all 40 StorageManager metrics. No sample was removed. The observed losses cannot all be attributed to the queue change, which is inactive in single-threaded reads. See [the independent control](sensitivity/).

## Revisions and workloads

|Configuration|Pinned source|Role|
|---|---|---|
|Before (line1)|[25548267a](https://github.com/maobaolong/LMCache/commit/25548267a2c52e5828bab4959573d955290e0405)|y-step8 before standard Server integration|
|After (line1)|[658793669](https://github.com/maobaolong/LMCache/commit/658793669bec79bdb8a142e3ef2c0c4a74f5f48c)|First integrated version of #75|
|Python|[d47b2954a](https://github.com/maobaolong/LMCache/commit/d47b2954a48bd2110cf5c33a2cdd12fd6494f3c8)|Original Python DRAM implementation, same pinned control as the prior round|
|#59 (line2)|[c517413cb](https://github.com/maobaolong/LMCache/commit/c517413cbec5e15ca7521ecb9dab6683748ec800)|Manager control from the original test-y protocol|
|Driver workload|[e730c6242](https://github.com/maobaolong/LMCache/commit/e730c62423826aeb8bca8965af242e8ce2bb475a)|Original key generator and benchmark primitives|

- Same [test-y workload and thresholds](../METHOD.md), replacing x-step8 with freshly measured pre-refactor y-step8 as the reference. No GPU. yotta-26, Linux x86_64, dual Xeon Platinum 8460Y+, Python 3.12.16 with the GIL and GC enabled, Rust 1.100.0 release and Torch 2.11.0+cpu. [Machine](machine.txt), [base packages](installed.txt), [run order](plan.tsv) and [UTC timeline](timeline.csv). The host had other activity. CPU placement does not isolate frequency, memory bandwidth or cache. Some builds, Server probes and NUMA lanes overlapped.
- Public L1, StorageManager and inline CPU copy use NUMA node 0, CPUs 8–39. One million resident 64-byte objects, batch 1,000, 32-byte hashes, 300 batches per measurement, seed 0. Preconstruct ObjectKeys before timing. Public L1 includes actual eviction, read, write, touch and release. Each throughput point runs two seconds on 1/2/4/8/16 threads for both key patterns. StorageManager times reserve, read, finish, cycle and ordered views. Python lacks the eight ordered-view statistics. Inline copy checks tensor equality and lock release using the same CPU clone operation as before. It is separate from real Server wire encoding.
- Packed key cycle and worker fairness use NUMA node 1, CPUs 56–71. Packed covers decode, reserve, read, views, finish and the complete cycle. Worker progress uses 64,000 objects, sixteen shared batches, five warmup passes and a two-second sample per thread count. Switches count voluntary context switches across the worker threads.
- Controls use three trials per suite and seven for worker diagnostics. Each new and old pair alternates the order, beginning with the new head. Seven pairs for public, storage and packed, three for inline and fourteen for workers. Each job is a new process. Use medians of per-run statistics, including p99, and compute the geometric means from the resulting medians. Server p99 uses a different pooled method documented in its report.
- All 58 core ObjectKey results must beat Python. The geometric means for read throughput, write throughput, committed writes and batch latency may regress by at most 3% against the paired before build. Every one of 58 ObjectKey, 40 StorageManager, 16 inline and 48 packed metrics may regress by at most 10%. Worker diagnostics, RSS, fill, GC and descriptive fields are reported separately. Every loss is shown.
- For A vs B, positive favors A. Throughput uses +A/B× or −B/A× and 100 × (A − B) / B. Latency and resource usage use +B/A× or −A/B× and 100 × (B − A) / B. Values are calculated before rounding.

## Reproduce

On a Linux x86_64 machine with two NUMA nodes and the specified CPUs, allow memory binding and provide Git, curl, tar, Bash, Python 3.12, a C/C++ build toolchain, pkg-config, numactl, taskset and access to GitHub, PyPI, the PyTorch CPU index, uv and Rust. Keep assertions enabled. Run from this directory in the test-y branch of maobaolong/lmcache-rust-core-test. The first command re-scores the checked-in data. The second builds from the immutable revisions and writes fresh evidence to a new directory. The score command returns 1 when any threshold fails and still writes all tables.

```bash
python3 check.py
bash replay.sh "$HOME/lmcache-y-recheck"
```

The run used the equivalent pinned CPU toolchain and local Git archives. The replay uses [prepare.sh](../../scripts/prepare.sh) to fetch these revisions. [main.sh](main.sh) selects the original backend imports for the old build and changes only the packed converter import for the new build. The [validator](../../scripts/metrics.py) checks the raw SHA-256 hashes and schema. [check.py](check.py) uses the previous report functions. See [Server replay](profile/README.md) for the separate client and Server probes.
