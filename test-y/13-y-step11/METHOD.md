# Reproduction and interpretation

[Overview](README.md) · [All source revisions](versions.txt) · [GIL audit](AUDIT.md)

## Code and host

GPU Desk node `ali-h200-26` (OS hostname `ali-us-h200-03`), device 3, dual Xeon Platinum 8480C, Linux x86-64. The CPU study uses CPython 3.12.16 with CPU Torch. The GPU Server uses CPython 3.12.3, Torch 2.14.0+cu130, Rust 1.100.0, one H200 and the pinned image in [runtime.sh](runtime.sh). See [CPU inventory](raw/machine.txt), [CPU packages](raw/installed.txt), [GPU environment](raw/environment.txt) and [isolation evidence](raw/isolation.json). Both interpreters have the GIL. All builds use the release profile and checked-in lockfile. The Server uses the same CUDA sources across stages. Each stage builds its own Rust extension.

|Label|Cumulative change|
|---|---|
|[#78](https://github.com/maobaolong/LMCache/commit/697c019bce86285b6c97e66c2ecaff618097a2fd)|y-step10, full Rust configuration|
|[Select](https://github.com/maobaolong/LMCache/commit/a8feab78bee4ea5b22434e229e657ccf83cf49ad)|Integer extraction fast path|
|[Scans](https://github.com/maobaolong/LMCache/commit/adfe41e8868fd0309ee9aa8fbc04da9498374cbb)|Detach for immutable comparisons and duplicate scans from 128 keys|
|[Locks](https://github.com/maobaolong/LMCache/commit/2cb0803a77db30513c91f9fb90f7f0e5d2610e97)|Eviction probes, contention-aware controller and accounting locks, budget retirement|
|[Index](https://github.com/maobaolong/LMCache/commit/1aaa05b6ad134f2dd1026b0f6e93dc762db7d34e)|Detach cached index work from 128 keys|
|[#80](https://github.com/maobaolong/LMCache/commit/fc291f1744bc6ce5137159d40597bc608c83093d)|Final tuning. Use 512 keys and keep uncontended short eviction probes attached|
|Python|Original Python L1, controllers, eviction and StorageManager selected on the same #78 tree for GPU measurements|

Each implementation column is a measured value. A is the left implementation named in a comparison heading and B is the reference to its right. For higher-is-better metrics, gains are 100 × (A − B)/B. For lower-is-better metrics, gains are 100 × (B − A)/B. The signed ratio uses the greater value divided by the smaller. Green plus favors A. Red minus indicates a loss. White denotes ties and dashes mark descriptive or undefined comparisons. Ratios and percentages are calculated before display rounding.

## Manager study

The [existing harness](../../scripts/) loads the original driver pinned by [src.sha](../../scripts/src.sha). The replay updates the packed import in a temporary copy. It retains the one-million-object workload, 1,000 keys per batch, read and write scaling from 1 through 16 workers, disjoint and overlapping keys, eviction, successful commits, GC, RSS, context switches, production reads, inline copy and packed cycles. The same [parser](../../scripts/metrics.py) validates checksums, shape and units. [Scoring](score.py) keeps the 58 core ObjectKey, 40 StorageManager, 16 inline and 48 packed metrics. Other diagnostics remain visible. The reference is #78 measured here. There is no mixed-host Python or line2 gate.

- Round 1 runs every stage. Public, production and inline use cores 8–39 with node 0 memory. Packed and worker diagnostics use cores 56–71 with node 1 memory.
- Rounds 2–3 repeat public on #78, Index and #80. Each intermediate public result and each worker diagnostic has one run. The public workload has no direct Server STORE call.
- Extra production rounds 2–7 run on 44–51, packed rounds 2–5 on 72–79 and inline rounds 2–5 on 88–95. The order rotates across the initial five revisions. The final tuning followed the contention finding. Additional alternating #80 and #78 pairs use rounds 11–16 for production and 11–14 for inline and 11–18 for packed. Packed rounds 15–18 were added after seeing variable reserve costs and p99s. They reverse the starting order. All controls are retained. The combined tables take medians of all available runs per stage and metric. The matched tables isolate the final alternating pairs. Core placement, host load and sample counts differ between blocks. See the [actual timeline](raw/timeline).
- The [first and combined gates](gates.md) are descriptive. A stage passes when all four geometric means are within 3% of #78 or faster and no gated metric loses over 10%. A p99 is a per-run statistic. A larger loss is reported even when the median improves. A single short trial is weak evidence of causation.
- [Contract test selection](../03-server/stage.sh) and [shared-state probe](cpu/parity.py) use separate processes. See [#78](raw/base-tests.txt), [Select](raw/select-tests.txt), [Scans](raw/scan-tests.txt), [Locks](raw/locks-tests.txt), [Index](raw/index-tests.txt) and [#80](raw/tuned-tests.txt). The parity probe compares runtime signatures, hits the cutoff from both sides and concurrently exercises key views, lease validity, a shared L1, queue and budget. Compare [base](raw/base-parity.txt) and [final](raw/tuned-parity.txt).

## Server study

The [driver](driver.py) extends the [previous GPU driver](../10-native-token/driver.py) with cold writes and full round-trip verification. It launches an actual LMCache Server through the CLI with aio gRPC on loopback, checks live implementation status and uses CPUs 80–87. One rank, 36 layers, 8 KV heads, head width 128, K and V, BF16 NHD blocks of 16 tokens. Qwen3-8B dimensions come from the pinned configuration in [prepare.sh](prepare.sh). Random data represents KV pages. No model weights, inference, generation or TTFT are involved.

- **main** uses LMCache-driven CUDA IPC, 256 tokens per chunk and 1, 4 or 16 chunks. The 4 GiB pool fits four independent 576 MiB writes. Payloads are 36, 144 and 576 MiB per request. **extra** contains the #80 addition after tuning. Both token IDs and precomputed hashes are measured. Hash mode disables KV logging and subscribers as in the previous driver. Token mode retains those defaults. Both disable metrics. The difference between modes includes subscriber configuration.
- **wide** stresses 128 and 512 chunks at 16 tokens per chunk. The 8 GiB L1 holds four independent 1,152 MiB requests. This separate, hash-only configuration exercises the threshold. It changes both granularity and payload size. Compare only matched rows.
- **engine** uses engine-driven inline transfers with token IDs and the original 256-token chunks. The client receives inline data, stages and scatters it into paged GPU buffers. This high-volume supplementary GPU study uses one pass each for #78, #80 and Python. GPU reads and writes for all intermediate revisions use LMCache-driven transfer. Engine-driven GPU samples include temporary host pinning and extra synchronization, as confirmed by the client warning. Keep this data separate from the original [CPU RPC study](rpc.md), which runs every stage with the [original driver](../03-server/rpc.py). CPU RPC uses 4, 128 and 512 chunks of eight tokens, two layers, 16 hidden units and FP32, with CPU cores 44–51. Three fresh processes per version each run eight warmups and 55 timed hits. LOOKUP includes the prefetch wait, and complete includes retrieve, decode, commit and session cleanup. This CPU timing excludes its seed write. Each measured transfer is verified.
- The LMCache-driven cases run two processes per implementation and input. Stage order reverses for the second pass. The original main block finished before the tuned runs. These are successive measurements subject to drift. There are 1 and 4 concurrent callers. Warm read repetitions per worker are 16/8/4 and 5/3/2 respectively, after 2 or 1 warmups. Cold write repetitions are 10/6/4 and 5/3/2 after one warmup. Wide read counts are 8/4 and 3/2, writes 6/4 and 3/2.
- Reads include LOOKUP and WAIT_PREFETCH_STATUS followed by RETRIEVE through completion and device synchronization. Writes start immediately before submit_store with the input already on device. They include submission, response and the completion fence. A write returns a device event in CUDA IPC mode. **GPU ready** ends at the client CUDA fence. **Complete** adds END_SESSION. Background callback drain and checking fresh visibility happen outside that interval. GPU-ready time alone does not promise immediate visibility to another request.
- For writes the driver clears L1 before each wave, varies each prefix and one payload marker per caller, drains sessions and reservations, overwrites destinations with NaNs and issues fresh full-hit reads. It checks the marker and compares every remaining element to its reference. A stale hit or skipped copy fails the run. Multiple callers can share a synchronization fence.
- The p50 is the median of round medians. The p95, p99 and maximum use pooled observations, with nearest-rank percentiles. Several small samples make the p99 equal to the maximum. The read rate uses the wall span from first start through last END_SESSION, including intervening verification and preparation. The write rate divides requests by the sum of concurrent wave spans through END_SESSION, excluding between-wave clear and verification. Payload rate uses logical KV size. Neither rate is raw PCIe bandwidth. The tables include every subinterval, so counts of wins or losses include correlated metrics.
- Each [raw](raw/) GPU row holds per-worker nanosecond timestamps in order. Read points are start, lookup done, synchronized retrieval and session end. Write points are start, submitted, synchronized store and session end. Separate smoke and route probes are excluded. The scheduling scripts do not install a profiler during scored runs. The [tail study](tail.md) is an independent ABBA repeat of one anomalous submission interval, 128 writes per launch. [follow.py](follow.py) restricts the loop to one chunk and one writer without resizing the original KV allocation.

## Replay

Use a Linux x86-64 dual-NUMA host with matching CPU topology, Git, GNU coreutils, curl, gcc/g++, numactl, Python 3.12, Docker and NVIDIA Container Toolkit. Provide a compatible H200 driver and access to the pinned image, GitHub, package indexes and Rust toolchain downloads. Use a fresh path on a filesystem with ample space. Follow the host's reservation policy. Reserve one exclusive H200 for measured GPU runs, allow 24 GiB VRAM and 32 GiB host RAM for that job. Build and run CPU work separately if there is insufficient additional host memory. No GPU is required to compile the SM90 extension.

```bash
git clone -b test-y https://github.com/maobaolong/lmcache-rust-core-test.git
cd lmcache-rust-core-test/test-y/13-y-step11
here=$PWD
run="$HOME/y11-$(date +%s)"
bash prepare.sh "$run"
cd "$run"
export OWNER="${OWNER:?set your verified reservation email}"
bash build-gpu.sh
bash cpu/replay.sh
```

For the GPU stage, set GPU_INDEX to the physical device assigned by the scheduler. The container verifies the UUID and uses logical ordinal 0. Measure only within a valid reservation. Check isolation before and after each block. Extend before expiry if needed. The original CPU and GPU runs overlapped on separate CPU sets. The replay above schedules CPU work first, so timing and host interference will differ.

```bash
set -euo pipefail
export GPU_INDEX="${GPU_INDEX:?set the reserved GPU index}" CONTAINER="y11-$(date +%s)"
export LIMIT_SECONDS=1800
bash runtime.sh
trap 'docker stop "$CONTAINER" >/dev/null || true' EXIT
docker exec "$CONTAINER" bash environment.sh >environment.txt
docker exec "$CONTAINER" bash schedule.sh smoke 0-base-hash-L
docker exec "$CONTAINER" bash -c 'bash schedule.sh main $(python plan.py)'
for suite in extra wide; do
    docker exec "$CONTAINER" bash -c 'bash schedule.sh "$1" $(python more.py "$1")' _ "$suite"
done
docker exec "$CONTAINER" bash schedule.sh engine 1-base-token-E
docker exec "$CONTAINER" bash schedule.sh reference 1-tuned-token-E 1-python-token-E
docker exec "$CONTAINER" bash schedule.sh route 0-tuned-hash-L 0-tuned-token-L
docker exec "$CONTAINER" bash schedule.sh tail 1-base-token-L 1-tuned-token-L 2-tuned-token-L 2-base-token-L
bash collect.sh "$run/results"
```

To rescore the published data, run the following in the report directory. To score a replay, use a fresh copy of that directory with the identical parent scripts and point its raw directory to the collected results. GPU Desk metadata is collected separately. The scorer does not create isolation attestations.

```bash
sha256sum -c SHA256SUMS
python3.12 score.py
python3.12 tail.py
python3.12 engine.py
python3.12 verify.py
```

## Exclusions and checks

The dedicated [hash route probe](raw/route/0-tuned-hash-L/counts.json) counted 33 select calls and 33 native reservations and completions on the Server. The [token probe](raw/route/0-tuned-token-L/counts.json) saw none of these calls. It reports only nonzero counts. The probes trace method names, so their timings are excluded. A first supplementary inline GPU run on #80 overlapped this unscored instrumentation and was stopped before completion. The GPU comparison uses a fresh, separate run. The first attempt at the extra write-tail test generated an integer marker of 257, which BF16 cannot represent exactly. The single-writer repeat now uses 1–129, verifies each payload and excludes the aborted attempt. No scored main or wide run used markers outside the exact range.

All GPU runs were made under one exclusive GPU Desk reservation. Only the reserved device was exposed in the container. The first preflight had insufficient history for a coverage verdict and showed no foreign or unknown processes. A direct process check was empty. The complete measurement windows and any shorter windows with insufficient coverage are preserved separately. The final post-release check from 06:52:22 to 07:16:39 UTC on December 17, 2026 was clean with 100% sampling coverage and no foreign or unknown processes. GPU process sampling does not establish CPU, network or memory isolation.
