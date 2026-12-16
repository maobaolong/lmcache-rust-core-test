# Server results · y-step9 (line1)

[All request metrics](server.md) · [Longer run](confirmation/) · [Four concurrent callers](concurrent.md) · [Full breakdown](costs.md) · [Method](METHOD.md)

Each stage includes the previous stages. These comparisons use the **same Full (line1) settings** on y-step8 and each y-step9 build. The archived L1 Python and #59 (line2) numbers are not Server latencies.

## End-to-end results

|Warm full hit|y-step8 (line1) p50 ms ↓|y-step9 (line1) p50 ms ↓|y-step9 (line1) vs y-step8 (line1)|y-step8 (line1) p99 ms ↓|y-step9 (line1) p99 ms ↓|y-step9 (line1) vs y-step8 (line1)|
|---|---:|---:|---:|---:|---:|---:|
|4 chunks|2.7981|2.6888|🟢 +1.04× (+3.91%)|3.3326|3.2279|🟢 +1.03× (+3.14%)|
|128 chunks|6.0268|5.1999|🟢 +1.16× (+13.72%)|8.4194|6.3262|🟢 +1.33× (+24.86%)|
|512 chunks|16.0234|13.4574|🟢 +1.19× (+16.01%)|109.3161|94.6889|🟢 +1.15× (+13.38%)|

- At 512 chunks the standard run saw p50 fall to 13.97 ms with batched decoding, 13.42 ms with hash reuse and 13.46 ms with batch export. The last step lost 0.28% at p50 but improved p99 by 5.32% versus hash reuse alone. At 128 chunks hash reuse lost 1.12% at p50 vs decode alone and batch export lost 2.62% at p99 vs hash reuse.
- The longer balanced run saw 3.30%, 10.99% and 15.12% p50 improvements. The gains at p99 were 3.25%, 14.08% and 3.12%. At 512 chunks p99 was still 102.71 ms. Relative to hash reuse alone, batch export improved p50 by 1.32% and p95 by 27.91% there. The 95th percentile is sensitive to how often a request overlaps GC.
- Four callers improved throughput by 2.62%, 8.56% and 16.73% over y-step8. Four-chunk p99 regressed 6.48%. With 512 chunks, p99 fell from 214.06 to 182.30 ms. This is a shared-client CPU test. It does not characterize multi-host traffic or saturation.
- Common decoder and hash changes also affect the Python configuration. Against Python **at the final revision**, full read p50 improved by 27.99% at 128 chunks and 37.57% at 512 chunks. Four chunks were 0.76% slower than Python. Small-request gains are inconsistent.

## What changed

1. **Batch decode** delivered the largest repeatable reduction. Metadata, shape and byte budgets are still checked for every frame. The client uses one scoped warning filter for the batch and constructs views at their validated dtype. An RLock prevents overlapping decoder scopes from restoring stale filters on Python versions with process-wide warning state. This serializes the reconstruction part of concurrent decodes in one process. The four-caller test above checks that trade-off at one load.
2. **Lookup reuse** retains a lazy tuple of the BLAKE3 hashes already computed for lookup. Hashes are used only for the same prompt and hasher before any rolling prefix has been committed. An observer that received the list, different tokens, an existing prefix or a client-supplied hash path cannot seed this optimization. Only the requested prefix is committed. This can retain hash references in a session until retrieval, prompt replacement or cleanup. No ObjectKey or request metadata is shared across sessions.
3. **Batch export** validates a homogeneous group in Rust. It holds strong lease references, checks pool, allocation metadata, visible sizes and compatibility state, then copies just the visible bytes in request order. The result never exposes the backing pool or padding. This trades an additional snapshot of at most 4 MiB per eligible group for fewer ctypes exporters and Python calls. A larger group, mixed layout, exposed compatibility view or non-native object retains the original route. Grouped and flat encodings still use the existing wire codecs.

## Where the remaining time goes

From independent 512-chunk traces, mean client decode fell from 3.335 to 1.705 ms, hashing and session/key work from 2.529 to 2.139 ms, and Server views/encoding from 1.290 to 1.071 ms. GC overlap fell from 5.782 to 4.598 ms, though pauses vary between trials. Of 330 Full (line1) reads, 14 overlapped over 10 ms of GC versus 21 at y-step8. These data show overlap and do not isolate the cause of each pause. Time outside handlers grew from 4.836 to 5.202 ms. L1 calls grew from 0.621 to 0.636 ms.

At four chunks about 69% of traced time remained outside handlers. The traced mean regressed 3.84% despite a lower uninstrumented p50. No RPC was removed. Lookup waiting, commit, session cleanup, timeouts and asynchronous completion have observable behavior. No process-wide GC tuning or synchronous client substitution is included.

## Manager diagnostics outside the gates

[Worker replication](workers.md) shows that maxima can move more than p99. In 14 rounds the median of per-process maxima worsened 61.43% at four threads and 46.93% at eight. In another 16 alternating pairs, the respective losses were 0.29% and 27.86%. One-thread max also worsened 27.97% in that follow-up. At eight threads the final build won 8/16 pairs, yet the median maximum moved from 9.58 to 12.25 ms. The p99 loss there was 0.17%. These workers use only public manager calls, without Server decoding, session hashing or inline export. The samples do not establish a cause for the remaining tail risk.
