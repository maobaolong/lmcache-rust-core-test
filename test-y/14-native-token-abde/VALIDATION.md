# Verification of #79 (line1) without GPU block coalescing

## Source and execution

- [#75 (line1) and Python base](https://github.com/maobaolong/LMCache/tree/bac1199e7b969ba7e966398c68b2906c000c2d10) and [#79 (line1) tested revision](https://github.com/maobaolong/LMCache/tree/12eb53d3ac94309a5579c4b6f71b6871da6a3201) used the same copy planner and CUDA extension. See [runtime SHA-256 digests](raw/runtime.sha256) from the benchmark container. Paths there are relative to the run directory prepared by [prepare.sh](prepare.sh). The separate Rust binaries have different hashes.
- [The revert](https://github.com/maobaolong/LMCache/commit/12eb53d3ac94309a5579c4b6f71b6871da6a3201) only restores the planner and dispatch tests to #75. Changes from [A](https://github.com/maobaolong/LMCache/commit/e98835cd39adcef790968790af11febba8ea6889), [B](https://github.com/maobaolong/LMCache/commit/cd5f619b71dfb153954f6afaceea49d51435a7f8), [D](https://github.com/maobaolong/LMCache/commit/28b2e0a723af02a4ca6d4fa0db65ce2abb75e450) and [E](https://github.com/maobaolong/LMCache/commit/7ae8262e4af88ed735acc229c971981a3e7b1fca) remain. The test ran from these revisions without benchmark patches to LMCache.
- Linux, H200, Python 3.12.3. [The focused suite](verify.sh) passed 326 tests with 174 warnings. It covered the Rust core contracts, native request keys, sessions, direct transfer dispatch, GPU copy parity, skipped prefixes, the event bus and logging. The previous suite included one extra test for the removed helper. The test plugin path is isolated from benchmark imports.
- A separate [probe](probe.py) observed 30 native read reservations, 30 successful lookup reuses, 30 transfer batches and 30 completions over 210 chunks. See [counts](raw/route.json). The timed servers ran without these hooks.
- On macOS with Python 3.12, only raw-block Clippy failed in `pre-commit run --all-files` because the Linux-only `io-uring` dependency cannot compile there. `SKIP=rust-fmt,rust-clippy pre-commit run --all-files` passed, including Rust Core checks.

## Measurements

[Environment](raw/environment.txt) · [GPU process checks](raw/isolation.json) · [Run instructions](METHOD.md)

The [collection checks](collect.py) verify the server implementation, transport and logs. The [scorer](report.py) checks timestamps, placement, warm-ups, sample counts and correctness flags. [An independent audit](audit.py) checks both schedules and recomputes every score, including the per-round comparisons, directly from raw timestamps.

|Input|Protocols|Server runs|Verified timed hits|Metrics|Round rows|
|---|---|---:|---:|---:|---:|
|[Token IDs](raw/gate/servers.csv)|CUDA IPC and inline|24|1,632|216|864|
|[Client hashes](raw/hashes/servers.csv)|CUDA IPC|12|816|108|432|
|Total| |36|2,448|324|1,296|

To check the archive on Linux, run the following in this directory with a clean Git checkout and Python 3.12.

```bash
sha256sum -c SHA256SUMS
python3.12 overview.py
python3.12 audit.py
git diff --exit-code -- .
```

## Reading the tails

The [raw token records](raw/gate/requests.jsonl.gz) include the slowest #79 (line1) lookup at one caller, 256 tokens. It was the first timed read after warm-up in round 0, with 6.421 ms spent in lookup and 8.597 ms to GPU-ready. The other three round maxima for lookup were 1.194, 1.168 and 1.403 ms. Across all 64 observations p99 selects the maximum. We retained that read. The timestamps do not establish why it was slower.

At this same size, retrieve plus sync p95 also grew from 2.345 ms on Python and 2.481 ms on #75 (line1) to 2.902 ms on #79 (line1). The slow lookup alone cannot explain every regression. At 4,096 tokens and one caller the 16 observations make p95, p99 and max select the same sample.

## Inline transfer control

The [warning counts](raw/pinning.csv) from [summarize_warnings.py](summarize_warnings.py) show 86 unpinned H2D warnings per inline server, including warm-ups, for each backend. None appeared in the 24 CUDA IPC runs. The [existing transfer helper](https://github.com/maobaolong/LMCache/blob/12eb53d3ac94309a5579c4b6f71b6871da6a3201/lmcache/v1/platform/device_ops_helper.py#L73-L92) pins temporary host buffers and adds a synchronization. This is common to the inline controls and does not establish the cause of differences between backends. At four callers and 256 tokens, inline lookup p50 reached 46.698 ms on #79 (line1), 14.281 ms on Python and 55.625 ms on #75 (line1).

Both GPU Desk windows returned **clean**, with full sampling coverage and zero observed foreign or unknown GPU processes. Sampling cannot exclude sub-interval work or host CPU, storage and network contention.
