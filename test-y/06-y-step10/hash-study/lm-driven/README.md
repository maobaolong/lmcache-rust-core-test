# LMCache-driven CPU SHM · Client hashes

[All single-caller results](server.md) · [Four callers](concurrent.md) · [Wire path](probe/native/coverage.json) · [Transfer timing](../../shm-costs.md) · [Reproduction](../../METHOD.md) · [Engine-driven results](../../findings.md)

The client computes packed BLAKE3 hashes outside the timed request. Full (line1) sets native request keys. All implementations disable logging subscribers and the KV event log for this input. In the separate path check all three builds, including [y-step9 (line1)](probe/y9/coverage.json), performed a native lookup, a transfer-batch read and a native finish on all 30 calls. None invoked the new token hasher. Compare across revisions within this input only. The token test has different logging, affinity and flags.

The timed request includes lookup, wait, retrieve into the registered CPU blocks and end_session. The median uses the per-process medians. P95, p99 and max pool all samples within each size. A positive percentage is a saving for the first named build. All copies were checked against the source values.

## Complete reads · 330 reads per size

|Chunks|Latency (ms) ↓|y-step9 (line1)|Native batches (line1)|Rust Session (line1)|Native batches (line1) vs y-step9 (line1)|Rust Session (line1) vs y-step9 (line1)|Rust Session (line1) vs Native batches (line1)|
|---|---|---|---|---|---|---|---|
|4|Complete read p50|2.3266|2.3835|2.3405|🔴 −1.02× (-2.44%)|🔴 −1.01× (-0.60%)|🟢 +1.02× (+1.80%)|
|4|Complete read p95|2.8483|2.7781|2.6868|🟢 +1.03× (+2.47%)|🟢 +1.06× (+5.67%)|🟢 +1.03× (+3.29%)|
|4|Complete read p99|3.2873|3.2458|3.3191|🟢 +1.01× (+1.26%)|🔴 −1.01× (-0.97%)|🔴 −1.02× (-2.26%)|
|4|Complete read max|5.5472|3.5463|5.4317|🟢 +1.56× (+36.07%)|🟢 +1.02× (+2.08%)|🔴 −1.53× (-53.17%)|
|128|Complete read p50|10.8466|10.8800|10.7822|🔴 −1.003× (-0.31%)|🟢 +1.01× (+0.59%)|🟢 +1.01× (+0.90%)|
|128|Complete read p95|11.5919|11.8518|11.7026|🔴 −1.02× (-2.24%)|🔴 −1.01× (-0.95%)|🟢 +1.01× (+1.26%)|
|128|Complete read p99|12.0379|12.2793|12.5301|🔴 −1.02× (-2.01%)|🔴 −1.04× (-4.09%)|🔴 −1.02× (-2.04%)|
|128|Complete read max|13.8304|13.7424|15.7515|🟢 +1.01× (+0.64%)|🔴 −1.14× (-13.89%)|🔴 −1.15× (-14.62%)|
|512|Complete read p50|37.2327|37.1696|37.6228|🟢 +1.002× (+0.17%)|🔴 −1.01× (-1.05%)|🔴 −1.01× (-1.22%)|
|512|Complete read p95|40.2972|40.9332|42.4971|🔴 −1.02× (-1.58%)|🔴 −1.05× (-5.46%)|🔴 −1.04× (-3.82%)|
|512|Complete read p99|129.5196|127.0963|133.3571|🟢 +1.02× (+1.87%)|🔴 −1.03× (-2.96%)|🔴 −1.05× (-4.93%)|
|512|Complete read max|141.8238|137.4594|141.3069|🟢 +1.03× (+3.08%)|🟢 +1.004× (+0.36%)|🔴 −1.03× (-2.80%)|

## Complete reads · 1,800 reads per size

|Chunks|Latency (ms) ↓|y-step9 (line1)|Native batches (line1)|Rust Session (line1)|Native batches (line1) vs y-step9 (line1)|Rust Session (line1) vs y-step9 (line1)|Rust Session (line1) vs Native batches (line1)|
|---|---|---|---|---|---|---|---|
|4|Complete read p50|2.3920|2.2994|2.3188|🟢 +1.04× (+3.87%)|🟢 +1.03× (+3.06%)|🔴 −1.01× (-0.84%)|
|4|Complete read p95|2.6744|2.6413|2.6601|🟢 +1.01× (+1.24%)|🟢 +1.01× (+0.54%)|🔴 −1.01× (-0.71%)|
|4|Complete read p99|2.9410|2.8248|2.8548|🟢 +1.04× (+3.95%)|🟢 +1.03× (+2.93%)|🔴 −1.01× (-1.06%)|
|4|Complete read max|8.3296|3.8439|4.5830|🟢 +2.17× (+53.85%)|🟢 +1.82× (+44.98%)|🔴 −1.19× (-19.23%)|
|128|Complete read p50|10.7181|10.6309|10.8674|🟢 +1.01× (+0.81%)|🔴 −1.01× (-1.39%)|🔴 −1.02× (-2.23%)|
|128|Complete read p95|11.5942|11.6258|11.7275|🔴 −1.003× (-0.27%)|🔴 −1.01× (-1.15%)|🔴 −1.01× (-0.87%)|
|128|Complete read p99|12.8594|12.4980|13.1029|🟢 +1.03× (+2.81%)|🔴 −1.02× (-1.89%)|🔴 −1.05× (-4.84%)|
|128|Complete read max|16.8964|17.5386|16.6431|🔴 −1.04× (-3.80%)|🟢 +1.02× (+1.50%)|🟢 +1.05× (+5.11%)|
|512|Complete read p50|37.1557|37.2084|37.0550|🔴 −1.001× (-0.14%)|🟢 +1.003× (+0.27%)|🟢 +1.004× (+0.41%)|
|512|Complete read p95|39.9740|40.1309|39.9637|🔴 −1.004× (-0.39%)|🟢 +1.0003× (+0.03%)|🟢 +1.004× (+0.42%)|
|512|Complete read p99|126.3642|126.5071|123.8050|🔴 −1.001× (-0.11%)|🟢 +1.02× (+2.03%)|🟢 +1.02× (+2.14%)|
|512|Complete read max|147.1306|152.0673|150.9721|🔴 −1.03× (-3.36%)|🔴 −1.03× (-2.61%)|🟢 +1.01× (+0.72%)|

## Four callers · Full (line1)

|Chunks|Metric|Rust Session (line1)|y-step9 (line1)|Rust Session (line1) vs y-step9 (line1)|
|---|---|---|---|---|
|4|Throughput [reads/s] ↑|544.6355|545.9046|🔴 −1.002× (-0.23%)|
|128|Throughput [reads/s] ↑|97.8642|96.6455|🟢 +1.01× (+1.26%)|
|512|Throughput [reads/s] ↑|27.1788|27.0720|🟢 +1.004× (+0.39%)|
