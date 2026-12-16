# LMCache Rust Core tests

The [Y series](test-y/) compares the initial split, the write-order update and the architecture refactor against paired x-step8 (line1) runs. [Reproduce the two rounds](test-y/METHOD.md).

## X series

CPU-only runs on yotta-26. Each folder contains its full comparison, measurements and raw data. Both counts below cover the 58 core ObjectKey metrics. Open a report for production paths, tail latency, memory and worker diagnostics.

|Report|What changed|Wins vs Python|Losses >10% vs #42 (line1)|
|---|---|---|---|
|[x-step8 (line1)](01-x-step8/) · [PR](https://github.com/maobaolong/LMCache/pull/69)|Acceptance against the previous Step 7|58/58|0|
|[x-step3 (line1)](02-x-step3/) · [PR](https://github.com/maobaolong/LMCache/pull/64)|Independent leases, staging and an explicit Python LRU listener|46/58|54|
|[x-step4 (line1)](03-x-step4/) · [PR](https://github.com/maobaolong/LMCache/pull/65)|Opt-in factory and native LRU|55/58|42|
|[x-step5 (line1)](04-x-step5/) · [PR](https://github.com/maobaolong/LMCache/pull/66)|Store and prefetch state|55/58|41|
|[x-step6 (line1)](05-x-step6/) · [PR](https://github.com/maobaolong/LMCache/pull/67)|Placement, owner mapping and ordered views|55/58|41|
|[x-step7 (line1)](06-x-step7/) · [PR](https://github.com/maobaolong/LMCache/pull/68)|Multiprocess packed requests and transfer ownership|55/58|41|

[How to reproduce](METHOD.md) · [Run order](timeline.csv) · [x-step8 investigation](01-x-step8/ANALYSIS.md) · [Issue #54](https://github.com/maobaolong/LMCache/issues/54)
