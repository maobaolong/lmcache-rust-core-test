# LMCache-driven CPU SHM · four callers

[Protocol](README.md) · [Driver](../../lm_parallel.py) · [Raw reads](concurrent/)

Four trials per build. Each uses four threads, eight warmups per thread and a barrier before 40 reads per thread, with distinct session IDs. 640 samples per revision and size. Median of trial medians and trial rates, pooled nearest-rank p95/p99. The rate includes client construction of keys and destination clears and correctness checks between requests. Individual latency excludes those checks. No adjustment for GC pauses.

|Chunks|Metric|Rust Session (line1)|y-step9 (line1)|Rust Session (line1) vs y-step9 (line1)|
|---|---|---|---|---|
|4|Complete p50 [ms] ↓|7.2591|7.1854|🔴 −1.01× (-1.03%)|
|4|Complete p95 [ms] ↓|8.7408|8.5023|🔴 −1.03× (-2.81%)|
|4|Complete p99 [ms] ↓|9.2734|9.3140|🟢 +1.004× (+0.44%)|
|4|Max [ms] ↓|11.5182|11.2988|🔴 −1.02× (-1.94%)|
|4|Lookup p50 [ms] ↓|1.0798|0.9623|🔴 −1.12× (-12.22%)|
|4|Throughput [reads/s] ↑|544.6355|545.9046|🔴 −1.002× (-0.23%)|
|128|Complete p50 [ms] ↓|40.3885|40.8719|🟢 +1.01× (+1.18%)|
|128|Complete p95 [ms] ↓|43.3614|58.9841|🟢 +1.36× (+26.49%)|
|128|Complete p99 [ms] ↓|45.8092|68.2623|🟢 +1.49× (+32.89%)|
|128|Max [ms] ↓|48.2575|78.9087|🟢 +1.64× (+38.84%)|
|128|Lookup p50 [ms] ↓|0.9342|0.9493|🟢 +1.02× (+1.59%)|
|128|Throughput [reads/s] ↑|97.8642|96.6455|🟢 +1.01× (+1.26%)|
|512|Complete p50 [ms] ↓|141.1450|142.0734|🟢 +1.01× (+0.65%)|
|512|Complete p95 [ms] ↓|155.5143|161.0194|🟢 +1.04× (+3.42%)|
|512|Complete p99 [ms] ↓|246.0016|243.0690|🔴 −1.01× (-1.21%)|
|512|Max [ms] ↓|249.7554|249.4181|🔴 −1.001× (-0.14%)|
|512|Lookup p50 [ms] ↓|1.2736|1.2332|🔴 −1.03× (-3.28%)|
|512|Throughput [reads/s] ↑|27.1788|27.0720|🟢 +1.004× (+0.39%)|
