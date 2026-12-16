# Standard LMCache Server · CPU gRPC reads

[All latency tables including regressions](tables.md) · [Revisions](commits.txt) · [Driver](rpc.py) · [Replay](replay.sh) · [Tracking issue](https://github.com/maobaolong/LMCache/issues/54)

The standard Server accepts Rust DRAM from [y-step3](https://github.com/maobaolong/LMCache/pull/70) onward. The first pilot saw slower complete reads at all three sizes. At 512 chunks the Rust pool saved time in lookup but moved the total from 22.40 to 23.30 ms. [y-step7](https://github.com/maobaolong/LMCache/pull/74) with the optional policies took 18.63 ms against 21.49 ms in its own pilot.

[y-step8](https://github.com/maobaolong/LMCache/pull/75) can encode eligible dense host leases without materializing an intermediate tensor for every chunk. It copies only the visible bytes into the same wire format while the lease is valid. In the balanced run the complete read p50 dropped by 22.60% at 128 chunks and 33.87% at 512 chunks with all measured options enabled. At 512 chunks just selecting Rust DRAM on this revision already saved 28.61%. Independent pilots help localize the improvement but do not isolate each change under identical host conditions.

Small requests and tails need separate interpretation. The four-chunk complete read p50 improved by only 2.73% with all measured options. Its p99 rose from 3.05 to 3.54 ms, or 6.31 ms with Rust L1 alone. At 512 chunks the full configuration still had a 90.40 ms complete read p99. Each balanced cell has 330 observations, so the fourth slowest sample determines p99. Treat extreme ratios as observations on a shared host.

The longer four-chunk repeat retained a small median win for the full configuration (2.49%). Its complete read p99 was 3.44 ms against 3.31 ms (+4.07% latency). Rust L1 alone had 3.63 ms (+9.72% latency). The direction repeated, but the magnitude was much smaller. Lookup p99 also regressed by 8.27% and 18.16% respectively. Both runs are reported.

## Scope and method

- yotta-26, Linux x86_64, Python 3.12.16, CPU PyTorch 2.11.0, Rust 1.100.0 release. Client and Server share CPUs 44–51. No GPU was allocated. The host was shared. GC was enabled, Python hash seed was 0 and OpenMP and OpenBLAS each used one thread.
- Each trial starts a separate process through the standard CLI with metrics disabled. The client uses GrpcMultiprocessClient over loopback, checks HTTP status and ping, registers a context, then seeds the cache with a real prepare/commit store. Startup and seeding are outside the timer.
- A request contains 4, 128 or 512 chunks. Each has 8 tokens and a contiguous float32 tensor of shape [2, 2, 8, 16]. Payloads are 8 KiB, 256 KiB and 1 MiB. One client issues sequential full hits against a preallocated 0.1 GB private DRAM pool with LRU. There is no eviction pressure.
- **Lookup** ends when wait_prefetch_status returns the full hit count. **Complete read** starts at the same lookup and includes waiting, prepare_retrieve, transfer, tensor decoding, commit_retrieve and end_session. Tensor equality is checked after timing. The formal driver also checks the pool implementation and verifies no remaining read or write locks, staged objects, active sessions or prefetch jobs after each size.
- **Python** omits the pool implementation. **Rust L1** selects only the Rust pool. **Full** also selects Rust eviction, controllers and storage planning. All use the same revision within each table. The pilot Full command also passed `--native-request-keys`, which falls back to object keys for engine-driven transfer. Formal timing omits that flag. The default lmcache-driven packed configuration had a separate startup, ping and component status check.
- [Balanced run](formal.jsonl) uses all six backend orders once, 8 warmups and 55 observations per size per process, 2,970 timed reads total. The [small repeat](small.jsonl) uses the same permutations, 8 warmups and 500 observations at four chunks, 9,000 reads. [Pilots](probe.py) use 3 trials per backend and 45 observations after 8 warmups. Raw pilots are [step 3](s3.jsonl), [step 7](s7.jsonl) and [step 8](s8.jsonl). The step 8 pilot preceded a wording change to a dtype error. Formal timing used the final runtime code. Python and Rust source hashes were checked against the three published heads.
- Each sample is [lookup ms, complete read ms]. p50 is the median of trial medians. p99 is the pooled nearest rank within a configuration and size. For A vs B, lower latency wins. 🟢 +B/A× means A wins and 🔴 −A/B× means B wins. Parentheses show 100 × (B − A) / B. Percentages use unrounded values.
- These results cover CPU inline transport. They provide no timing for writes, misses, concurrent engines, GPU DMA, vLLM TTFT, model throughput or cross-host deployment. Historical manager-only acceptance tables belong to older revisions.

## Replay

Use a new Linux x86_64 work directory with Git, Bash, curl, tar, a C/C++ build toolchain, pkg-config, numactl, taskset, and network access for GitHub, PyPI, the PyTorch CPU index, uv and Rust. Allow CPUs 44–55 and NUMA node 1 as on the measurement host, or adapt affinity in the scripts and record the difference. From a checkout of this repository on the test-y branch run

```bash
cd test-y/03-server
python3 report.py | diff - tables.md
bash replay.sh "$HOME/lmcache-server-replay"
```

The script fetches the [pinned revisions](commits.txt), installs a CPU-only environment using the [base pins](../../scripts/requirements.txt) and [CLI dependencies](server.txt), builds extensions and gRPC bindings and writes fresh JSONL and tables in the new directory. The Rust extension is built separately with Cargo. During replay, keep Python assertions enabled because the probes check RPC results. To run a packaged Server build the optional Rust extension with `LMCACHE_BUILD_RUST_CORE=1` during installation.

## Correctness

Selected Linux tests passed on steps 3 (163 passed, 1 skipped), 7 (690 passed, 9 skipped) and 8 (712 passed, 9 skipped). The last set skips three device-guarded modules and six CUDA or vLLM cases. A [separate CPU harness](../extra.py) ran 163 checks in those guarded modules. [Adapter checks](adapter.py) cover attach, store, eviction, reload, release and detach with a mock L2. [CLI checks](optin.sh) cover missing optional extension, explicit Rust failure and [packed startup](packed.py). A standard Python Server still completes a read with the optional core removed.
