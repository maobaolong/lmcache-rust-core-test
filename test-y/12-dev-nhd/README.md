# Python direct GPU reads on Ali H200

[dev `e9227b516`](https://github.com/LMCache/LMCache/commit/e9227b516d0b7f7c9c0b0b55beba6a0bb3a36f51) → [Python PR `d585cc3b4`](https://github.com/maobaolong/LMCache/commit/d585cc3b4ec5c84ae44a37165e0a8b2497d3d7a1) · [Offline visual report (EN / 中文)](report.html) · [CLI results](metrics.md) · [Repeated hits](hits.md)

With contiguous blocks, **warm retrieve p50 fell 16.79–26.24%**. On repeated hits, GPU-ready p50 fell 15.34–21.33% and throughput rose 17.66–22.32%. All three sizes improved in all four paired rounds on these measures.

Random 4,096-token requests showed little change (retrieve p50 0.08% slower). The full CLI loop, including KV generation and checksum work, processed 0.28–0.81% fewer sequential pairs per second. Lookup tails also varied. At 4,096 sequential tokens, repeated-hit lookup p99 rose 10.58% and the four-sample CLI warm lookup maximum rose 25.49%.

Green favors the PR, red favors dev. Ratios are larger / smaller. Positive percentages mean lower latency or higher throughput. Wins count paired rounds.

|warm.retrieve p50 [ms ↓] · tokens and allocation|dev (B)|PR (A)|A vs B|A wins|
|---|---:|---:|---:|---:|
|256 · sequential|2.452|1.809|🟢 1.36× (+26.24%)|4/4|
|1,024 · sequential|5.033|3.943|🟢 1.28× (+21.66%)|4/4|
|4,096 · sequential|15.127|12.587|🟢 1.20× (+16.79%)|4/4|
|4,096 · random|15.092|15.104|🔴 1.00× (-0.08%)|1/4|

|GPU-ready p50 [ms ↓] · tokens and allocation|dev (B)|PR (A)|A vs B|A wins|
|---|---:|---:|---:|---:|
|256 · sequential|3.677|2.893|🟢 1.27× (+21.33%)|4/4|
|1,024 · sequential|6.212|5.121|🟢 1.21× (+17.57%)|4/4|
|4,096 · sequential|16.418|13.899|🟢 1.18× (+15.34%)|4/4|
|4,096 · random|16.634|16.581|🟢 1.00× (+0.32%)|3/4|

|Serial hit throughput [req/s ↑] · tokens and allocation|dev (B)|PR (A)|A vs B|A wins|
|---|---:|---:|---:|---:|
|256 · sequential|236.847|289.701|🟢 1.22× (+22.32%)|4/4|
|1,024 · sequential|145.718|173.953|🟢 1.19× (+19.38%)|4/4|
|4,096 · sequential|58.063|68.316|🟢 1.18× (+17.66%)|4/4|
|4,096 · random|57.317|57.370|🟢 1.00× (+0.09%)|2/4|

## Measurement boundaries

- One NVIDIA H200, one client, TP 1, CPUs 100–107. Python 3.12.3, PyTorch 2.14.0+cu130, CUDA toolkit 13.0.88, driver 580.105.08, gRPC 1.78.0. The client and LMCache Server ran as separate processes in one container, using loopback gRPC with aio, CUDA IPC and `lmcache_driven`. Both use the Python DRAM L1 (6 GB, LRU), the default token path and the same compiled CUDA extension.
- The workload uses synthetic Qwen3-8B-shaped BF16 KV tensors, 36 layers of [2, 1024, 16, 8, 128]. Each 256-token chunk holds 36 MiB. The three sizes move 36, 144 and 576 MiB respectively. There is no model inference, scheduling or token generation.
- Four rounds ran dev/PR, PR/dev, dev/PR, PR/dev. Each arm starts a fresh server. Both arms reverse the order of the four workloads in even rounds. Each workload uses distinct sequence IDs and a fresh client. Read [bench.py](bench.py) and [run.sh](run.sh) for the exact options.
- **Stock CLI** runs `lmcache bench server` via its Python entry point, with four cold/warm pairs per workload and arm in each round. The CLI fills deterministic KV, checks cold misses and stores, retries lookup until the warm key is visible, retrieves and compares the client KV checksums. The optional HTTP checksum is disabled. Each operation has 16 samples per arm per workload. The CLI's loop rate includes setup of each request and checksums. Its retrieve timer excludes these, lookup and end-session. The [device future](https://github.com/LMCache/LMCache/blob/e9227b516d0b7f7c9c0b0b55beba6a0bb3a36f51/lmcache/v1/transport/futures.py#L355-L405) waits for the GPU completion event.
- **Repeated hits** start a separate registered [ServerBenchClient](https://github.com/LMCache/LMCache/blob/e9227b516d0b7f7c9c0b0b55beba6a0bb3a36f51/lmcache/cli/commands/bench/server_bench/client.py) after the CLI timer stops. [hits.py](hits.py) reuses the final stored key and creates a new request ID per hit. The first ten hits warm up the client. Each of the next 100 must fully hit and successfully retrieve. GPU-ready starts before request creation and ends on retrieve completion. Serial throughput is the reciprocal of mean request time including release and END_SESSION. The hit loop omits KV generation, zeroing and checksums. Its 400 timed hits per arm and workload share one key per run. This isolates hot reads and cannot predict mixed-load serving throughput.
- **Path check** runs once outside timing. [probe.csv](probe.csv) shows input ID count, output ID count, physical block size and planned span in tokens. The three sequential requests used 1, 4 and 16 spans. Random allocation retained all 256 IDs. This hook runs only in the one-pair smoke test. The measured paths run without the probe.
- A setup attempt stopped before the first comparison because the added hit loop passed a keyword-only argument positionally. The complete matrix restarted after correcting the driver.
- **Environment check** covers 2026-12-17T06:00:28Z to 2026-12-17T06:11:44Z. See [GPU process checks](gpu-check.json). These samples cannot rule out short processes or contention for CPU, memory or I/O.

<details>
<summary>Reproduce the measurements or recompute all 204 comparison rows</summary>

Run the following from the root of a checkout of the test-y branch. Python 3.12 is sufficient for offline scoring.

```bash
cd test-y/12-dev-nhd
sha256sum -c SHA256SUMS
python3.12 score.py
```

[CLI samples](samples.jsonl) and [hit samples](hits.jsonl) are unrounded and include the individual checks or the ten hit warm-ups. [CLI CSV](metrics.csv) and [hit CSV](hits.csv) include each round. The scorer uses unrounded data and takes the median across four round-level statistics. The four-sample CLI tails are maxima. Use the repeated-hit distribution to inspect tail behavior.

To rerun on Linux, use an allocated H200 on a machine with CPUs 100–107 available, 32 GiB host memory, Docker with NVIDIA GPU support, Git, Bash, Python 3.12, and access to the [pinned container](runtime.sh) and Python packages. Use a clean directory to avoid overwriting the recorded results. Set OWNER to the verified account email and GPU_INDEX to the allocated physical GPU ordinal. Environment-specific reservation and isolation checks must be completed separately.

```bash
scratch=$(mktemp -d)
git init -q "$scratch/code"
export SOURCE="$scratch/code" CONTAINER="nhd-run-$$"
git -C "$SOURCE" fetch --depth=2 https://github.com/maobaolong/LMCache.git "$(cat prsha)"
mkdir "$scratch/run"
cp *.sh *.py base prsha "$scratch/run/"
cd "$scratch/run"
bash replay.sh
```

[replay.sh](replay.sh) builds CUDA once on dev and overlays only the three changed Python files into the PR copy. It checks the GPU mapping, runs both test modules (51 passed here), runs an untimed smoke check, then pauses for the pre-measurement process check. Compare the generated files in `full/` and check the GPU process window using `full/begin` and `full/end`. The recorded build used TORCH_CUDA_ARCH_LIST=9.0 and MAX_JOBS=1. Keep test plugins outside the timed Python path.

</details>
