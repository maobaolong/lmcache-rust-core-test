# Which work needs the GIL?

[Timing samples and independent-worker throughput](timing.md) · [PR #80](https://github.com/maobaolong/LMCache/pull/80) · [Source at the measured head](https://github.com/maobaolong/LMCache/tree/fc291f1744bc6ce5137159d40597bc608c83093d/rust/core/src)

The audit reviews all 13 source modules. The timing experiment covers eleven representative operations, including a no-op. It does not measure every public method or time spent in the entire Python process. Both interpreters use the ordinary CPython GIL. The free-threaded import declaration has no bearing on these results.

|Module|Scope and decision|
|---|---|
|lib.rs|Registration creates Python types and calls CPython. Keep attached.|
|object_key_batch.rs|Python sequence extraction and user-defined integer conversion require the interpreter. Extract exact ordinary ints directly. Use the arbitrary-precision fallback for exceptional magnitudes and integer-like objects. Keep all argument conversion before range checks. Scan immutable identity and pinned hash bytes detached from 512 keys. Keep small scans attached. The gather still runs attached, including all Python argument handling.|
|object_key_identity.rs|Python object inspection, string encoding, tags, hashing protocol and reconstruction involve Python calls or small primitive fields. Bulk identity comparison is covered by the batch change.|
|dram_l1.rs|Reserve, commit, release, lookup, expiry, eviction, resets and most status work already detach. Bound the cached read and touch fast path. Short reads retain the nonblocking try path. Detach for larger cached batches and for lock waits. Use try-read for short eviction probes, try-lock for memory accounting and try-read for staging. Drop guards before reattaching. Keep lease construction, callbacks, Python containers and destruction attached.|
|controller_loop.rs|Poll already detaches. Registration changes use PyO3's contention-aware mutex acquisition, keeping the uncontended path cheap.|
|controller_state.rs|Apply the same mutex rule to queue and budget access. Preserve under-lock queue order and release Python payloads after unlocking. Take the old budget under lock, then drop its native tables detached outside that lock. Record, expiry and retirement already detach.|
|eviction.rs|Native recency and slot tracking inherit the caller's attachment state. The read-index threshold also covers cached touches. No second detach inside native code.|
|session.rs|BLAKE3 extension already detaches. Commit, speculative state, byte ownership and Python result allocation stay at their existing boundaries.|
|storage_planner.rs|Bulk placement, grouping, validation, partitioning and read filtering already detach. Argument conversion and short scalar paths remain attached.|
|memory_handle.rs|Export to Python bytes requires a Python allocation. Keep the final copy with its Python owner.|
|read_lease.rs|View creation, buffer access, Python attribute forwarding and reference traversal require attachment. Avoid crossing the boundary with borrowed Python objects.|
|read_result.rs|CPython slots, lazy materialization, GC and lifetime operations must retain a valid interpreter context.|
|result_rows.rs|Python dictionary insertion, key hashes and weak identity matching directly touch Python objects. The API's dictionary and exception semantics rule out treating those loops as pure native work.|

## How the time was measured

[probe.c](cpu/probe.c) and [probe.py](cpu/probe.py) run separately from every performance suite. The Python distribution exports the CPython symbols from its executable, so LD_PRELOAD alone did not observe any detach calls. For this diagnostic only, the driver changes two same-length symbol names in a temporary copy of the extension. The replacement functions delegate to the real PyEval_SaveThread and PyEval_RestoreThread. No installed file is patched. The probe asserts exactly one observed detach for every native session lookup and prefix lookup. It uses a single pinned thread and an external-layout registry with populated read slots. The eviction probe uses an empty registry to force a complete scan.

The outside interval starts just after SaveThread and ends after RestoreThread returns. It includes reacquisition delay. The attached estimate is elapsed loop time minus those intervals, divided by calls. It includes Python dispatch, argument conversion, object destruction, the remaining probe cost and any descheduling. Minor deviations are expected. Columns are independent medians across nine samples. No-op cost is shown without subtraction. Estimates describe the calling thread and cannot establish global GIL utilization. No timers, hooks or instrumented binaries run in the Server or L1 suites.

[threads.py](cpu/threads.py) measures calls/s without hooks on one or four workers. Each owns an independent L1 so this isolates interpreter contention from registry contention. A barrier aligns the start after 32 warmups. Each worker runs max(100, floor(600000/keys)) calls. Report median throughput over three processes. Small samples and scheduling can move individual values. Use the shared-L1 and Server tables to evaluate production implications.

## Why the cutoff changed

The initial 128-key policy was too aggressive. Four-worker duplicate checks fell from 651k to 290k calls/s at 128 keys. Short eviction probes at 16 keys fell from 1.51M to 318k calls/s. Cached touches at 128 keys fell from 1.55M to 332k calls/s. After tuning, the respective results are 640k, 1.52M and 1.58M. Some earlier wins also disappear, including the 128-key eviction scan. At 512 keys the four-worker advantage is clear for comparisons and duplicate checks. The cutoff is a conservative choice for this workload, not a hardware-independent optimum.

On 512 cached external reads the native index can run detached for about 5 µs. Around 42 µs still fall in the attached estimate, which includes creating and dropping Python results. The controller lock changes are covered by signatures and concurrent correctness tests. The timing study does not attribute a separate throughput gain to each mutex.
