# LMCache-driven CPU SHM · four callers

[Protocol](README.md) · [Driver](../lm_parallel.py) · [Raw reads](concurrent/)

Four trials per build. Each uses four threads, eight warmups per thread and a barrier before 40 reads per thread, with distinct session IDs. 640 samples per revision and size. Median of trial medians and trial rates, pooled nearest-rank p95/p99. The rate includes client construction of keys and destination clears and correctness checks between requests. Individual latency excludes those checks. No adjustment for GC pauses.

|Chunks|Metric|Rust Session (line1)|y-step9 (line1)|Rust Session (line1) vs y-step9 (line1)|
|---|---|---|---|---|
|4|Complete p50 [ms] ↓|9.3875|9.3005|🔴 −1.01× (-0.94%)|
|4|Complete p95 [ms] ↓|10.6898|10.4896|🔴 −1.02× (-1.91%)|
|4|Complete p99 [ms] ↓|11.4378|11.5825|🟢 +1.01× (+1.25%)|
|4|Max [ms] ↓|13.2879|13.3550|🟢 +1.01× (+0.50%)|
|4|Lookup p50 [ms] ↓|1.5395|1.4153|🔴 −1.09× (-8.77%)|
|4|Throughput [reads/s] ↑|420.9283|425.6753|🔴 −1.01× (-1.12%)|
|128|Complete p50 [ms] ↓|52.7845|52.0440|🔴 −1.01× (-1.42%)|
|128|Complete p95 [ms] ↓|60.5992|60.1338|🔴 −1.01× (-0.77%)|
|128|Complete p99 [ms] ↓|144.0860|139.4064|🔴 −1.03× (-3.36%)|
|128|Max [ms] ↓|146.8440|147.7335|🟢 +1.01× (+0.60%)|
|128|Lookup p50 [ms] ↓|2.1270|2.1032|🔴 −1.01× (-1.13%)|
|128|Throughput [reads/s] ↑|69.9621|70.8177|🔴 −1.01× (-1.21%)|
|512|Complete p50 [ms] ↓|178.3974|178.9548|🟢 +1.003× (+0.31%)|
|512|Complete p95 [ms] ↓|272.6105|271.0629|🔴 −1.01× (-0.57%)|
|512|Complete p99 [ms] ↓|279.0144|278.4100|🔴 −1.002× (-0.22%)|
|512|Max [ms] ↓|327.5968|285.6192|🔴 −1.15× (-14.70%)|
|512|Lookup p50 [ms] ↓|3.6319|3.6543|🟢 +1.01× (+0.61%)|
|512|Throughput [reads/s] ↑|19.5855|19.5372|🟢 +1.002× (+0.25%)|
