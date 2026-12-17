# RPC reads with server-driven CPU shared memory

[Overview](README.md) · [Full comparison](tables.md) · [Coverage](coverage.md) · [Samples](raw/samples.jsonl.gz)

## Builds and controls

This repeats the [inline RPC study](../05-y-step9/METHOD.md) with the CLI option `--supported-transfer-mode lmcache_driven` on an Ali H200 host. The timed transfer is a real CPU shared-memory copy in the LMCache Server process. Neither CUDA IPC nor model execution is in scope. Compare results within this study. The earlier study used a different host and transfer protocol.

|Build|Source|Role|
|---|---|---|
|y8 · [#75](https://github.com/maobaolong/LMCache/pull/75)|[bac1199e7](https://github.com/maobaolong/LMCache/commit/bac1199e7b969ba7e966398c68b2906c000c2d10)|Recommended Rust Core baseline|
|y9 · [#76](https://github.com/maobaolong/LMCache/pull/76)|[4323e4a2e](https://github.com/maobaolong/LMCache/commit/4323e4a2e24ae9ba6904ef1e2854de6246f7a95a)|Server experiment built from y8 plus the [matching diff](../05-y-step9/frames.patch.gz)|

- **Python** uses the Python DRAM manager, eviction, controllers and storage manager on each revision. **Rust L1** selects the Rust pool only. **Full** also selects Rust eviction, controllers, storage manager and `--native-request-keys`. Each trial starts a new Server. [Component checks](raw/servers.csv) use HTTP status and Server logs.
- **token** sends the token prefix with the original logging and KV event settings. **hash** sends the same prefix as precomputed BLAKE3 chunk hashes. For every backend in that group, `--kv-event-log-size 0 --disable-logging` removes the [token-binding requirement](https://github.com/maobaolong/LMCache/blob/bac1199e7b969ba7e966398c68b2906c000c2d10/lmcache/v1/multiprocess/engine_context.py#L60-L86) and the [logging subscriber that prevents native reads](https://github.com/maobaolong/LMCache/blob/bac1199e7b969ba7e966398c68b2906c000c2d10/lmcache/v1/distributed/storage_manager.py#L342-L355). Both groups disable metrics and gRPC metrics. Each comparison holds these flags constant. Differences between the groups include observability, CPU placement and key representation. Client hashing is outside the timer.
- The [driver](driven.py) starts the stock CLI over loopback asyncio gRPC, checks ping and health, registers two CPU SHM tensors in VLLM NHD layout, then seeds each size via STORE. Each 8-token chunk spans two 4-token blocks, two layers, K and V, two heads of width eight in float32. The payload is 2 KiB per chunk, or 8 KiB, 256 KiB and 1 MiB per request. Each trial uses a private 0.1 GB preallocated DRAM pool, LRU and full hits with no eviction pressure.
- Before each request the driver fills the destination with a sentinel and constructs a fresh key. **Lookup** starts immediately before LOOKUP and ends after WAIT_PREFETCH_STATUS. **Complete** also includes RETRIEVE, CPU completion and END_SESSION. There is no inline tensor decoder. The hit count must match every token. Both output layers must exactly match the original values after every read. Four callers share one registered client, with distinct sessions and non-overlapping destination blocks. After STORE and each read series the driver allows asynchronous callbacks up to eight seconds to drain, checking sessions, prefetch jobs, read and write locks and staged objects outside the timer.
- The separate [probe](probe.py) wraps the Server only during a diagnostic run. It times CPU object group transfers and counts successful calls. Client and Server use the same host monotonic clock. The executable source and hooks are separate from all scored runs.

## Sampling and interpretation

|Study|Trials per revision and input|Timed reads per size and backend|CPU IDs for token / hash|
|---|---|---|---|
|Single caller, Python / Rust L1 / Full|6 backend permutations × 55|330|44–51 / 100–107|
|Four callers, Python / Full|4 trials × 4 callers × 40|640|32–39 / 88–95|
|Single caller, longer Full confirmation|4 trials × 300|1,200|8–15 / 64–71|
|Separate Full probe|1 trial × 15|15|20–27|
|Supplementary four-caller Python control|2 trials × 4 callers × 40|320|32–39 (token only)|

Each size has eight additional warmups per caller. [Trial order](series.sh) alternates revisions within each input and caller count. The [longer run](long.sh) reverses the order in the middle two blocks. Groups ran concurrently on distinct physical cores. CPUs were pinned, with no isolation from other host activity, frequency changes, shared cache or memory traffic. The [schedule](raw/) records UTC and system load. The probe and longer runs started after the main runs began. Replay overlaps them with slightly different launch times. Python GC was enabled.

Each record in the [compressed data](raw/samples.jsonl.gz) contains a group, revision, backend, size and one array per caller of three timestamps in nanoseconds. The group path gives the paired round and build. The trial field gives the process order within that round. Compute p50 as the median of trial medians, p95 and p99 by pooled nearest rank, and max over all reads. Throughput is the median trial rate from the first timed start to the final end, including work between reads such as output checks, sentinel fills and key construction. With 330 samples, the fourth slowest determines p99. Small differences and isolated tails are observations on a shared host.

A is the candidate and B the comparison named in each column. For throughput show +A/B on a win or −B/A on a loss and 100 × (A − B) / B. For latency show +B/A or −A/B and 100 × (B − A) / B. Positive favors A. All calculations use unrounded values.

Two Python #76 processes in the original four-caller token run reported an unavailable optional VMM file-descriptor channel at startup. Named CPU SHM registration, hits, byte checks and final state checks passed. The driver now skips ports with an existing FD socket before launch. The original samples remain in the main tables. A [separate repeat](repeat.sh) uses clean ports on both revisions and is reported separately. No VMM or GPU transfer was requested.

## Reproduce

Use a checkout of the `test-y` branch. From this directory, re-score the saved results with Python 3.12, standard library only and assertions enabled.

```bash
python3 report.py
```

For a fresh run use Linux x86_64 with Bash, Python 3.12, gcc and g++, pkg-config, Git, curl, numactl, taskset, sed, tar, gzip, a writable /dev/shm, loopback access and the CPU sets above. The machine must reach GitHub, PyPI, the PyTorch CPU index, Astral and Rust distribution servers. Use a new directory outside the checkout.

```bash
bash replay.sh "$HOME/lmcache-driven-ali-run"
```

[Replay](replay.sh) installs its own toolchain, builds both revisions with the [CPU settings](../../scripts/env.sh) and writes the generated reports to the new directory. It hides GPUs, sets NO_GPU_EXT=1 and checks that Torch has no CUDA support. The original build used a local Git archive of the same revision. [Host and toolchain](raw/machine.txt) · [Python packages](raw/installed.txt) · [Server dependencies](../03-server/server.txt) · [Collector](collect.py) · [Scoring](report.py).
