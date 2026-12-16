# LMCache Rust Core tests

CPU-only runs on yotta-26. Each folder contains its full comparison, measurements and raw data. Both counts below cover the 58 core ObjectKey metrics. Open a report for production paths, tail latency, memory and worker diagnostics.

|Report|What changed|Wins vs Python|Losses >10% vs #42 (line1)|
|---|---|---|---|
|[x-step8 (line1)](01-x-step8/) · [PR](https://github.com/maobaolong/LMCache/pull/69)|Acceptance against the previous Step 7|58/58|0|

[How to reproduce](METHOD.md) · [Run order](timeline.csv) · [x-step8 investigation](01-x-step8/ANALYSIS.md) · [Issue #54](https://github.com/maobaolong/LMCache/issues/54)
