# One-caller token STORE · 256 tokens

The first comparison contained one 1.434 ms submission among 20 final samples. Its nearest-rank p99 equals the maximum. This client interval includes event export, RPC submission and future bookkeeping. It does not measure the time in select. The follow-up repeats this case in ABBA order with 128 writes per process. The two populations stay separate.

|Run|Samples per variant|Metric|#78|#80|#80 vs #78|
|---|---|---|---|---|---|
|Original|20|GPU ready p50 [ms] ↓|2.5923|2.56703|🟢 +1.01× (+0.98%)|
|Original|20|GPU ready p95 [ms] ↓|2.67501|2.75737|🔴 −1.03× (-3.08%)|
|Original|20|GPU ready p99 [ms] ↓|2.6865|3.7742|🔴 −1.40× (-40.49%)|
|Original|20|GPU ready max [ms] ↓|2.6865|3.7742|🔴 −1.40× (-40.49%)|
|Original|20|Submit p50 [ms] ↓|0.28115|0.291255|🔴 −1.04× (-3.59%)|
|Original|20|Submit p95 [ms] ↓|0.328639|0.439027|🔴 −1.34× (-33.59%)|
|Original|20|Submit p99 [ms] ↓|0.332251|1.43437|🔴 −4.32× (-331.71%)|
|Original|20|Submit max [ms] ↓|0.332251|1.43437|🔴 −4.32× (-331.71%)|
|Original|20|Completion + sync p50 [ms] ↓|2.30842|2.28253|🟢 +1.01× (+1.12%)|
|Original|20|Completion + sync p95 [ms] ↓|2.4065|2.42052|🔴 −1.01× (-0.58%)|
|Original|20|Completion + sync p99 [ms] ↓|2.41531|2.43536|🔴 −1.01× (-0.83%)|
|Original|20|Completion + sync max [ms] ↓|2.41531|2.43536|🔴 −1.01× (-0.83%)|
|Original|20|Complete p50 [ms] ↓|3.15051|3.15603|🔴 −1.002× (-0.18%)|
|Original|20|Complete p95 [ms] ↓|3.37998|3.4369|🔴 −1.02× (-1.68%)|
|Original|20|Complete p99 [ms] ↓|3.4797|4.40357|🔴 −1.27× (-26.55%)|
|Original|20|Complete max [ms] ↓|3.4797|4.40357|🔴 −1.27× (-26.55%)|
|Original|20|Throughput [requests/s] ↑|314.544|308.535|🔴 −1.02× (-1.91%)|
|Original|20|Payload rate [GiB/s] ↑|11.0582|10.8469|🔴 −1.02× (-1.91%)|
|Repeat|256|GPU ready p50 [ms] ↓|2.57822|2.54514|🟢 +1.01× (+1.28%)|
|Repeat|256|GPU ready p95 [ms] ↓|2.76234|2.71971|🟢 +1.02× (+1.54%)|
|Repeat|256|GPU ready p99 [ms] ↓|3.78745|2.89111|🟢 +1.31× (+23.67%)|
|Repeat|256|GPU ready max [ms] ↓|4.27792|3.27426|🟢 +1.31× (+23.46%)|
|Repeat|256|Submit p50 [ms] ↓|0.285548|0.286208|🔴 −1.002× (-0.23%)|
|Repeat|256|Submit p95 [ms] ↓|0.319139|0.31818|🟢 +1.003× (+0.30%)|
|Repeat|256|Submit p99 [ms] ↓|0.380652|0.363441|🟢 +1.05× (+4.52%)|
|Repeat|256|Submit max [ms] ↓|1.44618|0.761367|🟢 +1.90× (+47.35%)|
|Repeat|256|Completion + sync p50 [ms] ↓|2.29928|2.26028|🟢 +1.02× (+1.70%)|
|Repeat|256|Completion + sync p95 [ms] ↓|2.46204|2.40299|🟢 +1.02× (+2.40%)|
|Repeat|256|Completion + sync p99 [ms] ↓|3.22398|2.57936|🟢 +1.25× (+19.99%)|
|Repeat|256|Completion + sync max [ms] ↓|3.74147|2.99495|🟢 +1.25× (+19.95%)|
|Repeat|256|Complete p50 [ms] ↓|3.14248|3.14979|🔴 −1.002× (-0.23%)|
|Repeat|256|Complete p95 [ms] ↓|3.63925|3.52201|🟢 +1.03× (+3.22%)|
|Repeat|256|Complete p99 [ms] ↓|4.43265|3.94564|🟢 +1.12× (+10.99%)|
|Repeat|256|Complete max [ms] ↓|4.88221|4.71433|🟢 +1.04× (+3.44%)|
|Repeat|256|Throughput [requests/s] ↑|312.644|313.852|🟢 +1.004× (+0.39%)|
|Repeat|256|Payload rate [GiB/s] ↑|10.9914|11.0339|🟢 +1.004× (+0.39%)|
