# y-step10 (line1) · Server read results on yotta-26

[Protocol and reproduction](METHOD.md) · [Base PR #76](https://github.com/maobaolong/LMCache/pull/76) · [Final implementation](https://github.com/maobaolong/LMCache/commit/697c019bce86285b6c97e66c2ecaff618097a2fd) · [Tracking issue #54](https://github.com/maobaolong/LMCache/issues/54)

**The two changes accelerated engine-driven inline reads. LMCache-driven CPU SHM saw no consistent improvement. The original 162-check run failed. The same-core comparison passed.** No GPU was used.

## Standard Full Server · complete read p50

Compare the final revision with y-step9 (line1) within each workload. Positive saves time. The client-hash configuration uses different flags and CPUs. See each link for p95, p99, worst readings, longer confirmations, four callers, intermediate builds and fresh Python controls.

|Workload|Chunks|y-step9 (line1) ms ↓|Rust Session (line1) ms ↓|Rust Session (line1) vs y-step9 (line1)|
|---|---|---|---|---|
|[Engine-driven inline](findings.md)|4|2.6875|2.2195|🟢 +1.21× (+17.41%)|
|[Engine-driven inline](findings.md)|128|5.0022|3.2818|🟢 +1.52× (+34.39%)|
|[Engine-driven inline](findings.md)|512|13.0567|8.0016|🟢 +1.63× (+38.72%)|
|[LMCache-driven tokens](lm-driven/README.md)|4|2.6684|2.8633|🔴 −1.07× (-7.30%)|
|[LMCache-driven tokens](lm-driven/README.md)|128|13.1330|13.4382|🔴 −1.02× (-2.32%)|
|[LMCache-driven tokens](lm-driven/README.md)|512|43.2412|44.0038|🔴 −1.02× (-1.76%)|
|[LMCache-driven hashes](hash-study/lm-driven/README.md)|4|2.3266|2.3405|🔴 −1.01× (-0.60%)|
|[LMCache-driven hashes](hash-study/lm-driven/README.md)|128|10.8466|10.7822|🟢 +1.01× (+0.59%)|
|[LMCache-driven hashes](hash-study/lm-driven/README.md)|512|37.2327|37.6228|🔴 −1.01× (-1.05%)|

The [inline trace](costs.md) shows the effect of carrying native batches and computing rolling prefixes in Rust. The [CPU SHM trace](shm-costs.md) instead spends 63.78% of the final 512-chunk token read and 90.85% of the client-hash read in the CPU transfer routine. These are shares of separate traced means.

## All 162 manager checks

|Comparison|Native batches (line1)|Rust Session (line1)|Final vs y-step9 (line1)|
|---|---|---|---|
|[Original](gates.md)|[FAIL](batch/tables.md)|[FAIL](native/tables.md)|75 wins, 87 losses, 10 below −10%, worst −29.89%|
|[Expanded, original CPU mask](extended/gates.md)|[FAIL](extended/batch/tables.md)|[FAIL](extended/native/tables.md)|60 wins, 102 losses, 3 below −10%, worst −19.83%|
|[Six orders, production control](order-control/gates.md)|[PASS](order-control/batch/tables.md)|[FAIL](order-control/native/tables.md)|56 wins, 106 losses, 2 below −10%, worst −10.96%|
|[Each CPU matched across revisions](matched/gates.md)|[PASS](matched/batch/tables.md)|[PASS](matched/native/tables.md)|72 wins, 90 losses, none below −10%, worst −8.45%|

[What failed and how it was checked](sensitivity.md) · [Every StorageManager trial](placement.csv) · [Per-worker results](workers.md) · [GC windows](windows.md) · [Rejected pilots](discovery/README.md).

Both changes beat the archived Python manager on all 154 comparable checks. Eight have no Python equivalent. The final build beat #59 (line2) on 161/162, losing 2.55% on single-thread overlapping read throughput. These controls were recorded earlier. The CLI experiments use fresh Python controls.

## Correctness

The [Linux suite](raw/native.txt) passed 719 tests with nine skips. [Additional tests](raw/native-more.txt) passed 157 with one skip. The selections overlap. [CLI path counts and 12 lifecycle comparisons](verify_paths.py), [1,792 session transitions](raw/parity.txt) and [existing manager definitions](raw/api-parity.txt) were checked separately. This does not validate GPU execution, cross-host transfers or inference latency.
