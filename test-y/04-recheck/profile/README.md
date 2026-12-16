# Standard Server · where the read time goes

[All measurements](tables.md) · [Exclusive stage costs](costs.csv) · [Prior Server study](../../03-server/) · [Manager acceptance](../)

This study uses the standard Server on [658793669](https://github.com/maobaolong/LMCache/commit/658793669bec79bdb8a142e3ef2c0c4a74f5f48c). It covers a single client making warm, sequential, full-hit requests over CPU loopback gRPC. It does not time GPU DMA, writes, model execution, cross-host transfer or concurrent inference.

## Findings

- In the **uninstrumented** run, complete read p50 for Full (line1) versus Python improved by 27.62% at 128 chunks and 32.87% at 512. Four chunks regressed by 3.67% at p50 and 4.87% at p99. The previous small-request p50 win did not repeat. At 512 chunks Full (line1) still took 97.26 ms at p99.
- In the **instrumented** run, 512-chunk L1 calls averaged 2.777 ms on Python and 0.611 ms on Full (line1), a 4.55× speedup. L1 accounted for 9.66% of Python time and 2.95% of the optimized path. Saving another half of the latter would save only about 0.31 ms if everything else stayed fixed. View collection plus encoding saved another 3.584 ms, larger than the L1 saving. These are measured phase differences, not independent causal effects.
- Full (line1) spent **69.69%** of the four-chunk mean outside the handlers, including client work, transport, protobuf and dispatch. At 512 chunks this dropped to **23.44%**. Client decode then took 15.85%, and hashing, session updates and key resolution took 12.13%. The prepare-retrieve RPC alone occupied 52.25% of total time at 512 chunks. This RPC includes nested stages, so its share must never be added to theirs.
- **Tail:** at 512 chunks 21/330 Full (line1) reads overlapped more than 10 ms of GC. Median read time within those 21 was 95.29 ms versus 15.69 ms for the rest. The same-host clocks show overlap. To assess causality, we also varied Server collection behavior in a separate process per trial.

## What to optimize

1. **Small requests:** measure a compound hit-and-prepare operation that avoids a second round trip when immediate completion is known. Preserve the asynchronous miss path, completion, cancellation and lock cleanup. Blocking unary RPCs here saved 17.63% at four-chunk p50 but cost 13.76% at p99. Replacing asynchronous calls globally could also cost pipeline overlap.
2. **Medium and large responses:** amortize per-frame setup. A test-only decoder moved the non-writable-buffer warning filter to the batch and constructed views with the validated dtype directly. The 512-chunk Full (line1) p50 improved by 9.54% with that decoder alone. It passed the 21 tensor wire tests. Check concurrency and warning isolation before a production change. On the Server, avoid recreating object keys and transfer metadata for every chunk when the same session, range, layout and ownership are valid. Test invalidation, mixed ranks and paged retrieves.
3. **Tail:** reduce short-lived Python containers, especially in key resolution, view lists and tensor frames. A 10× generation-0 threshold reduced p99 by 30.80% but increased maximum latency by 0.62%. Freezing the pre-registration heap after a full collection reduced p99 by 41.04%. A single collection by itself reduced p99 by only 2.98%. Freezing can retain cycles and a higher threshold can defer cleanup. Both experiments were process-local. Neither is a production default. Validate sustained memory, deregistration, cancellation, cache churn, concurrent clients and repeated reloads before considering GC policy changes.

## Setup and boundaries

The [original driver](../../03-server/rpc.py) starts a separate standard CLI Server, checks HTTP status and gRPC ping, registers an engine context and seeds each size. The gRPC implementation on this host was asyncio. Each request checks the number of hits, successful retrieval, tensor equality, commit and end of session. Each size checks zero remaining sessions, prefetch jobs, staged objects and read/write locks. Keys and expected data are prepared before timing. The clock covers lookup, wait for prefetch, prepare retrieve, client decode, commit retrieve and session end. Equality checks are outside the clock.

The host, build flags and environment are the same as the [manager run](../). Both Server and client use CPUs 44–51, separate from the manager CPUs but on the same shared host. Some workloads ran concurrently, so there is no isolation guarantee for bandwidth, cache or host load. One preallocated 0.1 GB DRAM pool, LRU, no eviction pressure, one engine-driven context, eight tokens per chunk, float32 shape [2,2,8,16], 2 KiB per chunk. The three payload sizes are 8 KiB, 256 KiB and 1 MiB. Metrics and usage telemetry are off. The selected Python, Rust L1 (line1) and Full (line1) configurations match [03-server](../../03-server/README.md). Full selects Rust DRAM, native LRU, controllers and storage planning. Engine-driven transfers use per-key ownership. The packed manager benchmark is separate.

### Datasets

- [Uninstrumented](balanced.jsonl) and [traced](trace.jsonl) each run six permutations of the three configurations, a fresh Server per trial, eight warmups and 55 measurements per size, giving 2,970 reads per dataset. Both used the [same driver](../../03-server/rpc.py). Each uninstrumented sample holds lookup-through-wait and complete latency in ms. Each traced sample holds seven monotonic nanosecond timestamps, from start through the six stage ends. [run.sh](run.sh), [trace.py](trace.py) and [hooks.py](hooks.py) add diagnostic clocks inside the client and Server. The CLI entry function and request handlers still run.
- [spans.py](spans.py) matches the client and Server on the same Linux monotonic clock. The compressed timeline.client and per-configuration Server logs store start, end and label. Every measured unary call must have one asyncio dispatch and one handler. Each interval goes to its innermost measured span. GC overlap takes precedence and is counted once. A process-wide GC can coincide with work elsewhere. The residual outside dispatch includes client scheduling, codecs, gRPC and transfer, so it cannot be read as pure network latency. Per-request components must sum to elapsed nanoseconds. The breakdown uses **mean elapsed** for additive percentages. Clocks perturb the work, so the table also shows p50 against a separate uninstrumented run.
- [Client trials](trials.jsonl) use [four balanced orders](experiments.py) on Python and Full (line1), 32 fresh Server processes and 5,280 measured reads. Stock uses the original client. Batch changes only frame decoding. Blocking uses synchronous gRPC on the five sequential read RPCs, including the original codec, a timeout and a completed result. Both combines the two changes. These are client probes, with the same Server and payload checks. No asynchronous throughput claim follows.
- [Server GC trials](gc.jsonl) use [four balanced orders](gc_trials.py), 16 fresh processes and 300 measured 512-chunk Full (line1) reads per process after eight warmups, totaling 4,800. Stock keeps (700,10,10). Collect performs a full collection before registration. Threshold uses (7000,10,10). Freeze collects and calls gc.freeze() before registration. Python GC remains enabled throughout. [The probe](gc_server.py) records the existing frozen count before the change and monitors generation-2 collections and any pause of at least 10 ms on both sides. The RSS statistic is the median of process high-water marks at shutdown. Results do not establish steady-state memory safety.
- p50 is the median of per-trial medians. p95 and p99 use the nearest rank across all samples in each cell. A cell in the balanced Server run contains 330 reads, so the fourth slowest sets p99. Differences in rare tails deserve caution. For A vs B, positive means better. Latency changes are 100 × (B − A) / B. 🟢 +B/A× means A wins and 🔴 −A/B× means B wins. Zero denominators have no finite ratio.

## Replay

Use the [parent setup](../README.md) to build the revisions. From this directory, regenerate the checked-in tables offline with Python 3.12, or run new trials in that Linux build directory. Use an environment without pygrpc-native so the same asyncio dispatcher is measured.

```bash
python3 report_server.py
bash replay.sh "$HOME/lmcache-y-recheck"
```

The new run writes tables and raw data under the build directory's `measurements/`. Keep Python assertions enabled. The experimental scripts only affect newly spawned benchmark processes.
