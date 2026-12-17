# Y series · CPU and GPU validation

[#79 (line1) without GPU block coalescing](14-native-token-abde/) · Ali H200. On token IDs with GPU IPC, #79 won 96/108 metrics vs each of Python and #75. All 12 losses were single-caller tail latencies. Both controls and all 324 comparisons are included.

[y-step11 · GIL audit and Server reads and writes](13-y-step11/) · On Ali H200, 512-position select sped up 20.99×. Server results were mixed. Two of 162 L1 checks missed the regression limit.

[Python-only direct GPU reads vs upstream dev](12-dev-nhd/) · On one Ali H200, contiguous warm retrieve p50 fell 16.79–26.24%. Random allocation was flat. Includes the stock CLI and repeated-hit measurements.

[Matched GPU block coalescing · #79 (line1) vs Python](11-gpu-block-coalescing/) · With coalescing enabled for both, #79 won 94/108 metrics and all six throughput cases. GPU-ready p50 was slightly slower on two large four-caller workloads. [Full table](11-gpu-block-coalescing/combined.md).

[Earlier native token reads · #79 (line1) on #75](10-native-token/) · Ali H200. Only #79 coalesced blocks in this 108/108 comparison with Python. GPU-ready p50 fell 19.54–40.39%. Inline won 61/108 and client hashes won 101/108. [Stage comparisons](10-native-token/scorecard.md).

[GPU-ready reads · #75 (line1) on Ali H200](09-gpu-transfer/) · CUDA IPC vs inline, with matched Python controls. Both modes write Qwen3-8B-shaped GPU pages. Inline took 27.32–116.31× as long at p50 for #75 Full (line1).

[Paired transfer modes · #75 (line1) on Ali H200](08-transfer-modes/) · CPU 44–51, Python controls and 56,040 reads. Inline delivery had lower p50 for 128 and 512 chunks. Server-driven reads include paged placement.

[y-step10 (line1) · two Server transfer modes](06-y-step10/) · At 512 chunks, inline p50 fell 38.72% vs #76. CPU SHM token p50 rose 1.76%. [Original manager run](06-y-step10/gates.md) failed 10 checks and [expanded run](06-y-step10/extended/gates.md) failed three. [Same-core comparison](06-y-step10/matched/gates.md) passed. [Reproduce](06-y-step10/METHOD.md).

[LMCache-driven RPC · Ali H200 host, CPU only](07-lmcache-driven/) · #75 vs #76 and Python. Token requests used lists. Client hashes enabled native batch reads with compatible subscriber settings. Keep #75 as the Core baseline.

## Yotta-26

[y-step9 (line1) · Server read optimization](05-y-step9/) · **PASS** vs #75. Across 162 checks, 74 improved, 88 regressed, worst -8.21%. [Full Server](05-y-step9/findings.md) reduced warm read p50 by 3.91%, 13.72% and 16.01% at 4, 128 and 512 chunks. [Stage gates](05-y-step9/gates.md) · [Long-tail checks](05-y-step9/workers.md) · [Replay](05-y-step9/METHOD.md).

[Server refactor retest](04-recheck/) · **PASS after [17 inline pairs](04-recheck/tuned/confirmation/tables.md)**. Of 162 checks, 74 improved and 88 regressed against pre-refactor y-step8 (line1), worst −8.93%. Both earlier failures remain visible. [Reader handoff](04-recheck/tuned/) · [Server read breakdown](04-recheck/tuned/profile/).

[Standard Server integration and gRPC read latency](03-server/README.md) covers the updated #70–75. The original tables below describe earlier revisions.

[Findings and regressions](FINDINGS.md) · [Protocol, revisions and replay](METHOD.md) · [All blocks](BLOCKS.md) · [GC windows](GC.md) · [Controls](controls/raw/) · [Diagnostics](diagnostic/) · [Issue #54](https://github.com/maobaolong/LMCache/issues/54)

|Report (A)|Question|Gate|Wins vs Python|Wins vs paired x-step8 (line1)|Losses >10% vs paired x-step8 (line1)|Lowest change vs paired x-step8 (line1)|
|---|---|---|---|---|---|---|
|[1a · Initial y-step7 (line1)](01-split/)|Reassign the original optimizations|FAIL|154/154|93/162|2|write overlapping 16T keys_per_s (-12.406%)|
|[1b · y-step7 (line1)](01-y-step7/)|Reuse validated write order|PASS|154/154|48/162|0|overlapping views mean_ms (-9.992%)|
|[2 · y-step8 (line1)](02-y-step8/)|Share storage, controller and MP lifecycles|PASS|154/154|77/162|0|overlapping views mean_ms (-6.524%)|

Counts cover 58 core ObjectKey, 40 storage, 16 inline CPU copy and 48 packed metrics. Python lacks eight ordered-read timings. The gate permits small regressions. Reports also include memory, GC, worker fairness, outliers and all missing comparisons.

## Geometric means · improvement of A against B

|A|B|Read throughput|Write throughput|Successful writes/s|Batch latency|
|---|---|---|---|---|---|
|Initial y-step7 (line1)|x-step8 (line1)|+0.09%|-1.66%|-1.53%|+0.49%|
|Initial y-step7 (line1)|Python|+680.81%|+309.05%|+305.30%|+80.72%|
|Initial y-step7 (line1)|#59 (line2)|+32.01%|+87.78%|+85.74%|+24.44%|
|Initial y-step7 (line1)|#63 (line1)|+3.39%|+27.64%|+27.68%|+0.20%|
|y-step7 (line1)|x-step8 (line1)|+0.70%|+4.09%|+3.88%|+0.61%|
|y-step7 (line1)|Python|+676.41%|+324.56%|+319.71%|+80.51%|
|y-step7 (line1)|#59 (line2)|+31.27%|+94.90%|+92.34%|+23.63%|
|y-step7 (line1)|#63 (line1)|+2.80%|+32.48%|+32.22%|-0.87%|
|y-step8 (line1)|x-step8 (line1)|-0.70%|+1.86%|+1.95%|+0.15%|
|y-step8 (line1)|Python|+671.75%|+321.28%|+317.15%|+80.57%|
|y-step8 (line1)|#59 (line2)|+30.48%|+93.40%|+91.17%|+23.84%|
|y-step8 (line1)|#63 (line1)|+2.19%|+31.46%|+31.41%|-0.59%|

Each measurement phase uses its own alternating x-step8 control. The same host can produce different GC timing and tail behavior even for identical code. Additional blocks were triggered by threshold misses. The observed medians do not establish an equivalence bound.
