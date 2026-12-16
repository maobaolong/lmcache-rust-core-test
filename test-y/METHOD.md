# Y series · CPU protocol and reproduction

[Issue #54](https://github.com/maobaolong/LMCache/issues/54) tracks the drafts. These two rounds separate **where the changes land in the stack** from **how the integration is structured**. Both compare with fresh runs of [x-step8 (line1)](https://github.com/maobaolong/LMCache/pull/69) at 682a31f0aa13dbd5828067d81c6968f3f447d3f0. The archive column reuses that revision's [earlier results](../01-x-step8/raw/) only as context. The previous run window and y-step7 vs y-step8 span different host conditions.

## Revisions and functional checks

The parent is [Step 2](https://github.com/LMCache/LMCache/pull/7387) at [80ba14ac1](https://github.com/maobaolong/LMCache/commit/80ba14ac118f5303c10dfba9d68e6df9454bcd19). Successive PRs each target the preceding branch. Counts are separate Linux selections and overlap. Click through for skips.

|Stage|Initial revision|Final revision|Change under review|Initial CPU passed / skipped|Final CPU passed / skipped|
|---|---|---|---|---|---|
|[y-step3 (line1)](https://github.com/maobaolong/LMCache/pull/70)|[6b33e8033](https://github.com/maobaolong/LMCache/commit/6b33e8033be3277a6fe0c8a933ae055d612fabd9)|[805671121](https://github.com/maobaolong/LMCache/commit/8056711217d936e2f26611038da00361db50f510)|Leases, hash reuse, reader handoff, dense views, opt-in config and factory|[155 / 1](test3.txt)|[156 / 1](y3w.txt)|
|[y-step4 (line1)](https://github.com/maobaolong/LMCache/pull/71)|[f2d040542](https://github.com/maobaolong/LMCache/commit/f2d04054220cbd4fabac6241edfc8d47c144de17)|[77f8a7e1b](https://github.com/maobaolong/LMCache/commit/77f8a7e1b92d46d871de56620cb8aa1f0a62dc4c)|Native LRU, event queue and conditional victim reporting|[349 / 3](test4.txt)|[350 / 3](y4w.txt)|
|[y-step5 (line1)](https://github.com/maobaolong/LMCache/pull/72)|[0f5087233](https://github.com/maobaolong/LMCache/commit/0f50872337a07fb97008c9821bbf8737f72c4548)|[3e971c217](https://github.com/maobaolong/LMCache/commit/3e971c2176eec8ddf5cf16b8d8ece91b32960dfd)|Controllers and resident-slot prefetch accounting|[393 / 3](test5.txt)|[394 / 3](y5w.txt)|
|[y-step6 (line1)](https://github.com/maobaolong/LMCache/pull/73)|[660273283](https://github.com/maobaolong/LMCache/commit/6602732837300951a2c602c20b81134e01907bcc)|[a73a1ec1c](https://github.com/maobaolong/LMCache/commit/a73a1ec1c5841a35728499b21c18743cb613f266)|Placement, grouping and ordered views|[433 / 4](test6.txt)|[434 / 4](y6w.txt)|
|[y-step7 (line1)](https://github.com/maobaolong/LMCache/pull/74)|[75061fcc8](https://github.com/maobaolong/LMCache/commit/75061fcc83023a2263654c99b40c8f794703add3)|[fb38501c1](https://github.com/maobaolong/LMCache/commit/fb38501c1b49f8ed8ed80b4db60f1eac89de2467)|Packed requests and callback ownership. End of round 1.|[688 / 9](test7.txt)|[689 / 9](y7w.txt)|
|[y-step8 (line1)](https://github.com/maobaolong/LMCache/pull/75)|[fcbc467a5](https://github.com/maobaolong/LMCache/commit/fcbc467a551df8fb5e496717e887af2b611bf056)|[25548267a](https://github.com/maobaolong/LMCache/commit/25548267a2c52e5828bab4959573d955290e0405)|Shared storage, controller and MP lifecycles, opt-in server. End of round 2.|[688 / 9](test8.txt)|[689 / 9](y8w.txt)|

Round 1a used the original y-step7 (line1) tree. After a [small diagnostic](diagnostic/) we added a distinct-key order check to y-step3 (line1), where the native hash plan belongs. The change was merged forward through each draft, keeping the original commits reachable. Round 1b measures the updated y-step7 (line1), and round 2 measures the updated y-step8 (line1). We did not time intermediate y-step3 through y-step6 or the superseded y-step8. The two acceptance decisions use the updated endpoints. The initial split keeps its own verdict, raw data and all negative results.

[Signatures and decorators](api.txt) cover all 144 public definitions and constructors in the six pre-existing runtime files that changed. The [static check](api.py) compares syntax, verifies sign-offs and ancestry, and checks the identical initial y-step7 and x-step8 tree `a60153becce3d5acb2dcf22b9e2a963e4bbde9e9`. The [native library hashes](extensions.sha256) cover the actual builds on this host. A static comparison alone cannot establish behavioral equivalence.

- [Stock checks](../scripts/check-stage.sh) include the Rust contract and grow with each step. The MP tests exercise packed gRPC lookup, wait/query, release, lifecycle and substituted device operations. The y-step8 module discovery initially failed twice because Pydantic was absent. Installing it in the test plugin directory resolved both cases. The [MP smoke test](server.py) also starts a separate y-step8 server on loopback and checks [gRPC readiness and shutdown](server.txt).
- The CPU stub skips three whole modules, and the stock count includes those skips. The [supplement](extra.py) allows these modules to import and restores the CPU stub before test execution. Two fixture pools otherwise use the same PID-based shared-memory name. Both [x-step8](x8-default-names.txt) and [y-step8](y8-default-names.txt) had three teardown errors on the original default. With a unique shared-memory name per prefetch test pool, all 163 supplemental checks passed on both [x-step8](x8-extra.txt) and [y-step8](y8-extra.txt). This validates the ordinary Python controllers and storage manager. It does not change the product or the timed runs. To reproduce the failure, run `bash diagnose.sh` in the built directory.
- An independent [adapter check](adapter.py) runs twice per controller type with the Rust storage manager and DRAM L1. It attaches a mock L2, writes eight payloads, waits for store, removes the L1 entries, reloads and validates every value, releases locks, detaches the adapter and checks memory accounting. See [x-step8](x8-adapter.txt) and [y-step8](y8-adapter.txt). Repeats against the updated [y-step7](y7w-adapter.txt) and [y-step8](y8w-adapter.txt) also cover adapter lifecycle. The final y-step8 additionally has [supplemental tests](y8w-extra.txt) and a [server check](y8w-server.txt). Device DMA and vLLM remain unverified.

## Controls, protocol and decision rule

The shared [controls](controls/raw/) use [Python and #63 (line1)](https://github.com/maobaolong/LMCache/commit/d47b2954a48bd2110cf5c33a2cdd12fd6494f3c8) and [#59 (line2)](https://github.com/maobaolong/LMCache/commit/c517413cbec5e15ca7521ecb9dab6683748ec800). Python uses the original Python DRAM manager. #59 (line2) uses its manager. Neither is Rust Direct (line2). The same [workload source](https://github.com/maobaolong/LMCache/commit/e730c62423826aeb8bca8965af242e8ce2bb475a) supplies the generator and object size. The [original test method](../METHOD.md) describes the component boundaries. The [drivers](../scripts/driver/) are unchanged. The Y stages use the same [backend import substitutions](../scripts/adapt.py) as x-step8. [Driver hashes](drivers.sha256) include the shell dispatch update for Y.

On yotta-26, two Xeon Platinum 8460Y+ sockets, CPython 3.12.16 with GIL and GC, PyTorch 2.11.0+cpu, Rust 1.100.0 release. [Machine](machine.txt) · [packages](installed.txt) · [run order](runs.tsv) · [UTC timestamps and host loads](timeline.csv). The host is shared, without CPU, bandwidth or clock isolation. GPU visibility was disabled and the torch build has no CUDA. All timing is local CPU and DRAM. The server smoke and gRPC tests are separate from measurement.

- NUMA node 0, CPUs 8–39. Use 1,000,000 resident 64-byte objects, 32-byte hashes, 1,000 keys per batch and seed 0. Prepare ObjectKeys before timing. Fill, then time 300 batches of reserve_write, finish_write, reserve_read, unsafe_read, finish_read, touch and eviction. Report median, p90, mean and p99. Include actual eviction, key validation, memory and GC diagnostics. For 1/2/4/8/16 threads, measure two seconds per workload and thread count for overlapping and disjoint reads and writes. Read operations count three actions per key. Write key-ops/s counts twice the attempts plus successful commits divided by elapsed time. Successful writes/s counts commits only.
- On the same CPUs in separate processes, time 300 random and overlapping storage operations with noop eviction and the standard storage/controller switches. Measure reserve, read, finish, cycle and ordered read. Python lacks the dedicated ordered method. Also check inline CPU copy with release, including cloned payload equality.
- NUMA node 1, CPUs 56–71. Packed requests measure decode, reserve, read, tensor views, finish and cycle for 300 batches per pattern. Enable the native controller, storage and request switches for the paired endpoints. Validate payloads and released bytes. Worker diagnostics use 64,000 objects, 16 shared batches, five warmups and two seconds per thread count. The raw JSON preserves each worker's cycle count.
- Each NUMA lane completes its controls before starting its pairs. Three runs per control per suite except seven for workers. Trials 101 onward measure round 1a (y7), 201 onward measure round 1b (y7w) and 301 onward measure round 2 (y8w). Each trial starts a new process per suite. Odd trials run Y first, even trials run x-step8 first. The planned initial block uses seven pairs per suite, three for inline and fourteen for workers. An out-of-bound metric triggers investigation and, for suspected variability, additional complete blocks for the affected suite. Retain all measurements, including slow samples. [Run order](runs.tsv) records phase (0 for controls, 1 for 1a, 2 for 1b, 3 for round 2), NUMA node, trial, lane and suite. The second round starts only after the first passes.
- Use medians of per-run statistics, including p99s. Compute geometric means from those medians within each family. The paired deltas in pairs.csv are diagnostic. The gate uses the percentage change of medians on the same trial IDs. For ↑ report 🟢 +A/B or 🔴 −B/A with 100 × (A − B) / B. For ↓ report 🟢 +B/A or 🔴 −A/B with 100 × (B − A) / B. Equal values are neutral. A zero denominator or a missing measurement gets no ratio. Percentages use unrounded inputs.
- Require all 58 ObjectKey metrics to beat Python. Relative to the paired x-step8 (line1), each geometric mean of read, write, successful writes and batch latency may fall at most 3%. Each core metric (28 batch statistics, 20 operation rates, 10 successful write rates), 40 StorageManager timings, 16 inline timings and 48 packed timings may fall at most 10%. All 162 count independently, including tails. Report other indicators, including worker p99s, worst waits, RSS, fill, GC and switches separately. No inference, DMA or request-level serving throughput is implied.

## Reproduce

Use a clean checkout and Python 3.12 with assertions enabled. Recomputing from stored data needs only the standard library.

```bash
git clone --branch test-y https://github.com/maobaolong/lmcache-rust-core-test.git
cd lmcache-rust-core-test
python3.12 test-y/analyze.py
python3.12 test-y/blocks.py
python3.12 test-y/gc_windows.py
python3.12 test-y/index.py
python3.12 test-y/verify.py
git diff --exit-code -- test-y
```

To recheck the stack with Git, from that repository root run

```bash
check="$PWD/test-y/api.py"
git clone --filter=blob:none --no-checkout https://github.com/maobaolong/LMCache.git ../lmcache-y-source
(cd ../lmcache-y-source && python3.12 "$check")
```

For fresh measurements use Linux x86-64, matching topology, enough free RAM and permission to bind CPUs and NUMA memory. Install Bash, Git, curl, tar, gzip, xz-utils, build-essential, pkg-config, libssl-dev, numactl, util-linux and CA certificates. Provide a new work directory without spaces, outside the clone. The script downloads pinned sources, Python, uv, CPU torch and Rust, then runs the functional checks and the recorded per-node order.

```bash
bash test-y/replay.sh "$PWD/../y-replay"
```

The original run reused an existing toolchain and Python environment. The replay uses a fresh directory at the recorded versions. It writes evidence and results inside the work directory. A failed gate on an updated endpoint exits nonzero after writing the affected report. The initial experiment is always reported, including any failed checks. Analyze additional pairs only after appending complete trials to the evidence directory and regenerating the manifest with gather.py. The workload emits summary statistics for each run, so raw JSON does not include 300 individual latency samples.

The worker diagnostic sums voluntary thread context switches (ru_nvcsw) over the fixed interval. A switch count is a resource indicator and is not normalized by completed cycles. The min, max and total cycle counts are descriptive. Each raw workers.json also lists the completed cycles of each worker.
