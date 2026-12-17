# Native token reads on one H200

The [driver](driver.py) differs from the [original #79 driver](../10-native-token/driver.py) only in its CPU affinity assertion. All three arms use the #75 GPU copy plan. The comparison targets a real LMCache Server in `lmcache_driven` mode with token IDs and CUDA IPC. The Server selects the Rust request context only in that mode. The separate `engine_driven` inline arm in the final run measures an unchanged control. Each control has its own matched Python measurements. [#54](https://github.com/maobaolong/LMCache/issues/54) defines the reporting convention.

## Workload and timing

- One Ali H200 on ali-h200-24, physical device 1 mapped to ordinal 0, CPUs 44–51 on its local NUMA node. All arms were rerun together. The previous GPU was reserved, so this run uses a different host and CPU set. [Image and limits](runtime.sh), [environment](raw/environment.txt) and [GPU Desk windows](raw/isolation.json). GPU process sampling cannot guarantee isolation from short processes or shared CPU, memory or network activity.
- Qwen/Qwen3-8B [configuration](https://huggingface.co/Qwen/Qwen3-8B/blob/b968826d9c46dd6066d109eabc6255188de91218/config.json), TP 1, 36 BF16 layers, K and V each with 8 heads of width 128, 16-token NHD blocks, 256-token chunks. Seeded random KV tensors match the model layout and byte volume. No model inference, network between hosts, TTFT, eviction pressure or miss performance is measured.
- Use a new Server and loopback aio gRPC for each variant and round. Preallocated 2 GB DRAM, LRU, metrics and gRPC metrics disabled. Python uses the unmodified #75 defaults for storage. The other variants use Rust DRAM, eviction, controllers, StorageManager and native request keys. Token requests retain the default KV event log and logging subscriptions. Client-hash controls separately precompute BLAKE3 and disable logging and the KV event log for every backend.
- At 256, 1,024 and 4,096 tokens, each hit transfers 36, 144 and 576 MiB respectively. Seed with STORE and drain. Clear paged destinations to NaN and synchronize before each request. Build the key outside timing. One caller warms up twice and records 16/8/4 requests. Four concurrent callers share a client and use distinct destinations. Each warms up once and records 5/3/2 requests. After synchronization and END_SESSION, compare every K/V element against its source. Wait for idle sessions, staging, locks and jobs between cells.
- Capture four timestamps per hit. **Lookup** covers LOOKUP and WAIT_PREFETCH_STATUS. **Retrieve + sync** starts immediately after the wait, includes RPC, copy, completion and the client CUDA fence. CUDA IPC waits for the Server completion event. Inline includes receive, staging and scatter. At four callers a device fence can include other work. **GPU ready** spans both intervals. **Complete** also includes END_SESSION. Medians of intervals need not sum to the median total.
- Alternate forward and reverse variant order for four rounds. The final token run alternates EL and LE, where E means inline and L means CUDA IPC. The client-hash control measures L alone. No measured Servers overlap. Each comparison uses freshly measured peers. P50 is the median of four round medians. P95/p99 use nearest rank over the pooled requests. With 16–80 requests per cell p99 is the maximum. Interpret extremes as observations. Throughput is the median round rate from first start to last completion including intervening resets and correctness checks. GiB/s is reads/s times payload GiB. Neither is raw link bandwidth.
- A vs B uses the larger divided by the smaller, with 🟢 for A wins, 🔴 for B wins and ⚪ for ties. Positive percentages are better for A. Rates use (A − B) / B and latencies use (B − A) / B. The [offline scorer](report.py) uses unrounded values.

## Reproduce

Run `python3.12 overview.py` in this directory to validate and score the archived CSV and gzip files with the Python standard library. Leave assertions enabled. For a fresh run use a Linux x86-64 host with the same CPU topology, one reserved H200, 32 GiB free host memory, a compatible CUDA 13 driver, Docker with NVIDIA Container Toolkit, Bash, curl, Git, tar, sha256sum and network access to the pinned image, GitHub, Hugging Face, Rust, crates.io and PyPI. Run from this directory in a checkout of the test-y branch. Supply GPU_INDEX, OWNER and CONTAINER in the shell using your reservation, verified account and a unique container name. The reserved duration must cover build and measurement. The container exits automatically at LIMIT_SECONDS. Extend the reservation before expiry if necessary.

```bash
set -euo pipefail
: "${GPU_INDEX:?}" "${OWNER:?}" "${CONTAINER:?}"
export GPU_INDEX OWNER CONTAINER LIMIT_SECONDS=3500
run_dir="$HOME/native-token-$(date +%s)"
bash prepare.sh "$run_dir"
cd "$run_dir"
bash runtime.sh
docker exec "$CONTAINER" bash build.sh
docker exec "$CONTAINER" bash environment.sh >environment.txt
while read -r name sha; do
  docker exec "$CONTAINER" bash stage.sh "$name"
done < versions.txt
docker exec "$CONTAINER" bash verify.sh e
docker exec "$CONTAINER" bash route.sh e
docker exec "$CONTAINER" cat src/e/test.log probe-e/lmcache_driven.json
```

The Python and #75 (line1) arms use [bac1199e7](https://github.com/maobaolong/LMCache/commit/bac1199e7b969ba7e966398c68b2906c000c2d10). The additional [revision](versions.txt) is the exact #79 (line1) head measured here. `python`, `base` and `e` in the raw files denote those three arms respectively. The old E snapshot in group 10 included C. This group's e contains A, B, D and E only. The default Python control uses the Python implementation shipped on #75, with all Rust implementation switches off. Both Rust arms build their own native module using the locked dependencies. The CUDA extension is built once because the CUDA sources are identical.

Inspect the unit test output and the [untimed route probe](raw/route.json) before timing. Check each measurement window for foreign GPU processes immediately before starting, and again for the exact interval in the group's begin and end files with the benchmark container marked as known. Allow extra time if needed, and stop the container and release the allocation on any failure.

```bash
measure() {
  local group="$1"
  docker exec "$CONTAINER" bash schedule.sh "$@" >"$group.log" 2>&1
  docker exec "$CONTAINER" python collect.py "$group"
}
measure gate python base e
measure hashes python base e
docker exec "$CONTAINER" python overview.py
docker exec "$CONTAINER" python audit.py
docker exec "$CONTAINER" python summarize_warnings.py >pinning.csv
docker stop "$CONTAINER"
```

Stop the test container and release the reservation promptly. Collection checks the Server status, module names, selected implementations, protocol, runtime errors and clean exit. All measured arms run the same driver without probe hooks.
Token ID performance uses the default logging and KV event subscribers. See [the matched inline and CUDA IPC results](gate.md) for both transfer modes. [Full path checks](VALIDATION.md) include all tested command groups.
