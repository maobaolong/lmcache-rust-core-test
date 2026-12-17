# Repeated hits

Each run reuses the last stored key with a fresh client and unique request IDs. We omit ten warm-ups and time 100 hits. See the README for timing boundaries.

A is the Python PR. B is Python dev. Values are medians of four run statistics. 🟢 favors A, 🔴 favors B, ⚪ marks a tie. The ratio is larger / smaller. For lower-is-better metrics the percentage is (B − A) / B. For rates it is (A − B) / B. Wins count paired rounds. Percentiles use the CLI nearest rank. We add p95. When there are fewer than 100 samples per run, p99 is the maximum.

## 256 tokens · sequential

|Metric|B · dev|A · PR|A vs B|A wins|
|---|---:|---:|---:|---:|
|Serial hit throughput [req/s ↑]|236.8473|289.7014|🟢 1.22× (+22.32%)|4/4|
|lookup mean [ms ↓]|1.2527|1.2797|🔴 1.02× (-2.15%)|1/4|
|lookup min [ms ↓]|1.1291|1.1365|🔴 1.01× (-0.65%)|2/4|
|lookup max [ms ↓]|2.2650|1.9356|🟢 1.17× (+14.54%)|2/4|
|lookup p50 [ms ↓]|1.2268|1.2442|🔴 1.01× (-1.42%)|0/4|
|lookup p95 [ms ↓]|1.4101|1.4886|🔴 1.06× (-5.56%)|1/4|
|lookup p99 [ms ↓]|1.5979|1.5509|🟢 1.03× (+2.94%)|3/4|
|retrieve mean [ms ↓]|2.3638|1.5601|🟢 1.52× (+34.00%)|4/4|
|retrieve min [ms ↓]|2.2014|1.4302|🟢 1.54× (+35.03%)|4/4|
|retrieve max [ms ↓]|2.6408|2.2729|🟢 1.16× (+13.93%)|2/4|
|retrieve p50 [ms ↓]|2.3595|1.5395|🟢 1.53× (+34.75%)|4/4|
|retrieve p95 [ms ↓]|2.5020|1.7139|🟢 1.46× (+31.50%)|4/4|
|retrieve p99 [ms ↓]|2.5542|2.0110|🟢 1.27× (+21.27%)|4/4|
|GPU-ready mean [ms ↓]|3.6919|2.9321|🟢 1.26× (+20.58%)|4/4|
|GPU-ready min [ms ↓]|3.4196|2.6694|🟢 1.28× (+21.94%)|4/4|
|GPU-ready max [ms ↓]|4.6499|4.0676|🟢 1.14× (+12.52%)|3/4|
|GPU-ready p50 [ms ↓]|3.6770|2.8927|🟢 1.27× (+21.33%)|4/4|
|GPU-ready p95 [ms ↓]|3.9295|3.2332|🟢 1.22× (+17.72%)|4/4|
|GPU-ready p99 [ms ↓]|4.2253|3.5004|🟢 1.21× (+17.15%)|4/4|
|through session release mean [ms ↓]|4.2223|3.4523|🟢 1.22× (+18.24%)|4/4|
|through session release min [ms ↓]|3.9141|3.1530|🟢 1.24× (+19.45%)|4/4|
|through session release max [ms ↓]|5.1932|4.6527|🟢 1.12× (+10.41%)|2/4|
|through session release p50 [ms ↓]|4.1938|3.4117|🟢 1.23× (+18.65%)|4/4|
|through session release p95 [ms ↓]|4.4693|3.8643|🟢 1.16× (+13.54%)|4/4|
|through session release p99 [ms ↓]|4.8942|4.2762|🟢 1.14× (+12.63%)|4/4|

## 1024 tokens · sequential

