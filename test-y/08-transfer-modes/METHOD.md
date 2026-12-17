# Matched transfer-mode benchmark

[Summary](README.md) · [All metrics](tables.md) · [Individual trial pairs](pairs.csv) · [Archive](raw/)

## Question and scope

On [#75 (line1)](https://github.com/maobaolong/LMCache/pull/75), does `lmcache_driven` (L) complete a warm, fully cached read faster than `engine_driven` (E)? Both modes share the same [revision](https://github.com/maobaolong/LMCache/commit/bac1199e7b969ba7e966398c68b2906c000c2d10), host, CPU set, input and payload. Compare implementations within a mode and modes within an implementation. All Python controls come from this run.

E returns typed inline tensors to the client. L writes the data into a registered paged KV cache in CPU shared memory. These are different API completion points. E ends with decoded inline tensors. It does not scatter those tensors back into a paged cache. L completes that placement. Neither timing includes inference, CUDA IPC, GPU DMA, a remote network hop or a running vLLM engine. The results describe these CPU paths only.

## Environment and controls

- One Ali H200 host with two Xeon Platinum 8480C sockets. Every client and Server process inherited CPU affinity 44–51 on NUMA node 0. The driver checked both masks. All trials ran sequentially. No other measured pair ran during startup or timing. The machine was shared, without exclusive CPU, memory bandwidth or frequency control. See [host](raw/machine.txt), [observed order, load and components](raw/servers.csv) and [installed packages](raw/installed.txt).
- The [build](compile.sh) used release Rust and [the same CPU settings](../../scripts/env.sh) for both protocols. CPython 3.12.16 with the GIL and GC enabled, CPU-only PyTorch 2.11.0, Rust 1.100.0, hash seed 0 and one OpenMP and OpenBLAS thread. GPU visibility was disabled and the driver asserted a CPU Torch build. The Server used the stock CLI with asyncio gRPC over loopback. The command sets the supported transfer mode explicitly.
- **Python** uses the existing Python pool, eviction, controllers and storage manager. **#75 L1 only (line1)** selects Rust DRAM alone. **#75 Full (line1)** also requests Rust eviction, controllers, storage manager and native keys. Both modes receive the same flags within each pair. The Server [enables packed context only in L](https://github.com/maobaolong/LMCache/blob/bac1199e7b969ba7e966398c68b2906c000c2d10/lmcache/v1/multiprocess/server.py#L440-L451).
- The **token** group sends the token prefix and leaves logging and KV events at their defaults. The **hash** group sends equivalent BLAKE3 chunk hashes. Hash generation and key construction are outside latency timing. Both modes and every backend in the hash group use `--kv-event-log-size 0 --disable-logging`. These flags remove [token-reporting requirements](https://github.com/maobaolong/LMCache/blob/bac1199e7b969ba7e966398c68b2906c000c2d10/lmcache/v1/multiprocess/engine_context.py#L60-L86) and allow [eligible native reads](https://github.com/maobaolong/LMCache/blob/bac1199e7b969ba7e966398c68b2906c000c2d10/lmcache/v1/distributed/storage_manager.py#L342-L355). All configurations disable metrics and gRPC metrics. Comparing tokens to hashes also changes observer settings.
- Each process gets a fresh, private 0.1 GB preallocated DRAM pool, LRU, a single worker and no eviction pressure. The deterministic payload has two layers, K and V, two heads of width eight, float32, four tokens per block and eight tokens per chunk. An inline chunk and the corresponding two NHD blocks contain the same 2 KiB. Sizes 4, 128 and 512 therefore transfer 8 KiB, 256 KiB and 1 MiB.

## Read sequence

1. [The driver](paired.py) waits for HTTP health and gRPC ping and checks the chosen components. It registers the engine context for E or the named shared memory segments for L. It seeds the cache via PREPARE_STORE and COMMIT_STORE for E or STORE for L and checks for pending work. Setup and stores are untimed.
2. Clear destination buffers to a sentinel, construct a per-request key and start the monotonic timer. Issue LOOKUP and WAIT_PREFETCH_STATUS and require the exact token count. The second timestamp ends **Lookup**.
3. E performs PREPARE_RETRIEVE, validates and decodes every tensor, then sends COMMIT_RETRIEVE. L performs RETRIEVE and synchronizes the CPU completion event. Both wait for END_SESSION. The third timestamp ends **Read**.
4. Compare every returned value to the original. Four simultaneous callers share a registered client and synchronize after warmup. They use independent request IDs and disjoint destination blocks. After each size, poll outside timing until read locks, write locks, staged objects, active sessions and prefetch jobs are zero. Read completion callbacks can run after the RPC returns.
5. [The collector](collect.py) checks the log for the compiled transfer module, actual asyncio transport, SHM registration where appropriate, and errors. The separate [path probe](probe.py) counts calls on a fresh Full Server for each input and protocol. It runs after all measured trials and contributes no scored timestamps. See [probe counters](raw/coverage.json).

## Order and statistics

|Study|Trials|Backends|Reads per protocol, backend, input and size|
|---|---:|---|---:|
|Single caller|6 × 55|Python, #75 L1 only (line1), #75 Full (line1)|330|
|Four callers|4 × 4 × 40|Python, #75 Full (line1)|640|
|Longer confirmation|4 × 300|Python, #75 Full (line1)|1,200|

Every caller makes eight additional warmups per size. [The schedule](run.sh) places E and L in adjacent processes for the same input and backend. Even rounds start with E and odd rounds with L. The input order also reverses. Single-caller trials use all six permutations of the three backends. Python and Full each go first twice during four-caller and [confirmation trials](one.sh). A new Server starts for every protocol and backend. The [per-Server log](raw/servers.csv) gives the actual order and UNIX timestamps in nanoseconds. The final three columns are host load averages at block start.

- [Samples](raw/requests.jsonl.gz) contain per-caller triples of start, lookup completion and final completion in monotonic nanoseconds. Each JSON line represents one size on one Server. The round identifies the matched pair, the trial field the backend position. [Scoring](report.py) checks all 56,040 measured reads from 136 Server starts. Sample acquisition periods and Server lifetimes must be disjoint across trials.
- p50 is the median of trial medians. p95 and p99 use pooled nearest ranks. Max is the largest single observation. Four-caller samples pool all callers within one trial. Throughput is the median of trial rates, each measured from the first timed start through the last timed completion. It includes intervening setup and the protocol-specific payload checks between calls. Latencies exclude these checks. The paired win count uses per-trial statistics. A few outliers can dominate pooled tails, especially p99 with 330 samples.
- Following [#54](https://github.com/maobaolong/LMCache/issues/54), **A vs B** shows max(A, B) / min(A, B) on unrounded values. 🟢 means A wins, 🔴 means B wins, ⚪ means equal. Latency ↓ uses 100 × (B − A) / B. Throughput ↑ uses 100 × (A − B) / B. Positive percentages favor A. The L vs E columns always use E as B. The other comparisons use the Python control for the same mode.

## Reproduction

Use the `test-y` branch of this repository. From this directory, re-score the archived data with Python 3.12 and assertions enabled. Only the standard library is needed.

```bash
python3.12 report.py
python3.12 breakdown.py
```

For a fresh measurement use Linux x86_64 with the same CPU topology, taskset access to CPUs 44–51, writable /dev/shm, loopback, Bash, Git, gcc, g++, pkg-config, tar, curl, gzip, sed, numactl and access to GitHub, Astral, CPU PyTorch wheels, PyPI, crates.io and Rust distribution servers. The [replay](replay.sh) installs local toolchains and dependencies in a new directory outside the checkout. The original run streamed the same Git archive from a local repository. Keep other benchmark processes off the measured cores.

```bash
bash replay.sh "$HOME/lmcache-paired-cpu"
```

The new directory contains raw samples, Server logs, [metrics](metrics.csv), [trial pairs](pairs.csv), [summary](summary.md), [post-lookup p50](breakdown.md) and [full tables](tables.md). A failed comparison of output bytes, missing trial, wrong backend or undrained lock stops validation.
