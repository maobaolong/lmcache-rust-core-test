# LMCache-driven RPC reads on Ali H200 · CPU only

[Issue #77](https://github.com/maobaolong/LMCache/issues/77) · [Summary and paired wins](summary.md) · [All metrics](tables.md) · [Path verification](coverage.md) · [Protocol and replay](METHOD.md) · [Raw data](raw/)

**Keep #75 as the Rust Core baseline.** At 512 chunks the [inline transfer study](../05-y-step9/server.md) saw a 16.01% reduction in complete read p50 for #76 vs #75. Here the longer CPU SHM runs showed 2.22% with token IDs and 0.45% with client hashes. Both favored #76 in all four pairs. The smaller gains leave #76 as a Server experiment.

## Full Server · complete warm read p50

Each Python comparison uses that revision's own Python backend. Positive means a shorter read. Token requests use normal logging and KV event settings. Hash requests use precomputed client hashes and turn off both logging subscribers and the KV event log for every backend. Compare builds within a row.

|Input|Callers|Chunks|#75 vs Python|#76 vs Python|#76 vs #75|
|---|---:|---:|---:|---:|---:|
|token|1|4|-6.14%|-7.39%|-0.72%|
|token|1|128|+0.05%|-1.93%|+1.17%|
|token|1|512|-2.98%|-1.82%|+2.36%|
|token|4|4|-8.23%|-7.01%|-0.28%|
|token|4|128|-1.73%|-1.96%|+0.69%|
|token|4|512|-1.37%|-0.30%|+0.97%|
|hash|1|4|+14.44%|+15.02%|-1.73%|
|hash|1|128|+16.00%|+15.40%|+1.01%|
|hash|1|512|+14.49%|+13.89%|-0.05%|
|hash|4|4|+17.32%|+18.23%|-0.04%|
|hash|4|128|+18.67%|+19.01%|+0.74%|
|hash|4|512|+15.95%|+16.14%|+0.56%|

The longer single-caller runs favored #76 by 5.99%, 2.10% and 2.22% for tokens and 2.43%, 0.76% and 0.45% for hashes at 4, 128 and 512 chunks. The four-chunk p50 direction changed from the shorter runs. At four chunks #76 also lost 10.52% on single-caller hash p99 and 7.85% on four-caller token p99 in the main study.

## What the Server actually did

- Token requests used lists on both builds. #76 reused lookup hashes in every probed token read. The [inline export](https://github.com/maobaolong/LMCache/blob/4323e4a2e24ae9ba6904ef1e2854de6246f7a95a/lmcache/v1/multiprocess/modules/server_transfer.py#L484-L495) and client tensor decoder do not participate in this transfer protocol.
- With client hashes, Full used [native lookup](https://github.com/maobaolong/LMCache/blob/bac1199e7b969ba7e966398c68b2906c000c2d10/lmcache/v1/multiprocess/modules/lookup.py#L421-L437) and RustTransferBatch in every probed read. At 512 chunks the CPU object group transfer accounted for **91.04%** of the traced mean for #75 and **91.12%** for #76. The corresponding token shares were **66.12%** and **66.33%**. These shares include object handling, scheduling inside the transfer function and copying.
- All 27,240 primary reads and 14,400 longer confirmation reads checked exact contents, full hits and quiescence after each size. The [full results](tables.md) include lookup latency, complete latency, throughput, tails, the isolated Rust L1 option, the longer confirmation and a separate 1,920-read control for a startup warning. [Worker status](raw/servers.csv) records the affected trials.
- These results apply to a single host with CPU SHM. They do not establish CUDA IPC cost, GPU throughput, model latency or vLLM TTFT. A GPU end-to-end study should exercise both input types and confirm the active transfer path before adopting #76.
