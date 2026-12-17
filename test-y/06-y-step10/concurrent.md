# Shared client with four callers

[Protocol](README.md) · [Driver](concurrent_reads.py) · [Raw reads](concurrent/)

Four trials per build. Each uses four threads, eight warmups per thread and a barrier before 40 reads per thread, with distinct session IDs. 640 samples per revision and size. Median of trial medians and trial rates, pooled nearest-rank p95/p99. The rate includes client construction of keys and correctness checks between requests. Individual latency excludes those checks. No adjustment for GC pauses.

|Chunks|Metric|Rust Session (line1)|y-step9 (line1)|Rust Session (line1) vs y-step9 (line1)|
|---|---|---|---|---|
|4|Complete p50 [ms] ↓|4.7201|6.5628|🟢 +1.39× (+28.08%)|
|4|Complete p95 [ms] ↓|5.5792|7.8903|🟢 +1.41× (+29.29%)|
|4|Complete p99 [ms] ↓|6.0696|8.7365|🟢 +1.44× (+30.53%)|
|4|Max [ms] ↓|6.2534|10.3138|🟢 +1.65× (+39.37%)|
|4|Lookup p50 [ms] ↓|1.7170|2.7098|🟢 +1.58× (+36.64%)|
|4|Throughput [reads/s] ↑|828.6859|595.0997|🟢 +1.39× (+39.25%)|
|128|Complete p50 [ms] ↓|9.6886|14.8582|🟢 +1.53× (+34.79%)|
|128|Complete p95 [ms] ↓|13.9513|19.8894|🟢 +1.43× (+29.86%)|
|128|Complete p99 [ms] ↓|15.8866|94.7134|🟢 +5.96× (+83.23%)|
|128|Max [ms] ↓|19.3841|97.7952|🟢 +5.05× (+80.18%)|
|128|Lookup p50 [ms] ↓|1.7738|5.3202|🟢 +3.00× (+66.66%)|
|128|Throughput [reads/s] ↑|353.0105|230.0776|🟢 +1.53× (+53.43%)|
|512|Complete p50 [ms] ↓|26.5277|39.8136|🟢 +1.50× (+33.37%)|
|512|Complete p95 [ms] ↓|64.6458|127.3880|🟢 +1.97× (+49.25%)|
|512|Complete p99 [ms] ↓|92.0096|166.5510|🟢 +1.81× (+44.76%)|
|512|Max [ms] ↓|99.5668|185.9560|🟢 +1.87× (+46.46%)|
|512|Lookup p50 [ms] ↓|1.8200|12.9565|🟢 +7.12× (+85.95%)|
|512|Throughput [reads/s] ↑|110.6800|63.9128|🟢 +1.73× (+73.17%)|
