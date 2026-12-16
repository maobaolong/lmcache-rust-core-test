# y-step9 (line1) · Server reads on yotta-26

[Source revisions and replay](METHOD.md) · [Issue #54](https://github.com/maobaolong/LMCache/issues/54) · [Base #75](https://github.com/maobaolong/LMCache/pull/75)

## Standard Server

In a CPU-only warm, full-hit gRPC read, the final build cut median latency by **3.91% / 13.72% / 16.01%** vs y-step8 (line1) at 4 / 128 / 512 chunks. The longer run confirmed **3.30% / 10.99% / 15.12%**. Batched decode contributed most. With four callers, throughput rose 16.73% at 512 chunks and p99 worsened 6.48% at four chunks. These timings exclude model inference and device transfers.

[Findings](findings.md) · [All standard and longer runs](server.md) · [Four callers](concurrent.md) · [Time by stage](costs.md) · [Path coverage](coverage.json)

## Original 162 checks

**PASS** against #75 y-step8 (line1) on the original 162 checks. Of these, 74 improved, 88 regressed, worst -8.21%. The largest loss was 16-thread overlapping successful writes per second. All four geometric means improved. Across the 162 checks, all 154 with an archived Python equivalent beat that baseline.

The decode-only stage failed three limits, including overlapping write throughput. Lookup reuse initially failed one packed check. Repeating packed measurements on all four builds left the final verdict unchanged (90 improved, 72 regressed, worst -8.21% with all 21 packed rounds). The two intermediate results and worker tail regressions are reported separately.

[Original decisions](gates.md) · [21 packed rounds](extended/gates.md) · [GC windows](windows.md) · [Single-CPU control](pinned.md) · [Worker replication](workers.md)

|Cumulative change|Seven packed rounds|All 21 packed rounds|Tested patch against #75|
|---|---|---|---|
|Batch decode (line1)|[Full table](decode/tables.md)|[Full table](extended/decode/tables.md)|[Patch](decode.patch.gz)|
|Lookup reuse (line1)|[Full table](keys/tables.md)|[Full table](extended/keys/tables.md)|[Patch](keys.patch.gz)|
|Batch export (line1)|[Full table](frames/tables.md)|[Full table](extended/frames/tables.md)|[Patch](frames.patch.gz)|

Each table includes y-step8 measured in the same rotation, the preceding stage, earlier Python and #59 (line2) controls, and diagnostics outside the 162 checks. Each stage directory also includes comparisons.csv with unrounded values and pairs.csv with the paired observations. The additional 14 rounds affect only the 48 packed rows.

[Initial data](raw/) · [Additional data](extra-packed/) · [Timing schedule](raw/timeline) · [Server samples](server/) · [Longer trials](confirmation/) · [Four callers](concurrent/) · [Pinned CPU](pinned/)
