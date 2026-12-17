# y-step10 · protocol and replay

[Overview](README.md) · [Original protocol](../METHOD.md) · [Earlier y-step9 study](../05-y-step9/) · [Issue #54](https://github.com/maobaolong/LMCache/issues/54)

## Source and setup

This is a CPU study on yotta-26. All three versions run the same release build settings. The test harness is external. No probes are loaded into the acceptance or uninstrumented Server processes. The gzip patches are cumulative Git diffs against y-step9. Applying one to a new copy of the base creates the tested code for that column.

|Revision|Tested source|Change relative to previous column|
|---|---|---|
|y-step9 (line1)|[4323e4a2e](https://github.com/maobaolong/LMCache/commit/4323e4a2e24ae9ba6904ef1e2854de6246f7a95a)|[Draft #76](https://github.com/maobaolong/LMCache/pull/76)|
|Native batches (line1)|[58615f774](https://github.com/maobaolong/LMCache/commit/58615f7748dd3ef2a7e6edbd496efabbeb520ba3) · [patch](batch.patch.gz)|Use one native key batch for inline lookup, retrieval, release and touch. Retain a separate locked range and defer event keys.|
|Rust Session (line1)|[697c019bc](https://github.com/maobaolong/LMCache/commit/697c019bce86285b6c97e66c2ecaff618097a2fd) · [patch](native.patch.gz)|Add rolling BLAKE3 in Rust with separate speculative and committed session prefixes.|

[Host](raw/machine.txt) · [Installed base](raw/installed.txt) · [CPU pins](../../scripts/requirements.txt) · [Server dependencies](../03-server/server.txt) · [Driver revision](../../scripts/src.sha). Linux x86_64, two Xeon Platinum 8460Y+ sockets, CPython 3.12.16 with GC and the GIL enabled, Torch 2.11.0+cpu and Rust 1.100.0. Both GPU visibility variables are disabled and the build checks Torch has no CUDA support. No GPU was used. NUMA placement does not isolate frequency, cache, memory bandwidth or other activity. The measured run used Git archives and an existing toolchain with these pins. Replay bootstraps from scratch. The recorded run overlaps installation and distinct CPU sets. The replay builds first. The experiment uses an external CPU observer and the recorded CLI tests require local TCP ports and POSIX SHM. The same-core comparison changes only StorageManager CPU affinity and sample count. Measured and replay schedules preserve order within each job family. Wall-clock overlap across the different CPU sets can differ.

## L1 acceptance

[Manager schedule](manager.sh) · [Scoring](score.py) · [Original job runner](../../scripts/one.sh) · [Second NUMA node](../../scripts/next.sh) · [Timeline with UTC load samples](raw/timeline).

- All three revisions share a block, with the first lane rotating each round. Each trial is a fresh process. The CPU builds use the same source checkout layout and flags. [Extension digests](raw/extensions.txt) match for the base and first candidate. The final Rust extension contains the session changes. CPUs 8–39 on node 0 run seven public ObjectKey and StorageManager trials plus 17 inline CPU copy trials per build. CPUs 56–71 on node 1 run seven packed and 14 worker trials per build. There are 156 timed jobs. We use the integrated manager in every lane. The two original job runners are byte-identical to their archived versions. The packed adapter imports the integrated converter. No change to the timed loops.
- One million resident 64-byte objects, batch size 1,000, 32-byte hashes, 300 batches and seed 0. Inputs are ready before timing. The ObjectKey test includes eviction. Two-second scaling windows cover disjoint and overlapping keys at 1/2/4/8/16 threads. The worker diagnostic uses 64,000 objects, 16 overlapping batches and five warmups. Inline uses the original tensor clone workload. It does not serialize or transfer a response.
- A result is the median of per-process statistics, including each p99. The four geometric means use the resulting medians. Each of read, write, successful writes and batch latency must stay within 3% of y-step9. Each of 58 ObjectKey, 40 StorageManager, 16 inline and 48 packed metrics must stay within 10%, and all 58 ObjectKey metrics must beat Python. RSS, GC, fairness, switches and other diagnostics are retained outside those gates.
- **Python and #59 (line2)** are the unchanged [archived controls](../04-recheck/raw/) from the previous yotta-26 experiment. They are context across runs. Their original samples are from [d47b2954a](https://github.com/maobaolong/LMCache/commit/d47b2954a48bd2110cf5c33a2cdd12fd6494f3c8) and [c517413cb](https://github.com/maobaolong/LMCache/commit/c517413cbec5e15ca7521ecb9dab6683748ec800). Python lacks the eight ordered-view statistics. The y-step9 baseline is freshly measured. Each candidate also has a comparison with its preceding stage.
- The same 14 extra packed rounds as in the y-step9 investigation were scheduled in advance for all three builds. [repeat_packed.sh](repeat_packed.sh) continues the rotating order after the node 1 jobs finish. Both [the original gate](gates.md) and [all 21 packed trials](extended/gates.md) remain. The expanded comparison also incorporates the StorageManager confirmation below. The inline confirmation is described below. The 58 ObjectKey checks are unchanged. [Additional timeline](extra-packed/timeline). The replay runs the same extra trials after both nodes finish.
- [Worker diagnostics](workers.md) retain the entire original set and separately show 16 additional base/final pairs after large four-thread p50 swings in the first four rounds. They alternate which build starts first. No extra worker or Server sample enters the original gates.
- [Fixed CPU](pinned.md) isolates a separate StorageManager diagnostic on CPU 44 on node 1 with memory on node 0. The [schedule](pin.sh) repeats all six orders twice per build. The [probe](pinned.py) samples Linux cpufreq outside every tenth overlapping operation. Results are independent of the acceptance samples. This is cross-socket and cannot replace the original controls. The host needs readable scaling_cur_freq for this extra test and the external observer.
- After seeing a 25.61% overlapping finish p99 loss through the first three paired StorageManager trials, we scheduled 14 extra rounds for each revision while round four was in progress. [Original placement](repeat_production.sh) and [timeline](extra-production/timeline). Report the first 21 together before the additional 24 below. The first seven remain separately scored. No sample filtering or frequency normalization.
- The random inline cycle p99 loss after 15 rounds prompted a second [17-round inline comparison](repeat_inline.sh) on every build. The expanded results use all 34 trials. [Timeline](extra-inline/timeline). The inline test runs the reference copy group from the [old driver](../../scripts/driver/inline.py), separately from the production gRPC implementation.
- Six StorageManager p99 losses remained after the first 21 trials on the final build. [24 further trials](balanced.sh) repeat all six orders four times with the original CPU mask, driver and NUMA placement. [An observer](sample_cpu.py) on CPU 52 polls the workload process from outside every 25 ms. Linux scaling_cur_freq is a sampled estimate. It does not measure a specific operation. See [all three cuts](placement.md), including the pooled 45-trial result. All rounds count equally.
- [Same-node placement check](locality.md) repeats the disputed 40 StorageManager and 16 inline checks with the original 7 and 17 trial counts. CPU 7 and memory are on NUMA node 0. [The script](locality.sh) restricts only the single-threaded driver affinity to one CPU outside the main range. No change to the workload, timing or aggregation. This check overlaps the later inline and balanced runs and does not enter the original or expanded gates.
- [Wall vs thread time](tails.md) separately records thread resource counters on CPU 6 with memory on node 0. All three revisions run each of six orders. The observed run overlaps the later controls. The replay runs this probe separately, after the two controls. No changes to the scored workload.
- [GC windows](windows.md) show raw timings with generation-2 GC time for selected write windows. The comparison uses the unadjusted samples.
- For A vs B, higher is better uses 🟢 +A/B× or 🔴 −B/A× and 100 × (A − B) / B. Lower is better uses 🟢 +B/A× or 🔴 −A/B× and 100 × (B − A) / B. Positive favors A. A dash identifies a missing equivalent, a descriptive field or undefined ratio. Percentages use unrounded values.

- The additional [paired CPU test](paired.sh) covers all 32 CPUs in the original 8–39 range. Each triplet shares one CPU and the original memory binding. Use the same driver, one process per revision, and cycle all six orders. Only the 40 StorageManager metrics change in the [matched comparison](matched/gates.md). The unrestricted and fixed-affinity data stay separate.

## Engine-driven Server

[Original driver](../03-server/rpc.py) · [Balanced trials](server.sh) · [Longer trials](confirm.sh) · [Four callers](concurrent.sh) · [Trace driver](profile.sh) · [Server timing tables](server.md) · [Timing breakdown](costs.md).

- CPUs 44–51 run a stock CLI Server and client with unmodified asyncio gRPC, one registered engine-driven context, one 0.1 GB preallocated DRAM pool and LRU. Usage and metrics off. The three sizes are 4, 128 and 512 chunks, eight tokens and 2 KiB per chunk, float32 shape [2,2,8,16]. Preseed the keys. A warm full-hit read times lookup, wait_prefetch_status, prepare_retrieve, decode, commit_retrieve and end_session. The driver verifies hits, tensor contents, selected pool, no read/write locks or staging objects and no outstanding jobs or sessions.
- Each revision runs six permutations of Python, Rust L1 (line1) and Full (line1). Python omits the implementation flag. Rust L1 (line1) selects the pool alone. Full (line1) additionally selects native LRU, storage controllers and storage planning. No extra native-request flag is passed. Only Full is expected to activate the new code. These are fresh controls on each revision. Eight warmups followed by 55 measured reads per size per process give 2,970 reads per revision. Complete and lookup p50 use the median of trial medians. P95 and p99 use pooled nearest ranks. The fourth slowest of 330 sets p99. Compare like configurations across revisions.
- The standard Server run was sequential by revision. The independent longer test uses all six orders of three revisions. It uses Full (line1), 300 measured reads per size after eight warmups in each of six fresh Servers per revision, or 1,800 per size. The [concurrent study](concurrent.md) shares a registered client across four threads with independent sessions. It compares the base and the final revision only. Separate [coverage](probe/) uses diagnostic hooks to verify that both new paths ran for every size.
- [Span reconstruction](../04-recheck/profile/spans.py) uses the same monotonic clock on this host. One extra instrumented run per revision repeats the standard driver with [client](../04-recheck/profile/trace.py) and [Server hooks](hooks.py). Innermost spans take precedence, then overlapping GC time is counted just once. Each read's partition must add to elapsed time. Percentages are shares of traced **mean** latency. Tracing perturbs the workload. RPC durations and functional stage sums are alternative views. The residual outside dispatch includes client and transport work, scheduling and instrumentation.
- This measures serial and four-caller CPU hits. No timing claims for misses, Server writes, cross-host traffic, GPU DMA, model execution or vLLM TTFT.

## LMCache-driven Server

[Driver](lm_driven.py) · [Schedule](lm_driven.sh) · [Coverage](lm_probe.sh) · [Four callers](lm_parallel.py) · [SHM results](lm-driven/README.md).

- Run a separate CLI Server with `--supported-transfer-mode lmcache_driven`, registering two CPU layers with the built-in POSIX SHM wrapper and CPU event backend. The synchronous CPU implementation uses the platform StubEvent. No transfer methods, callbacks or server responses are mocked. Use two four-token blocks per chunk, one KV head of width 16, K and V, NHD float32. This retains 2 KiB per chunk. The process needs a shared POSIX SHM namespace, writable space and an LMCache CPU extension. Use the same clients, pool options, sizes, permutations, counts and timing statistics as above.
- Store once per size. Drain asynchronous completion callbacks after seeding. Clear destination blocks before each measured call. Time lookup, wait_prefetch_status, retrieve into the shared blocks and end_session. Check every value in both layers after every read. Check zero pending sessions, jobs, staging, read and write locks after each size. This final poll can take more than one attempt, so its elapsed time is recorded outside the request. In the four-thread case give each caller distinct destination blocks. Throughput includes the client-side validation and clearing between reads.
- [Precomputed client hash runs](hash-study/lm-driven/README.md) repeat the full schedule on CPUs 56–63. [The driver generator](lm_hash.sh) enables native request keys on Full, turns off logging subscribers and the KV event log for all three configurations and constructs hashes before the timed interval. The [separate probe](hash-study/lm-driven/probe/) must verify 30 native lookups, 30 transfer reads, 30 finishes and 30 touches. These changes allow the existing LMCache-driven native path on #76 as well. The token trials kept their own CPU set and normal logging. Compare revisions within the same input type only. The hash schedule overlaps the token schedule and the CPU pairs during collection. The earlier [separate Ali experiment](../07-lmcache-driven/) is not a source of timing samples here.
- The [CPU transfer trace](shm-costs.md) uses the hook in the earlier study to time the real CPU cache transfer. It matches monotonic client and Server clocks for an independent Full run. Both token and hash inputs use CPUs 52–55 for these diagnostics only.
- Compare builds within each transfer mode. Inline transmits frames and pays client decode costs. SHM reads transfer blocks through the CPU cache context. Neither measurement estimates GPU transfer time.

## Correctness

[CPU tests](../03-server/stage.sh) · [Additional transfer tests](extras.sh) · [CLI counters](coverage_probe.py) · [Lifecycle calls](flows.py) · [Verification](verify_paths.py) · [Rejected pilots](discovery/README.md).

- [AST comparison](api_parity.py) checks that both revisions retain every existing method body, decorator and signature in the Rust DRAM and StorageManager Python modules. [Results](raw/api-parity.txt). This is a source check. It cannot prove equivalence for all callers or linked binaries.
- [Session parity](session_parity.py) compares 1,792 transitions against Python with seed 76, eight chunk sizes from 1 to 1,024 tokens, uint32 edge cases, shorter reads, speculative suffix changes and switches to client hashes. [Recorded checks](raw/parity.txt).
- Each Server probe runs the real CLI. The separate counter run measures ten requests per size including warmups. Six calls to resolve_obj_keys remain for seeding stores. The timed driver does not import the probe.
- For lifecycle checks only, turn off the KV event log to permit client-supplied hashes. Check paged reads, early commit, an engine-covered prefix, release, cache salt, partial hits and a read past the last hit. The script checks exact response equality across the three builds, including zero remaining locks after the unsuccessful read. The timing workload retains the standard event and logging settings.
- The Rust session stores pending prompt bytes and the committed hash prefix. Python owns the session registry, lifetime and claim coordination. This tests the single-pool, single-worker, chunk-aligned inline path. Other storage topologies, alternative hash algorithms and observer configurations requiring the legacy path cannot infer these speedups.

## Reproduce

Use a checkout of the test-y branch of maobaolong/lmcache-rust-core-test. From this directory with Python 3.12, standard library only and assertions enabled, re-score the recorded data with

```bash
python3 diagnostics.py
python3 pin_report.py
python3 placement.py
python3 locality_report.py
python3 tails_report.py
python3 workers.py
python3 verify_paths.py
python3 server_report.py
python3 lm_report.py
python3 lm_times.py
python3 contention.py
python3 discovery/diagnostics_pilot.py
python3 score.py
```

For a fresh run use a Linux x86_64 host with the same CPU/NUMA mappings, permission for memory binding, a C/C++ compiler, pkg-config, Git, Bash, curl, numactl, taskset, gzip, tar and network access to GitHub, uv, PyPI, the PyTorch CPU index and Rust. Use a new directory outside a checkout. The build and CLI dependency pins are linked above.

```bash
bash replay.sh "$HOME/lmcache-y10-acceptance"
```

The replay writes logs and raw results in that build root and generated tables under its report directory. Historical Python and #59 (line2) samples are read from this repository. To remeasure those historical builds independently see [their instructions](../04-recheck/README.md). The scorer intentionally returns a nonzero status if the original, expanded or matched final build fails. The archived original and expanded runs failed. Run the other reporting commands even if this occurs. Generated reports refer to source documentation in the test repository.
