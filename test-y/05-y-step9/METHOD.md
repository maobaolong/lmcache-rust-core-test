# y-step9 · protocol and replay

[Overview](README.md) · [Original protocol](../METHOD.md) · [Earlier y-step8 study](../04-recheck/) · [Issue #54](https://github.com/maobaolong/LMCache/issues/54)

## Source and setup

This is a CPU study on yotta-26. All four versions run the same release build settings. The test harness is external. No probes are loaded into the acceptance or uninstrumented Server processes. The gzip patches are cumulative Git diffs against y-step8. Applying one to a new copy of the base creates the tested code for that column.

|Revision|Tested source|Change relative to previous column|
|---|---|---|
|y-step8 (line1)|[bac1199e7](https://github.com/maobaolong/LMCache/commit/bac1199e7b969ba7e966398c68b2906c000c2d10)|[Draft #75](https://github.com/maobaolong/LMCache/pull/75)|
|Batch decode (line1)|[bbb851983](https://github.com/maobaolong/LMCache/commit/bbb851983af8575ad4a62e3c0a76daff87f3e903) · [patch](decode.patch.gz)|Validate the frame list and reconstruct typed tensor views in one warning scope.|
|Lookup reuse (line1)|[7dd0401b7](https://github.com/maobaolong/LMCache/commit/7dd0401b78fd32d8fe01c4b4bbd6f048d70d3913) · [patch](keys.patch.gz)|Retain the server-computed BLAKE3 prefix until the session asks for those hashes.|
|Batch export (line1)|[4323e4a2e](https://github.com/maobaolong/LMCache/commit/4323e4a2e24ae9ba6904ef1e2854de6246f7a95a) · [patch](frames.patch.gz)|Verify live leases together in Rust, snapshot the requested bytes of small uniform groups and reuse existing wire validation.|

[Host](raw/machine.txt) · [Installed base](raw/installed.txt) · [CPU pins](../../scripts/requirements.txt) · [Server dependencies](../03-server/server.txt) · [Driver revision](../../scripts/src.sha). Linux x86_64, two Xeon Platinum 8460Y+ sockets, CPython 3.12.16 with GC and the GIL enabled, Torch 2.11.0+cpu and Rust 1.100.0. Both GPU visibility variables are disabled and the build checks Torch has no CUDA support. No GPU was used. NUMA placement does not isolate frequency, cache, memory bandwidth or other activity. The measured run used Git archives and an existing toolchain with these pins. Replay bootstraps from scratch. The recorded run overlaps installation and distinct CPU sets. The replay builds first.

## L1 acceptance

[Manager schedule](manager.sh) · [Scoring](score.py) · [Original job runner](../../scripts/one.sh) · [Second NUMA node](../../scripts/next.sh) · [Timeline with UTC load samples](raw/timeline).

- All four revisions share a block, with the first lane rotating each round. Each trial is a fresh process. CPUs 8–39 on node 0 run seven public ObjectKey and StorageManager trials plus 17 inline CPU copy trials per build. CPUs 56–71 on node 1 run seven packed and 14 worker trials per build. There are 208 timed jobs. We use the integrated manager in every lane. The two original job runners are byte-identical to their archived versions. The packed adapter imports the integrated converter. No change to the timed loops.
- One million resident 64-byte objects, batch size 1,000, 32-byte hashes, 300 batches and seed 0. Inputs are ready before timing. The ObjectKey test includes eviction. Two-second scaling windows cover disjoint and overlapping keys at 1/2/4/8/16 threads. The worker diagnostic uses 64,000 objects, 16 overlapping batches and five warmups. Inline uses the original tensor clone workload. It does not serialize or transfer a response.
- A result is the median of per-process statistics, including each p99. The four geometric means use the resulting medians. Each of read, write, successful writes and batch latency must stay within 3% of y-step8. Each of 58 ObjectKey, 40 StorageManager, 16 inline and 48 packed metrics must stay within 10%, and all 58 ObjectKey metrics must beat Python. RSS, GC, fairness, switches and other diagnostics are retained outside those gates.
- **Python and #59 (line2)** are the unchanged [archived controls](../04-recheck/raw/) from the previous yotta-26 experiment. They are context across runs. Their original samples are from [d47b2954a](https://github.com/maobaolong/LMCache/commit/d47b2954a48bd2110cf5c33a2cdd12fd6494f3c8) and [c517413cb](https://github.com/maobaolong/LMCache/commit/c517413cbec5e15ca7521ecb9dab6683748ec800). Python lacks the eight ordered-view statistics. The y-step8 baseline is freshly measured. Each candidate also has a comparison with its preceding stage.
- The first seven packed trials exposed a loss for Lookup reuse (line1). After that result, we specified 14 more packed trials on **every** build. [repeat_packed.sh](repeat_packed.sh) continues the original order. Both [the original gate](gates.md) and [all 21 packed trials](extended/gates.md) remain. No sample is discarded. The 114 non-packed metrics are unchanged. [Additional timeline](extra-packed/timeline).
- A separate control ran all 40 StorageManager metrics in 12 fresh processes per build on CPU 56 with memory on node 1. Four different orders are repeated three times. [CPU 56](pinned.md) samples the reported frequency outside every tenth overlapping timed operation. It requires Linux cpufreq and does not contribute gate samples.
- After the worker maxima moved, we ran [16 additional alternating pairs](workers.md) of y-step8 and the final build. Each worker job uses the same CPUs 56–71 and NUMA binding as before. These independent measurements remain separate from the four-version rotation and do not affect acceptance.
- For A vs B, higher is better uses 🟢 +A/B× or 🔴 −B/A× and 100 × (A − B) / B. Lower is better uses 🟢 +B/A× or 🔴 −A/B× and 100 × (B − A) / B. Positive favors A. A dash identifies a missing equivalent, a descriptive field or undefined ratio. Percentages use unrounded values.

## Standard Server

[Original driver](../03-server/rpc.py) · [Balanced trials](server.sh) · [Longer trials](confirm.sh) · [Four callers](concurrent.sh) · [Trace driver](profile.sh) · [Server timing tables](server.md) · [Timing breakdown](costs.md).

- CPUs 44–51 run a stock CLI Server and client with unmodified asyncio gRPC, one registered engine-driven context, one 0.1 GB preallocated DRAM pool and LRU. Usage and metrics off. The three sizes are 4, 128 and 512 chunks, eight tokens and 2 KiB per chunk, float32 shape [2,2,8,16]. Preseed the keys. A warm full-hit read times lookup, wait_prefetch_status, prepare_retrieve, decode, commit_retrieve and end_session. The driver verifies hits, tensor contents, selected pool, no read/write locks or staging objects and no outstanding jobs or sessions.
- Each revision runs six permutations of Python, Rust L1 (line1) and Full (line1). Python omits the implementation flag. Rust L1 (line1) selects the pool alone. Full (line1) additionally selects native LRU, storage controllers and storage planning. Common code improvements can benefit all three. These are fresh controls on each revision. Eight warmups followed by 55 measured reads per size per process give 2,970 reads per revision. Complete and lookup p50 use the median of trial medians. P95 and p99 use pooled nearest ranks. The fourth slowest of 330 sets p99. Compare like configurations across revisions.
- The standard Server run was sequential by revision. The independent longer test rotates four revisions in a balanced Latin square. It uses Full (line1), 300 measured reads per size after eight warmups in each of four fresh Servers per revision, or 1,200 per size. The [concurrent study](concurrent.md) shares a registered client across four threads with independent sessions. It compares the base and the final revision only. Separate [coverage](coverage.json) uses diagnostic hooks to verify that both new paths ran for every size.
- [Span reconstruction](../04-recheck/profile/spans.py) uses the same monotonic clock on this host. One extra instrumented run per revision repeats the standard driver with [client](../04-recheck/profile/trace.py) and [Server hooks](../04-recheck/profile/hooks.py). Innermost spans take precedence, then overlapping GC time is counted just once. Each read's partition must add to elapsed time. Percentages are shares of traced **mean** latency. Tracing perturbs the workload. RPC durations and functional stage sums are alternative views. The residual outside dispatch includes client and transport work, scheduling and instrumentation.
- This measures serial and four-caller CPU hits. No timing claims for misses, Server writes, cross-host traffic, GPU DMA, model execution or vLLM TTFT.

## Reproduce

Use a checkout of the test-y branch of maobaolong/lmcache-rust-core-test. From this directory with Python 3.12, standard library only and assertions enabled, re-score the recorded data with

```bash
python3 score.py
python3 diagnostics.py
python3 workers.py
python3 server_report.py
python3 contention.py
python3 pin_report.py
```

For a fresh run use a Linux x86_64 host with the same CPU/NUMA mappings, permission for memory binding, local CPU frequency readings, a C/C++ compiler, pkg-config, Git, Bash, curl, numactl, taskset, gzip, tar and network access to GitHub, uv, PyPI, the PyTorch CPU index and Rust. Use a new directory outside a checkout. The build and CLI dependency pins are linked above.

```bash
bash replay.sh "$HOME/lmcache-y9-acceptance"
```

The replay writes logs and raw results in that build root and generated tables under its report directory. Historical Python and #59 (line2) samples are read from this repository. To remeasure those historical builds independently see [their instructions](../04-recheck/README.md). A failed final gate exits nonzero after writing its tables. Generated reports refer to source documentation in the test repository.
