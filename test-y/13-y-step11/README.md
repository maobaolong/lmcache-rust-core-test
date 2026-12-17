# y-step11 · Rust Core GIL audit and Server reads and writes

[Draft #80](https://github.com/maobaolong/LMCache/pull/80) on [#78](https://github.com/maobaolong/LMCache/pull/78) · [Method and replay](METHOD.md) · [Revisions](versions.txt) · [Raw results](raw/) · [Checksums](SHA256SUMS)

**The 512-position select call was 20.99× faster. The Server showed no consistent speedup and the combined L1 gate failed.** All five changes were measured on the same Ali H200 host. The production changes are confined to Rust. The L1 API and Python routing stayed unchanged. This is a KV transfer study using an actual LMCache Server and synthetic tensors.

## What changed

The [audit](AUDIT.md) covers all 13 Rust Core modules. [Timings](timing.md) include 11 operations at four sizes plus independent worker tests. Exact Python integers now use a machine word with a compatibility fallback. That cut the estimated time attached to the interpreter from 115.86 to 5.52 µs at 512 positions. The function still holds the GIL during argument conversion and gathering.

At 512 keys, four independent workers achieved 21.20× the select throughput, 3.44× for matches, 3.25× for duplicate checks, 3.76× for eviction probes and 1.36× for cached touches. Releasing the GIL for short scans hurt throughput. The last change raised the cutoff from 128 to 512 and retained an uncontended short eviction path. Lock waits can still detach below that size.

## L1 and StorageManager

[Each step and all 162 checks](gates.md) · [Final tables](combined-tuned.md) · [Failures](losses.md) · [Matched reruns](matched.md)

The first sweep had 15 losses over 10%. Combining all runs yielded 64 wins and 98 losses vs #78. Geometric means changed by −0.19% for reads, +2.48% for writes, +2.46% for successful writes and −0.13% for batch latency. Two metrics missed the limit.

|Lower is better|Combined #78|Combined #80|#80 vs #78|Extra alternating blocks only|
|---|---|---|---|---|
|Inline random clone and finish p99|5.903 ms|6.702 ms|🔴 −1.14× (-13.54%)|🟢 +1.03× (+2.95%)|
|Packed overlapping finish median|174.47 µs|195.97 µs|🔴 −1.12× (-12.32%)|🔴 −1.08× (-8.00%)|

The matched blocks covered 104 metrics, with 39 wins and zero losses over 10%. They do not supersede the full gate. Packed finish remained slower in six of eight pairs. Its timed interval calls finish_native_read and finish_read_arrays, separate from select and the cached read-index work. These data do not identify a single cause.

## LMCache-driven GPU transfer

[Main results](main.md) · [Wide batches](wide.md) · [Main CSV](main.csv) · [Wide CSV](wide.csv) · [Write tail repeat](tail.md)

Ranges cover changes in GPU-ready p50 across one and four callers and all sizes in each group. Positive means lower latency. Follow the workload links for the values, signed ratios, percentages, throughput, tails and previous-stage comparisons.

|Input and operation|#80 vs #78|#80 vs Python|Metrics worse by over 10% vs #78|
|---|---|---|---|
|[Token read](main-token-read.md)|−0.89% to +0.93%|−8.07% to −0.80%|6/108|
|[Token write](main-token-write.md)|−4.40% to +1.54%|−7.49% to −2.88%|13/108|
|[Hash read](main-hash-read.md)|−2.60% to +3.01%|+0.99% to +23.35%|0/108|
|[Hash write](main-hash-write.md)|−2.62% to +0.87%|−1.70% to +3.07%|9/108|
|[Wide hash read](wide-hash-read.md)|−1.96% to +0.54%|+18.66% to +29.70%|16/72|
|[Wide hash write](wide-hash-write.md)|+0.46% to +1.90%|+23.49% to +28.63%|3/72|

The [hash probe](raw/route/0-tuned-hash-L/counts.json) counted 33 selects, 33 native write reservations and 33 completions. The [token probe](raw/route/0-tuned-token-L/counts.json) saw none of the traced native calls. The main sizes use only 1–16 keys. Default token p50 lost all 12 comparisons against Python. Most of the wide hash advantage over Python was already present in #78.

One 1.434 ms submission drove the 20-sample token STORE p99 regression of 331.71%. In a separate ABBA repeat with 256 writes per version, submission p99 was 0.381 ms on #78 and 0.363 ms on #80. Retain both results. The small samples make tail rankings sensitive to individual requests.

## Engine-driven transfer

[CPU RPC](rpc.md) ran at every step. At 4, 128 and 512 chunks, complete median read latency was 1.853, 2.943 and 7.427 ms on #80 vs 1.875, 3.031 and 7.388 ms on #78. The separate [GPU inline read and write study](engine.md) used one pass each for Python, #78 and #80. Each write had to pass a fresh readback and full payload check outside the timer.

Against #78, GPU inline read p50 ranged from −23.22% to +1.96% and write p50 from −2.20% to +2.02%. The largest read regression was 256 tokens and four callers, from 214.59 to 264.42 ms. Retrieve plus synchronization p50 rose from 163.45 to 197.86 ms while lookup p50 fell. Interval medians do not add up to the request median. There is only one run per implementation on this path, so the data cannot isolate the cause.
