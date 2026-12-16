# How to reproduce the Rust DRAM L1 comparisons

[Issue 54](https://github.com/maobaolong/LMCache/issues/54) defines the workload and naming. The [previous Step 7 report](https://github.com/maobaolong/LMCache/issues/54#issuecomment-7762680710) supplies the historical control. All six candidate PRs are opt-in and share the same [Step 2](https://github.com/LMCache/LMCache/pull/7387) base at [80ba14ac1](https://github.com/maobaolong/LMCache/commit/80ba14ac118f5303c10dfba9d68e6df9454bcd19). No pre-existing Python runtime file changes in the stack.

## Read the reports

Each group has a Markdown report, full precision comparison CSV, per-run CSV and checksummed raw JSON. The [first group](01-x-step8/) stores the common controls once. Its archive is separate from the fresh measurements. The results include slowdowns, memory, GC, timing windows, raw counters and each thread count.

* A is the candidate and B is the named control. For ↑, 🟢 +A/B is better and 🔴 −B/A is worse. For ↓, 🟢 +B/A is better and 🔴 −A/B is worse. The sign denotes the winner. ⚪ means equal. A dot marks a descriptive value. A dash marks a missing measurement or an undefined comparison. A zero denominator gives no ratio.
* The percentage is 100 × (A − B) / B for throughput and 100 × (B − A) / B for latency or resource cost. A decrease from 4 ms to 2 ms gives 🟢 +2× (+50%). A decrease from 4 M to 2 M key-ops/s gives 🔴 −2× (−50%).
* Report the median of run-level statistics for each metric, including run-level p99s. Compute geometric means over these per-metric medians. Read and write each cover ten cases. Successful writes use the ten committed-key rates. Batch latency covers seven operations × four statistics. No overall average mixes units.
* The primary criterion from the previous comparison is 58 ObjectKey metrics with no loss above 10% against Step 7 #42 (line1). Also check the 40 production, 16 inline and 48 packed timings separately. The 64k-object worker diagnostic, RSS, GC, fill and descriptive counters are reported separately. Check actual commit rates and the slowest workers before interpreting total throughput.
* The paired Step 7 column uses the control from the same rounds as the final x-step8 on each CPU set. Previous Step 7 includes all fresh controls throughout the campaign, including the paired rounds. The two columns share data. Only the latter appears in the per-run CSV to avoid duplicate observations.
* The historical Step 7 JSON comes from the [original verification archive](https://github.com/user-attachments/files/36421069/line1-step7-6774c0d7c-verification.zip), SHA-256 `39aaad82b1ac01e59c4e0cf6c1f82728de492532bd980ac6d21ca5523042337d`. The [unpacked reference runs](01-x-step8/archive/) are included for offline comparison. Historical results are never pooled with new runs.

## Source revisions

The [manifests](scripts/) pin every checkout. Python uses the existing DramL1Manager at the #63 (line1) checkout with the Python implementation selected. #63 (line1) and #59 (line2) are distinct controls. The source-only checkout provides ApostaC's workload generator and baseline constants. Rust Direct (line2) bypasses L1Manager and is outside this manager comparison.

|Lane|Purpose|LMCache commit|
|---|---|---|
|step7|[#42 (line1)](https://github.com/maobaolong/LMCache/pull/42)|[6774c0d7c95e6296ce01220315b26381c82b6a90](https://github.com/maobaolong/LMCache/commit/6774c0d7c95e6296ce01220315b26381c82b6a90)|
|line1|[#63 (line1)](https://github.com/maobaolong/LMCache/pull/63)|[d47b2954a48bd2110cf5c33a2cdd12fd6494f3c8](https://github.com/maobaolong/LMCache/commit/d47b2954a48bd2110cf5c33a2cdd12fd6494f3c8)|
|pr62|[#62 (line1)](https://github.com/maobaolong/LMCache/pull/62)|[c4076cf8511dfa971e265f137b27c1eba161d251](https://github.com/maobaolong/LMCache/commit/c4076cf8511dfa971e265f137b27c1eba161d251)|
|line2|[#59 (line2)](https://github.com/maobaolong/LMCache/pull/59)|[c517413cbec5e15ca7521ecb9dab6683748ec800](https://github.com/maobaolong/LMCache/commit/c517413cbec5e15ca7521ecb9dab6683748ec800)|
|src|Workload generator|[e730c62423826aeb8bca8965af242e8ce2bb475a](https://github.com/maobaolong/LMCache/commit/e730c62423826aeb8bca8965af242e8ce2bb475a)|
|initial|[#69 (line1)](https://github.com/maobaolong/LMCache/pull/69) before result and ownership optimizations|[cdf554b05c660520d4757add8fafd7e1e8a1cfed](https://github.com/maobaolong/LMCache/commit/cdf554b05c660520d4757add8fafd7e1e8a1cfed)|
|intermediate|[#69 (line1)](https://github.com/maobaolong/LMCache/pull/69) with hash reuse and victim filtering|[abc650072458327adc7a48c3b1585667366363e0](https://github.com/maobaolong/LMCache/commit/abc650072458327adc7a48c3b1585667366363e0)|
|dense|[#69 (line1)](https://github.com/maobaolong/LMCache/pull/69) with the dense layout cache|[e798a79e9e341a1906d3d566d0b09e8f2efcbb04](https://github.com/maobaolong/LMCache/commit/e798a79e9e341a1906d3d566d0b09e8f2efcbb04)|
|x3|[#64 (line1)](https://github.com/maobaolong/LMCache/pull/64)|[d59ecc0f93c5c683e44ec96ceda588d5c16e49d5](https://github.com/maobaolong/LMCache/commit/d59ecc0f93c5c683e44ec96ceda588d5c16e49d5)|
|x4|[#65 (line1)](https://github.com/maobaolong/LMCache/pull/65)|[46c54a22627e2db907ccbf32221bee1ad88875ee](https://github.com/maobaolong/LMCache/commit/46c54a22627e2db907ccbf32221bee1ad88875ee)|
|x5|[#66 (line1)](https://github.com/maobaolong/LMCache/pull/66)|[2186e3593a1557cd62b26beb2a1e354339f51575](https://github.com/maobaolong/LMCache/commit/2186e3593a1557cd62b26beb2a1e354339f51575)|
|x6|[#67 (line1)](https://github.com/maobaolong/LMCache/pull/67)|[0b121d3b525f2f948070a96a0abe3a5818aa7131](https://github.com/maobaolong/LMCache/commit/0b121d3b525f2f948070a96a0abe3a5818aa7131)|
|x7|[#68 (line1)](https://github.com/maobaolong/LMCache/pull/68)|[9aa921b4655407b33bc360975d7bb1c87ff1234d](https://github.com/maobaolong/LMCache/commit/9aa921b4655407b33bc360975d7bb1c87ff1234d)|
|x8|[#69 (line1)](https://github.com/maobaolong/LMCache/pull/69)|[682a31f0aa13dbd5828067d81c6968f3f447d3f0](https://github.com/maobaolong/LMCache/commit/682a31f0aa13dbd5828067d81c6968f3f447d3f0)|

## Benchmark procedure

All runs use yotta-26 (two Intel Xeon Platinum 8460Y+ sockets), Linux x86-64, CPython 3.12.16 with GIL, CPU-only torch 2.11.0, Rust 1.100.0 and release builds. See [machine details](machine.txt), [Python package versions](installed.txt) and the [UTC run log](timeline.csv), which records load averages at both boundaries. Public, production and inline use CPUs 8–39 with memory on NUMA node 0. Packed and workers run separately on CPUs 56–71 with memory on node 1. Tests sharing a CPU set run sequentially. The host is shared, so CPU frequency, scheduling and memory bandwidth can vary. No GPU, inference engine, network service or real model is required.

1. **Public ObjectKey API.** Use seed 0, 1,000,000 resident objects of 64 bytes, 32-byte hashes and batches of 1,000. Prebuild input keys outside the clock. The fill timer covers reserve and finish. RSS is process peak resident memory after fill, including Python, torch and the driver. Measure 300 batches of reserve_write, finish_write, reserve_read, unsafe_read, finish_read, touch and real eviction. Include the explicit read recency update on both manager paths. Verify result lengths, codes and live buffers. Report median, p90, mean and p99. Count GC-tracked objects and time three explicit collections. The scaling loop also records generation-2 pauses.
2. **Scaling.** Time 1/2/4/8/16 threads for two seconds per point for disjoint and overlapping reads and writes. Disjoint readers use separate ranges of the upper half. Overlapping readers share 16 batches. Each read cycle counts three key operations per input. Writers reserve, finish and evict exactly the successful count. Write key-ops/s = (2 × attempts + commits) / elapsed seconds. Successful writes/s = commits / elapsed seconds. Overlapping writers may lose a race. Disjoint writes must all commit. Check occupancy before and after. Python and x-step3 use a Python LRU listener. x-step4 onward use native LRU and validate the byte delta under the existing manager lock.
3. **StorageManager.** Measure random and overlapping prefetch hits, storage read, finish, whole cycle and, where supported, a separate ordered read. Every sample validates result size and nonempty objects. Ordered reads also verify lock lifetime and addresses. Use the original noop-eviction configuration for this read-only path. Storage and controller switches retain their defaults. x-step3 and x-step4 lack the prefetch helper. Python and x-step5 lack the separate ordered-view method.
4. **Inline CPU copy.** Use the same prefetch path and the #61 (line1) copy-and-release operation. When the consumer lacks that helper, bind the included equivalent. Verify all cloned tensors against the expected payload. Report clone with finish and the complete cycle separately. This is a controlled copy comparison even where a backend could alias storage instead.
5. **Packed requests.** Include decode from chunk hashes, hit reservation, read, tensor views, finish and overall duration. x-step7 and x-step8 enable native eviction, controllers, storage and request keys. The Python control splits hashes and constructs ObjectKeys. Verify payload contents and zero outstanding prefetched bytes. All three production-style drivers use 300 samples for each pattern. These are in-process component measurements.
6. **Worker diagnostics.** Use 64,000 resident objects and 16 overlapping batches, five warmup sweeps, then two seconds per thread count. Each interval includes scheduling and waiting. The raw files retain per-thread cycles. Very short tests can give different maxima between otherwise identical builds.

[Constructor and import adaptation](scripts/adapt.py) generates the stage-specific drivers before timing. The [public driver](scripts/driver/runner/production_keys.py), [standalone manager driver](scripts/driver/runner/standalone.py) and [Python control](scripts/pycontrol/runner/production_keys.py) expose their respective setup and accounting. The Python control for public and worker tests uses the Python LRU listener. The other tests use the same driver with the Python configuration selected. The Rust backend lives in new modules, so the stock server CLI remains unchanged. Use a fixed private DRAM pool without lazy allocation, shared memory, huge pages or mlock. Optional private CPython 3.12 dictionary acceleration falls back on other interpreters. These measurements do not establish performance there.

## Recompute from stored data

From the repository root, use Python 3.12 with assertions enabled. Only the standard library is needed for analysis.

```bash
python3.12 scripts/report.py . .
python3.12 scripts/compare_pairs.py . .
python3.12 scripts/analysis.py . .
python3.12 scripts/overview.py .
python3.12 scripts/verify.py .
git diff --exit-code
```

The analyzer verifies SHA-256, run coverage, metric sets, workload parameters and operation accounting before regenerating the tables. The raw files preserve all driver outputs, including per-worker counts. The workload driver summarizes 300 latency samples in memory and emits statistics. No individual call traces are implied.

## Collect fresh data

Use a Linux x86-64 machine with the same CPU and memory topology for comparable numbers. Allow NUMA memory binding. Install Bash, Git, curl, tar, gzip, xz-utils, build-essential, pkg-config, libssl-dev, numactl, util-linux and CA certificates. The scripts download uv, Python, Rust and Python dependencies into a new directory. Choose a path without spaces. For a different topology adjust the bindings in the runner and Linux test scripts and record the change.

```bash
git clone https://github.com/maobaolong/lmcache-rust-core-test.git
cd lmcache-rust-core-test
bash scripts/replay.sh "$PWD/../rust-l1-run"
```

[Replay](scripts/replay.sh) builds each exact revision, runs the Linux contract selection for x-step8 and the CPU checks for every stage and replays the [run plan](scripts/runs.tsv) in two phases. The tab-separated columns are phase, NUMA node, repeat ID, implementation and suite. Repeat IDs are labels, so gaps are intentional. Each node runs in recorded order. The first phase measures controls and x-step8 including the initial revision. The second measures earlier steps. Build time, pauses for analysis and unrelated profiling are excluded from the replay schedule. Results are written to `rust-l1-run/evidence` and `rust-l1-run/results`. To regenerate reports that link to the stored archive, use the analyzer in the original clone with the fresh evidence directory as input. A fresh run will have different timings.

The diagnostic [allocation probe](scripts/lifetime.py) is run in its own process. Its interpreter counters are kept in the first folder. For a short overlapping read diagnostic from the build directory, use `source env.sh` and then `LANE=x8 PYTHONPATH="$PWD/x8" numactl --physcpubind=40-55 --membind=1 python sample_hot.py`. This smaller diagnostic and the optional GC profiler do not contribute to the formal tables.

The [prefetch diagnostic](scripts/prefetch-probe.sh) repeats the production driver once per build on CPUs 44–51 with local memory. Its [three raw outputs](01-x-step8/diagnostic/) stay separate from the formal CPU sets. The [Linux stage checks](scripts/check-stage.sh) can be repeated after the build and plugin setup with `for n in 3 4 5 6 7 8; do bash check-stage.sh "$n"; done` from the run directory.