|Metric|B · dev|A · PR|A vs B|A wins|
|---|---:|---:|---:|---:|
|Serial hit throughput [req/s ↑]|145.7184|173.9534|🟢 1.19× (+19.38%)|4/4|
|lookup mean [ms ↓]|1.3452|1.3364|🟢 1.01× (+0.65%)|3/4|
|lookup min [ms ↓]|1.2155|1.2207|🔴 1.00× (-0.43%)|3/4|
|lookup max [ms ↓]|2.3769|1.6977|🟢 1.40× (+28.57%)|3/4|
|lookup p50 [ms ↓]|1.3047|1.3049|🔴 1.00× (-0.02%)|3/4|
|lookup p95 [ms ↓]|1.5027|1.5085|🔴 1.00× (-0.39%)|3/4|
|lookup p99 [ms ↓]|1.6442|1.6758|🔴 1.02× (-1.92%)|3/4|
|retrieve mean [ms ↓]|4.8223|3.7248|🟢 1.29× (+22.76%)|4/4|
|retrieve min [ms ↓]|4.6946|3.6014|🟢 1.30× (+23.29%)|4/4|
|retrieve max [ms ↓]|6.3795|4.3815|🟢 1.46× (+31.32%)|4/4|
|retrieve p50 [ms ↓]|4.7821|3.6934|🟢 1.29× (+22.77%)|4/4|
|retrieve p95 [ms ↓]|5.0643|3.8766|🟢 1.31× (+23.45%)|4/4|
|retrieve p99 [ms ↓]|5.8101|3.9529|🟢 1.47× (+31.97%)|4/4|
|GPU-ready mean [ms ↓]|6.2780|5.1880|🟢 1.21× (+17.36%)|4/4|
|GPU-ready min [ms ↓]|6.0213|4.9411|🟢 1.22× (+17.94%)|4/4|
|GPU-ready max [ms ↓]|8.1844|5.8751|🟢 1.39× (+28.22%)|3/4|
|GPU-ready p50 [ms ↓]|6.2119|5.1207|🟢 1.21× (+17.57%)|4/4|
|GPU-ready p95 [ms ↓]|6.6758|5.4048|🟢 1.24× (+19.04%)|4/4|
|GPU-ready p99 [ms ↓]|7.3587|5.5932|🟢 1.32× (+23.99%)|4/4|
|through session release mean [ms ↓]|6.8626|5.7493|🟢 1.19× (+16.22%)|4/4|
|through session release min [ms ↓]|6.5112|5.4434|🟢 1.20× (+16.40%)|4/4|
|through session release max [ms ↓]|8.8545|6.4440|🟢 1.37× (+27.22%)|3/4|
|through session release p50 [ms ↓]|6.7667|5.6823|🟢 1.19× (+16.03%)|4/4|
|through session release p95 [ms ↓]|7.4827|6.1051|🟢 1.23× (+18.41%)|4/4|
|through session release p99 [ms ↓]|8.2046|6.4070|🟢 1.28× (+21.91%)|4/4|

## 4096 tokens · sequential

|Metric|B · dev|A · PR|A vs B|A wins|
|---|---:|---:|---:|---:|
|Serial hit throughput [req/s ↑]|58.0632|68.3157|🟢 1.18× (+17.66%)|4/4|
|lookup mean [ms ↓]|1.5986|1.5817|🟢 1.01× (+1.06%)|3/4|
|lookup min [ms ↓]|1.3907|1.3845|🟢 1.00× (+0.45%)|3/4|
|lookup max [ms ↓]|2.7954|2.6235|🟢 1.07× (+6.15%)|2/4|
|lookup p50 [ms ↓]|1.5485|1.5133|🟢 1.02× (+2.27%)|3/4|
|lookup p95 [ms ↓]|1.8373|1.8772|🔴 1.02× (-2.17%)|1/4|
|lookup p99 [ms ↓]|2.1306|2.3560|🔴 1.11× (-10.58%)|1/4|
|retrieve mean [ms ↓]|14.7701|12.2245|🟢 1.21× (+17.23%)|4/4|
|retrieve min [ms ↓]|14.4926|12.0651|🟢 1.20× (+16.75%)|4/4|
|retrieve max [ms ↓]|17.1569|12.6652|🟢 1.35× (+26.18%)|4/4|
|retrieve p50 [ms ↓]|14.6669|12.1951|🟢 1.20× (+16.85%)|4/4|
|retrieve p95 [ms ↓]|15.5305|12.4495|🟢 1.25× (+19.84%)|4/4|
|retrieve p99 [ms ↓]|16.2964|12.5764|🟢 1.30× (+22.83%)|4/4|
|GPU-ready mean [ms ↓]|16.5318|13.9529|🟢 1.18× (+15.60%)|4/4|
|GPU-ready min [ms ↓]|16.1113|13.6233|🟢 1.18× (+15.44%)|4/4|
|GPU-ready max [ms ↓]|18.8298|15.1103|🟢 1.25× (+19.75%)|4/4|
|GPU-ready p50 [ms ↓]|16.4181|13.8990|🟢 1.18× (+15.34%)|4/4|
|GPU-ready p95 [ms ↓]|17.3715|14.3698|🟢 1.21× (+17.28%)|4/4|
|GPU-ready p99 [ms ↓]|18.7355|14.7910|🟢 1.27× (+21.05%)|4/4|
|through session release mean [ms ↓]|17.2226|14.6379|🟢 1.18× (+15.01%)|4/4|
|through session release min [ms ↓]|16.7058|14.2217|🟢 1.17× (+14.87%)|4/4|
|through session release max [ms ↓]|19.7663|16.0494|🟢 1.23× (+18.80%)|4/4|
|through session release p50 [ms ↓]|17.1041|14.5919|🟢 1.17× (+14.69%)|4/4|
|through session release p95 [ms ↓]|18.1047|15.1833|🟢 1.19× (+16.14%)|4/4|
|through session release p99 [ms ↓]|19.5317|15.5387|🟢 1.26× (+20.44%)|4/4|

