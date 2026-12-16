# Shared client with four callers

[Protocol](README.md) · [Driver](concurrent_reads.py) · [Raw reads](concurrent/)

Four trials per build. Each uses four threads, eight warmups per thread and a barrier before 40 reads per thread, with distinct session IDs. 640 samples per revision and size. Median of trial medians and trial rates, pooled nearest-rank p95/p99. The rate includes client construction of keys and correctness checks between requests. Individual latency excludes those checks. No adjustment for GC pauses.

|Chunks|Metric|Batch export (line1)|y-step8 (line1)|Batch export (line1) vs y-step8 (line1)|
|---|---|---|---|---|
|4|Complete p50 [ms] ↓|7.1821|7.3262|🟢 +1.02× (+1.97%)|
|4|Complete p95 [ms] ↓|9.0951|8.6833|🔴 −1.05× (-4.74%)|
|4|Complete p99 [ms] ↓|10.1659|9.5470|🔴 −1.06× (-6.48%)|
|4|Max [ms] ↓|11.7463|10.6128|🔴 −1.11× (-10.68%)|
|4|Lookup p50 [ms] ↓|2.9530|2.8437|🔴 −1.04× (-3.84%)|
|4|Throughput [reads/s] ↑|550.1467|536.1164|🟢 +1.03× (+2.62%)|
|128|Complete p50 [ms] ↓|16.6150|17.2731|🟢 +1.04× (+3.81%)|
|128|Complete p95 [ms] ↓|21.7399|27.7492|🟢 +1.28× (+21.66%)|
|128|Complete p99 [ms] ↓|101.8932|112.8910|🟢 +1.11× (+9.74%)|
|128|Max [ms] ↓|105.7835|122.8688|🟢 +1.16× (+13.91%)|
|128|Lookup p50 [ms] ↓|5.8590|5.9228|🟢 +1.01× (+1.08%)|
|128|Throughput [reads/s] ↑|207.4348|191.0831|🟢 +1.09× (+8.56%)|
|512|Complete p50 [ms] ↓|42.9629|50.4655|🟢 +1.17× (+14.87%)|
|512|Complete p95 [ms] ↓|143.1498|170.5866|🟢 +1.19× (+16.08%)|
|512|Complete p99 [ms] ↓|182.2972|214.0613|🟢 +1.17× (+14.84%)|
|512|Max [ms] ↓|201.0721|248.2277|🟢 +1.23× (+19.00%)|
|512|Lookup p50 [ms] ↓|14.1704|14.4745|🟢 +1.02× (+2.10%)|
|512|Throughput [reads/s] ↑|59.4030|50.8887|🟢 +1.17× (+16.73%)|
