# Matching the GPU completion point

[Results](README.md) · [Metrics](tables.md) · [Trial order](raw/servers.csv) · [Raw reads](raw/requests.jsonl.gz)

## What is measured

A real LMCache Server on one NVIDIA H200 serves full warm hits over loopback gRPC. A separate process uses the [#75 client](https://github.com/maobaolong/LMCache/blob/bac1199e7b969ba7e966398c68b2906c000c2d10/lmcache/v1/client/worker_transfer.py#L1725-L1794) with actual paged CUDA tensors. No model forward pass, scheduler, TTFT or token generation is timed.

- [Qwen/Qwen3-8B config](https://huggingface.co/Qwen/Qwen3-8B/blob/b968826d9c46dd6066d109eabc6255188de91218/config.json), TP 1, 36 layers, 8 KV heads, head dimension 128, BF16, full attention. Use the vLLM FlashAttention NHD layout. Each layer has shape `[2, 1025, 16, 8, 128]` for K/V, physical blocks, tokens per block, KV heads and head dimension. Block zero is reserved. Each of four callers has an independent span of 256 blocks. Physical blocks are contiguous within each span.
- One token uses 2 × 36 × 8 × 128 × 2 = 147,456 bytes. One 256-token chunk uses 36 MiB. Requests contain 1, 4 or 16 chunks (256, 1,024 or 4,096 tokens and 36, 144 or 576 MiB). GPU values are seeded BF16 random tensors matching this geometry. No model weights are required. Every arm uses identical seeds, token sequences, slot geometry and cache contents.
- All arms run the same [revision](https://github.com/maobaolong/LMCache/commit/bac1199e7b969ba7e966398c68b2906c000c2d10) with one fresh Server per backend, input, round and transfer mode. A 2 GB preallocated DRAM L1 uses LRU without eviction pressure. **Python** selects the Python defaults. **#75 L1 only (line1)** selects the Rust pool. **#75 Full (line1)** also requests Rust eviction, storage controllers, StorageManager and native request keys. The [driver](driver.py) checks the selected components through the status endpoint, the transfer class on the client and the source paths of both compiled extensions. [Collection](collect.py) also checks the Server modules and gRPC transport.
- **Token IDs** use default logging subscribers and KV event settings. **Client hashes** use the same tokens hashed with BLAKE3 before timing, with `--disable-logging --kv-event-log-size 0` across all four arms. Metrics and gRPC metrics are disabled in both groups. Compare within an input group. Changing groups changes both input and observer settings.
- **E** = `engine_driven` with [inline pages](https://github.com/maobaolong/LMCache/blob/bac1199e7b969ba7e966398c68b2906c000c2d10/lmcache/v1/client/transfer_context/inline.py#L146-L174). The runtime selected [AsyncEngineDrivenTransferContext](https://github.com/maobaolong/LMCache/blob/bac1199e7b969ba7e966398c68b2906c000c2d10/lmcache/v1/client/async_engine_driven.py#L40-L51), which keeps retrieve synchronous. The client receives serialized KV, decodes it and runs [scatter, device synchronization and commit](https://github.com/maobaolong/LMCache/blob/bac1199e7b969ba7e966398c68b2906c000c2d10/lmcache/v1/client/worker_transfer.py#L1303-L1332). At most three 36 MiB chunks fit in each 128 MiB page. The three payloads therefore require 1, 2 and 6 inline pages. The worker logs also reported [temporary pinning and an extra device sync](https://github.com/maobaolong/LMCache/blob/bac1199e7b969ba7e966398c68b2906c000c2d10/lmcache/v1/platform/device_ops_helper.py#L65-L92).
- **L** = `lmcache_driven` with CUDA IPC. The Server imports the worker's buffers, [writes the GPU pages](https://github.com/maobaolong/LMCache/blob/bac1199e7b969ba7e966398c68b2906c000c2d10/lmcache/v1/multiprocess/modules/lmcache_driven_transfer.py#L1836-L1845) and returns a completion event. The [client future](https://github.com/maobaolong/LMCache/blob/bac1199e7b969ba7e966398c68b2906c000c2d10/lmcache/v1/transport/futures.py#L371-L409) imports and synchronizes it. The driver requires the event. A local CUDA sync alone would not wait for the Server process.

## Trial protocol

1. Confirm one visible H200. Register all layers, seed each size through the selected production store path, finish the session and poll for idle state. Clear the destination with NaNs before every read and synchronize. Prepare the key outside timing. Concurrent callers share the client and start together after warmup.
2. Capture monotonic timestamps immediately before LOOKUP, after WAIT_PREFETCH_STATUS, after successful retrieve and CUDA synchronization, and after END_SESSION. Require an exact token hit. Both clients call `torch.cuda.synchronize()` at the third boundary. It can also wait for other work in the same client at four callers.
3. After timing, compare every K/V element on all 36 layers with its reference. Drain active sessions, jobs, staging objects and locks after each cell. A mismatch, missing event or incomplete hit aborts the run. Separate [path probes](probe.sh) do not contribute timings.
4. [Schedule](schedule.sh) four paired rounds. E then L in rounds 0 and 2, L then E in 1 and 3. Reverse the input order on odd rounds and vary backend order. No measured Servers overlap. Both processes inherit CPUs 100–107 on the GPU's NUMA node. The GPU was reserved exclusively. Host CPUs and memory bandwidth were shared.

|Callers|Warmups per caller and size|Scored per caller and round at 256 / 1,024 / 4,096 tokens|Total per arm and size|
|---|---|---|---|
|1|2|16 / 8 / 4|64 / 32 / 16|
|4|1|5 / 3 / 2|80 / 48 / 32|

The L1-only diagnostic uses one caller. Each full comparison reuses its matching Python control. Summaries use the median of the four round medians for p50 and the pooled nearest rank for p95/p99. Max is the largest observation. With these sample sizes p99 equals max. Treat tails as observations rather than stable estimates of rare events.

- **GPU ready** covers start through the third timestamp. **Lookup** includes prefetch wait. **Retrieve + sync** spans the second to third timestamps, including RPC, dispatch, transfer and synchronization. **Complete** includes END_SESSION. Each interval is computed per request before aggregating. The transfer interval is not a pure DMA measurement.
- **Throughput** uses the median of the round rates from first start to last session completion, including intervening checks, key construction and buffer resets. **Payload rate** multiplies reads/s by useful request GiB. Neither is raw link bandwidth.
- As in [#54](https://github.com/maobaolong/LMCache/issues/54), A vs B shows max(A,B) / min(A,B) before rounding. 🟢 means A wins, 🔴 B wins and ⚪ a tie. Positive percentages favor A. Latency ↓ uses 100 × (B − A) / B. Throughput ↑ uses 100 × (A − B) / B. L vs E always uses E as the denominator.

## Reproduction

For an offline recalculation, run `python3.12 report.py` followed by `python3.12 stability.py` here with assertions enabled. It uses only the standard library. For a new run, use Linux x86-64, Docker with NVIDIA Container Toolkit, an H200 with CUDA 13 support, a matching CPU topology, 32 GiB host memory headroom, Rust distribution access, Git, curl, tar, Python, GitHub, PyPI, crates.io and access to the [pinned image](runtime.sh). The [setup](prepare.sh) downloads just the model configuration, or accepts its absolute path through `MODEL_CONFIG`. The recorded run used a cached configuration and streamed the same Git archive.

Run the following in this directory. Set `GPU_INDEX` to the one assigned physical index, `OWNER` to the verified account email and `CONTAINER` to a unique name. Use an exclusive performance reservation on shared hardware. Keep the container lifetime within that window and verify visibility and isolation before running. The [build](build.sh) uses CUDA architecture 9.0 and release Rust. The driver requires container ordinal 0 to map to the assigned GPU.

```bash
set -euo pipefail
run_dir="$HOME/lmcache-gpu-pair"
bash prepare.sh "$run_dir"
cd "$run_dir"
bash runtime.sh
docker exec "$CONTAINER" bash build.sh
docker exec "$CONTAINER" bash smoke.sh pre hash full LE
docker exec "$CONTAINER" bash probe.sh
# Verify GPU isolation immediately before the first measured pair.
docker exec "$CONTAINER" bash -c 'bash schedule.sh >timeline'
docker exec "$CONTAINER" python collect.py
docker exec "$CONTAINER" python report.py
docker exec "$CONTAINER" python stability.py
docker stop "$CONTAINER"
# Verify the full measurement window and release the reservation.
```

Keep the same [environment](env.sh), CPU affinity and model configuration for all arms. The [raw data](raw/) include trial order, monotonic timestamps, configuration checks and path counters. Driver stderr and Server logs stay in the new working directory.