## 4096 tokens · random

|Metric|B · dev|A · PR|A vs B|A wins|
|---|---:|---:|---:|---:|
|Serial hit throughput [req/s ↑]|57.3173|57.3702|🟢 1.00× (+0.09%)|2/4|
|lookup mean [ms ↓]|1.5894|1.5933|🔴 1.00× (-0.25%)|1/4|
|lookup min [ms ↓]|1.3880|1.4085|🔴 1.01× (-1.48%)|1/4|
|lookup max [ms ↓]|2.9885|2.5955|🟢 1.15× (+13.15%)|3/4|
|lookup p50 [ms ↓]|1.5252|1.5429|🔴 1.01× (-1.16%)|1/4|
|lookup p95 [ms ↓]|1.8039|1.8306|🔴 1.01× (-1.48%)|2/4|
|lookup p99 [ms ↓]|2.3894|1.9643|🟢 1.22× (+17.79%)|4/4|
|retrieve mean [ms ↓]|14.8608|14.7680|🟢 1.01× (+0.62%)|4/4|
|retrieve min [ms ↓]|14.5600|14.4976|🟢 1.00× (+0.43%)|4/4|
|retrieve max [ms ↓]|17.1818|16.2962|🟢 1.05× (+5.15%)|4/4|
|retrieve p50 [ms ↓]|14.7503|14.6944|🟢 1.00× (+0.38%)|4/4|
|retrieve p95 [ms ↓]|15.6662|15.5183|🟢 1.01× (+0.94%)|1/4|
|retrieve p99 [ms ↓]|16.2527|16.0529|🟢 1.01× (+1.23%)|2/4|
|GPU-ready mean [ms ↓]|16.7571|16.7029|🟢 1.00× (+0.32%)|4/4|
|GPU-ready min [ms ↓]|16.3440|16.2762|🟢 1.00× (+0.41%)|3/4|
|GPU-ready max [ms ↓]|18.9575|18.4984|🟢 1.02× (+2.42%)|3/4|
|GPU-ready p50 [ms ↓]|16.6343|16.5810|🟢 1.00× (+0.32%)|3/4|
|GPU-ready p95 [ms ↓]|17.6653|17.6086|🟢 1.00× (+0.32%)|1/4|
|GPU-ready p99 [ms ↓]|18.3096|17.8857|🟢 1.02× (+2.31%)|3/4|
|through session release mean [ms ↓]|17.4467|17.4307|🟢 1.00× (+0.09%)|2/4|
|through session release min [ms ↓]|16.9717|16.8727|🟢 1.01× (+0.58%)|4/4|
|through session release max [ms ↓]|20.0178|19.3961|🟢 1.03× (+3.11%)|3/4|
|through session release p50 [ms ↓]|17.3128|17.3065|🟢 1.00× (+0.04%)|2/4|
|through session release p95 [ms ↓]|18.4464|18.4229|🟢 1.00× (+0.13%)|1/4|
|through session release p99 [ms ↓]|19.2037|18.7620|🟢 1.02× (+2.30%)|3/4|
