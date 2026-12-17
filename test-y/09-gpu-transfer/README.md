# GPU transfer comparison · #75 (line1) on Ali H200

[Parent issue](https://github.com/maobaolong/LMCache/issues/77) · [All metrics](tables.md) · [Reproduce](METHOD.md) · [Round ranges](stability.md) · [Trial pairs](pairs.csv) · [Environment](raw/environment.txt) · [GPU isolation](raw/isolation.json)

**On #75 Full (line1), `lmcache_driven` (L) beat `engine_driven` inline (E) on GPU-ready p50 in 48/48 matched pairs.** E took 27.32–116.31× as long as L across 12 configurations. Python showed the same direction (28.50–107.74×). This is a transfer-mode gain. The backend comparison holds the mode fixed.

L uses CUDA IPC. At 4,096 tokens with one caller, E → L was **1,760.25 → 16.48 ms** for token IDs and **1,767.02 → 15.19 ms** for client hashes. Within L, #75 Full (line1) vs Python was **-1.62%** and **+6.58%** respectively. Positive means lower latency.

One Ali H200, Qwen3-8B TP 1 layout, 36 BF16 layers, 144 KiB/token, seeded values. Both clients finish writing the GPU KV cache and synchronize. The [earlier CPU comparison](../08-transfer-modes/) ended at inline decode and commit on E but included paged placement on L. It cannot rank GPU transfer modes. No inference or TTFT was measured.

For one 4,096-token request with token IDs, #75 Full (line1) spent **2.01 vs 1.63 ms** on lookup and **1,758.19 vs 14.77 ms** on retrieve and sync (E vs L, p50). The bulk of the difference comes after lookup. E sends six inline pages for 576 MiB, stages unpinned data in pinned memory and scatters it. L writes the registered device buffers from the Server. These intervals include software overhead and do not isolate DMA time.

**Rust vs Python under L** depended on input. With token IDs, #75 Full (line1) had 0.94–6.55% higher p50 and 0.27–5.08% lower throughput across all six cells. The worst p99 increase was 27.78% at 256 tokens with one caller. With client hashes, p50 fell 2.98–25.49% and throughput rose 4.43–18.33%. The hash p50 win held in all 24 matched rounds. Under E, #75 Full (line1) lost 11/12 p50 cells and all 12 throughput cells to Python.

The unscored probe saw 90 inline page requests per input for 30 reads. L used lists with tokens and native Rust batches with client hashes. The hash group also disabled logging subscribers and KV events. Differences between input groups cannot be attributed to hashing alone.

## GPU ready p50 in ms ↓

For A vs B, 🟢 favors A, 🔴 favors B and ⚪ marks a tie. Factors divide the larger value by the smaller. Positive percentages favor A against B. The L wins column counts rounds favoring L over E.

|Callers|Input|Tokens|MiB|#75 Full (line1) E|#75 Full (line1) L|#75 Full (line1) E vs Python E|#75 Full (line1) L vs Python L|#75 Full (line1) L vs #75 Full (line1) E|L wins|
|---|---|---|---|---|---|---|---|---|---|
|1|Token IDs|256|36|100.998|3.697|🔴 1.003× (-0.31%)|🔴 1.05× (-4.63%)|🟢 27.32× (+96.34%)|4/4|
|1|Token IDs|1024|144|422.816|6.238|🔴 1.01× (-1.32%)|🔴 1.01× (-0.94%)|🟢 67.79× (+98.52%)|4/4|
|1|Token IDs|4096|576|1760.247|16.476|🔴 1.02× (-1.76%)|🔴 1.02× (-1.62%)|🟢 106.84× (+99.06%)|4/4|
|1|Client hashes|256|36|102.755|3.163|🔴 1.02× (-1.84%)|🟢 1.10× (+9.49%)|🟢 32.49× (+96.92%)|4/4|
|1|Client hashes|1024|144|437.679|5.623|🔴 1.04× (-4.26%)|🟢 1.07× (+6.37%)|🟢 77.84× (+98.72%)|4/4|
|1|Client hashes|4096|576|1767.021|15.192|🔴 1.01× (-0.85%)|🟢 1.07× (+6.58%)|🟢 116.31× (+99.14%)|4/4|
|4|Token IDs|256|36|232.946|8.155|🔴 1.06× (-5.67%)|🔴 1.07× (-6.55%)|🟢 28.56× (+96.50%)|4/4|
|4|Token IDs|1024|144|1034.288|16.026|🔴 1.11× (-10.52%)|🔴 1.04× (-3.70%)|🟢 64.54× (+98.45%)|4/4|
|4|Token IDs|4096|576|3815.373|52.376|🔴 1.06× (-5.78%)|🔴 1.02× (-1.89%)|🟢 72.85× (+98.63%)|4/4|
|4|Client hashes|256|36|223.378|5.546|🟢 1.003× (+0.32%)|🟢 1.34× (+25.49%)|🟢 40.27× (+97.52%)|4/4|
|4|Client hashes|1024|144|1027.977|14.072|🔴 1.03× (-3.30%)|🟢 1.09× (+8.12%)|🟢 73.05× (+98.63%)|4/4|
|4|Client hashes|4096|576|3794.873|50.814|🔴 1.07× (-6.67%)|🟢 1.03× (+2.98%)|🟢 74.68× (+98.66%)|4/4|

<details>
<summary>Measurement and checks</summary>

Four rounds alternated E/L then L/E with the same client and Server CPU affinity (100–107), gRPC aio, fresh Servers and 2 GB L1. Token inputs used default logging and KV events. Client BLAKE3 hashes were prepared before timing, with logging subscribers and the KV event log disabled for every hash arm. All 2,624 scored reads passed full hit and per-layer GPU data checks. The separate path probes and warmups did not contribute timings. GPU-ready latency runs from lookup to synchronized destination writes. Complete includes END_SESSION. Each p50 is the median of four round medians. p95 and p99 use pooled nearest ranks. With 16–80 reads per cell p99 equals max. Throughput includes checks between calls.

[Method](METHOD.md) · [Driver](driver.py) · [Raw timestamps](raw/requests.jsonl.gz) · [Server checks](raw/servers.csv) · [Unscored path counters](raw/paths.json)

</details>
