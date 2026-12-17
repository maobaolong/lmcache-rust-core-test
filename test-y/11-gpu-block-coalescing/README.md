# Matched GPU block coalescing · #79 (line1) vs Python

> **Historical head `7ae8262e4`.** [The new #79 (line1) run](../14-native-token-abde/) uses `12eb53d3a` with C reverted and all three backends on the same #75 copy plan.

[All 108 metrics](combined.md) · [Unrounded CSV](combined-metrics.csv) · [Eight paired rounds](combined-rounds.csv) · [Reproduce](#reproduce) · [Issue #77](https://github.com/maobaolong/LMCache/issues/77)

**With coalescing on for both, #79 (line1) won 94/108 metrics against Python.** GPU-ready p50 improved on four of six workloads. Throughput rose 2.38–15.81% on all six. The [earlier 108/108 result](../10-native-token/) compared different copy plans. Use the matched comparison here to evaluate the backend change.

At four callers and 1,024 tokens, Python alone went from 15.337 to 8.845 ms with coalescing (42.33% lower p50). #79 (line1) took 8.921 ms with the same plan, 0.85% slower than Python. At four callers and 4,096 tokens it was 0.28% slower. Both differences had the same direction in each four-round run. The worst regression was 31.77% higher retrieve + sync p95 at one caller and 256 tokens.

|Callers|Tokens|Python off|#79 (line1) off|Python on|#79 (line1) on|#79 (line1) on vs Python on|Python on vs Python off|#79 (line1) on vs Python off|Wins|
|---|---|---|---|---|---|---|---|---|---|
|1|256|3.644|3.191|2.830|2.409|🟢 1.17× (+14.87%)|🟢 1.29× (+22.34%)|🟢 1.51× (+33.89%)|8/8|
|1|1024|6.131|5.547|5.030|4.557|🟢 1.10× (+9.40%)|🟢 1.22× (+17.95%)|🟢 1.35× (+25.66%)|8/8|
|1|4096|16.238|15.320|13.745|13.040|🟢 1.05× (+5.12%)|🟢 1.18× (+15.36%)|🟢 1.25× (+19.69%)|8/8|
|4|256|7.607|5.948|6.513|4.943|🟢 1.32× (+24.10%)|🟢 1.17× (+14.38%)|🟢 1.54× (+35.01%)|8/8|
|4|1024|15.337|14.045|8.845|8.921|🔴 1.01× (-0.85%)|🟢 1.73× (+42.33%)|🟢 1.72× (+41.84%)|3/8|
|4|4096|51.639|50.868|41.128|41.243|🔴 1.003× (-0.28%)|🟢 1.26× (+20.36%)|🟢 1.25× (+20.13%)|2/8|

**GPU-ready p50 in ms ↓.** In A vs B the factor is max(A, B) / min(A, B). 🟢 A wins, 🔴 B wins, ⚪ tie. Latency savings use (B − A) / B and rate gains use (A − B) / B. Positive favors A. Wins count paired rounds with lower GPU-ready p50 for #79 (line1) on vs Python on. Lookup p50 won 48/48 paired rounds, GPU-ready p50 won 37/48 and throughput won 47/48. P99 can equal max and payload rate scales throughput. The 108 rows include correlated measures.

|Run|#79 (line1) on vs Python on|Summary data|Timestamps and order|
|---|---|---|---|
|[Rounds 1–4](paired.md)|88/108|[Metrics](paired-metrics.csv) · [Rounds](paired-rounds.csv)|[Requests](raw/paired/requests.jsonl.gz) · [Servers](raw/paired/servers.csv)|
|[Rounds 5–8](confirm.md)|95/108|[Metrics](confirm-metrics.csv) · [Rounds](confirm-rounds.csv)|[Requests](raw/confirm/requests.jsonl.gz) · [Servers](raw/confirm/servers.csv)|
|[All eight](combined.md)|94/108|[Metrics](combined-metrics.csv) · [Rounds](combined-rounds.csv)|2,176 timed reads, 32 fresh Servers|

## Setup

Ali H200, CPUs 100–107, physical GPU 7 mapped to CUDA ordinal 0. [GPU Desk](checks.json) reported clean coverage of both windows. Process sampling does not guarantee host isolation. [Separate probes](paths.json) verified that each enabled backend reduced 3,360 block IDs to 210 contiguous spans, with identical KV checks in both modes. Span counts describe the copy plan, not the number of CUDA calls.

All four variants use [#79 at 7ae8262e4](https://github.com/maobaolong/LMCache/commit/7ae8262e4af88ed735acc229c971981a3e7b1fca). A temporary copy of direct_copy.py per setting makes the same coalescing rule apply to both backends. No committed LMCache sources are changed. The [local driver](driver.py) matches the [original driver](https://github.com/maobaolong/lmcache-rust-core-test/blob/be4f8c95eebd6c4f50e8a83c39fcab802ef30ba6/test-y/10-native-token/driver.py). The target is default token IDs with lmcache_driven, one client process and a separate LMCache Server, loopback aio gRPC. Python defaults are compared with the Rust DRAM pool, eviction, controllers, StorageManager and native request handling. The result includes those implementation differences and cannot isolate the Rust language.

| Variant | Server | NHD coalescing |
|---|---|---|
|P0|Python|off|
|P1|Python|on|
|R0|#79 (line1)|off|
|R1|#79 (line1)|on|

The primary comparison is R1 vs P1. P1 vs P0 measures how much Python gains from coalescing. R1 vs P0 is the original asymmetric comparison. See [variants.sh](variants.sh) for the only source differences. Both on variants still check for H2D, exact NHD layout, no skipped prefix, dense block stride and complete in-bounds contiguous runs. Tests are full hits in a 2 GB LRU pool with identical KV seeds and contiguous GPU pages. Real Qwen3-8B TP1 [config](https://huggingface.co/Qwen/Qwen3-8B/blob/b968826d9c46dd6066d109eabc6255188de91218/config.json), random BF16 tensor values, 36 layers, 8 KV heads, head dimension 128, 16-token blocks, 256-token chunks. No inference, TTFT, misses or fragmented layouts. The client waits on the Server completion event and synchronizes its GPU before verifying every K/V element. Paths are probed separately from timed data.

Each four-round block places each variant in each order position once and balances immediate predecessors. Concurrent callers share a client with distinct destinations. At 256 / 1024 / 4096 tokens, the single caller warms up twice and runs 16 / 8 / 4 iterations. Four callers each warm up once and run 5 / 3 / 2 iterations. GPU ready starts before lookup and ends after the retrieve completion event and client CUDA fence. Complete adds END_SESSION. Throughput uses the full round span including checks and buffer resets between requests. The median of round medians is reported for p50, the median of round rates for throughput. P95 and p99 are pooled nearest-rank statistics and may equal max. Run analysis.py for each named group in raw/ with Python 3.12, then run it with combined to pool both groups. CSV results use unrounded inputs. Every row has all four variant values and signed savings or rate gains against the indicated baseline.

## Reproduce

Recompute from the archived timestamps in this directory using Python 3.12 with assertions enabled. No GPU or external package is needed for rescoring.

```bash
for group in paired confirm combined; do python3.12 analysis.py "$group"; done
sha256sum -c SHA256SUMS
```

<details>
<summary>Run the GPU benchmark again</summary>

Use a Linux x86-64 H200 host with CPUs 100–107, Docker with NVIDIA Container Toolkit, CUDA 13-compatible driver, 32 GiB host memory, Bash, Git, curl, tar and access to GitHub, the pinned image, Rust distribution servers, PyPI and crates.io. Reserve one exclusive GPU and check isolation per site policy. Set GPU_INDEX, OWNER and CONTAINER in the shell to the allocated physical index, verified email and a unique name. Check assigned GPU and CPU topology before launch. The container exits after LIMIT_SECONDS. Stay within the reservation.

```bash
set -euo pipefail
export GPU_INDEX OWNER CONTAINER LIMIT_SECONDS=1160
dest="$HOME/kv-compare-$(date +%s)"
bash prepare.sh "$dest"
cd "$dest"
bash runtime.sh
docker exec "$CONTAINER" bash build.sh >build.log 2>&1
docker exec "$CONTAINER" bash launch.sh
# Inspect the four route logs. Check GPU isolation before and after each group.
for group in paired confirm;do
  docker exec "$CONTAINER" bash schedule.sh "$group" >"$group.log"
  docker exec "$CONTAINER" python collect.py "$group"
  docker exec "$CONTAINER" python analysis.py "$group"
done
docker exec "$CONTAINER" python analysis.py combined
docker stop "$CONTAINER"
# Release the GPU reservation.
```

</details>
