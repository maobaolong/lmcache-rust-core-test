# Native token reads on one H200

The [driver](driver.py) is byte-for-byte the [#75 GPU driver](../09-gpu-transfer/driver.py). The comparison targets a real LMCache Server in `lmcache_driven` mode with token IDs and CUDA IPC. The Server selects the Rust request context only in that mode. The separate `engine_driven` inline arm in the final run measures an unchanged control. Each control has its own matched Python measurements. [#54](https://github.com/maobaolong/LMCache/issues/54) defines the reporting convention.

## Workload and timing

- One Ali H200 on ali-h200-26, physical device 7 mapped to ordinal 0, CPUs 100–107. [Image and limits](runtime.sh), [environment](raw/environment.txt) and [GPU Desk windows](raw/isolation.json). GPU process sampling cannot guarantee isolation from short processes or shared CPU, memory or network activity.
- Qwen/Qwen3-8B [configuration](https://huggingface.co/Qwen/Qwen3-8B/blob/b968826d9c46dd6066d109eabc6255188de91218/config.json), TP 1, 36 BF16 layers, K and V each with 8 heads of width 128, 16-token NHD blocks, 256-token chunks. Seeded random KV tensors match the model layout and byte volume. No model inference, network between hosts, TTFT, eviction pressure or miss performance is measured.
- Use a new Server and loopback aio gRPC for each variant and round. Preallocated 2 GB DRAM, LRU, metrics and gRPC metrics disabled. Python uses the unmodified #75 defaults for storage. The other variants use Rust DRAM, eviction, controllers, StorageManager and native request keys. Token requests retain the default KV event log and logging subscriptions. Client-hash controls separately precompute BLAKE3 and disable logging and the KV event log for every backend.
- At 256, 1,024 and 4,096 tokens, each hit transfers 36, 144 and 576 MiB respectively. Seed with STORE and drain. Clear paged destinations to NaN and synchronize before each request. Build the key outside timing. One caller warms up twice and records 16/8/4 requests. Four concurrent callers share a client and use distinct destinations. Each warms up once and records 5/3/2 requests. After synchronization and END_SESSION, compare every K/V element against its source. Wait for idle sessions, staging, locks and jobs between cells.
- Capture four timestamps per hit. **Lookup** covers LOOKUP and WAIT_PREFETCH_STATUS. **Retrieve + sync** starts immediately after the wait, includes RPC, copy, completion and the client CUDA fence. CUDA IPC waits for the Server completion event. Inline includes receive, staging and scatter. At four callers a device fence can include other work. **GPU ready** spans both intervals. **Complete** also includes END_SESSION. Medians of intervals need not sum to the median total.
- Alternate forward and reverse variant order for four rounds. The final token run alternates EL and LE, where E means inline and L means CUDA IPC. Stage runs measure L alone. No measured Servers overlap. Each stage is scored against freshly measured peers. P50 is the median of four round medians. P95/p99 use nearest rank over the pooled requests. With 16–80 requests per cell p99 is the maximum. Interpret extremes as observations. Throughput is the median round rate from first start to last completion including intervening resets and correctness checks. GiB/s is reads/s times payload GiB. Neither is raw link bandwidth.
- A vs B uses the larger divided by the smaller, with 🟢 for A wins, 🔴 for B wins and ⚪ for ties. Positive percentages are better for A. Rates use (A − B) / B and latencies use (B − A) / B. The [offline scorer](report.py) uses unrounded values.

## Reproduce

Run `python3.12 overview.py` in this directory to validate and score the archived CSV and gzip files with the Python standard library. Leave assertions enabled. For a fresh run use a Linux x86-64 host with the same CPU topology, one reserved H200, 32 GiB free host memory, a compatible CUDA 13 driver, Docker with NVIDIA Container Toolkit, Bash, curl, Git, tar, sha256sum and network access to the pinned image, GitHub, Hugging Face, Rust, crates.io and PyPI. Run from this directory. Supply GPU_INDEX, OWNER and CONTAINER in the shell using your reservation, verified account and a unique container name. The reserved duration must cover build and measurement. The container exits automatically at LIMIT_SECONDS. Extend the reservation before expiry if necessary.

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
for name in a b c e; do
  docker exec "$CONTAINER" bash route.sh "$name"
done
```

Use the [pinned revisions](versions.txt) and the [ordered groups](groups.json). The [A](snapshots/a.patch) and [B](snapshots/b.patch) patches restore two pre-commit local-variable declarations for the exact timed snapshots. C, D and the final revision match their commits directly. The Rust source is identical for all five snapshots. The probes instrument separate, unscored Server processes. Check their JSON and the test log before timing. On shared hardware check each measurement window immediately before and after the run. For GPU Desk use a performance-sensitive reservation, check for foreign processes, then check each group's UTC begin and end with the container listed as known.

```bash
measure() {
  local group="$1"
  docker exec "$CONTAINER" bash schedule.sh "$@" >"$group.log"
  docker exec "$CONTAINER" python collect.py "$group"
}
measure first python base a
measure second python a b
measure third python b c
measure fourth python c d
measure fifth python d e
measure repeat python d e
measure gate python base e
measure hashes python base e
docker exec "$CONTAINER" python overview.py
docker stop "$CONTAINER"
```

Stop the test container and release the reservation promptly. Collection checks the Server status, module names, selected implementations, protocol, runtime errors and clean exit. All measured arms run the same driver without probe hooks.
Token ID performance uses the default logging and KV event subscribers. See [the matched inline and CUDA IPC results](gate.md) for both transfer modes. [Full path checks](VALIDATION.md) include all tested command groups.
