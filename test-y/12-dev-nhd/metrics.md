# All LMCache Server benchmark metrics

Each of the 32 runs completed 4 cold/warm pairs. All 128 pairs passed each check. Each of the four operations has one latency sample per pair.

`checksum_available`, `checksum_match`, `cold_full_miss`, `cold_lookup_succeeded`, `cold_store_succeeded`, `warm_full_hit`, `warm_lookup_succeeded`, `warm_retrieve_succeeded`

A is the Python PR. B is Python dev. Values are medians of four run statistics. 🟢 favors A, 🔴 favors B, ⚪ marks a tie. The ratio is larger / smaller. For lower-is-better metrics the percentage is (B − A) / B. For rates it is (A − B) / B. Wins count paired rounds. Percentiles use the CLI nearest rank. We add p95. When there are fewer than 100 samples per run, p99 is the maximum.

## 256 tokens · sequential

|Metric|B · dev|A · PR|A vs B|A wins|
|---|---:|---:|---:|---:|
|Loop [s ↓]|1.7720|1.7822|🔴 1.01× (-0.57%)|1/4|
|Cold + warm pairs [pairs/s ↑]|2.2578|2.2455|🔴 1.01× (-0.55%)|1/4|
|cold.lookup mean [ms ↓]|1.5057|1.5191|🔴 1.01× (-0.89%)|1/4|
|cold.lookup min [ms ↓]|1.2670|1.2876|🔴 1.02× (-1.62%)|1/4|
|cold.lookup max [ms ↓]|2.0292|2.0382|🔴 1.00× (-0.44%)|1/4|
|cold.lookup p50 [ms ↓]|1.3063|1.3368|🔴 1.02× (-2.34%)|2/4|
|cold.lookup p95 [ms ↓]|2.0292|2.0382|🔴 1.00× (-0.44%)|1/4|
|cold.lookup p99 [ms ↓]|2.0292|2.0382|🔴 1.00× (-0.44%)|1/4|
|cold.store mean [ms ↓]|3.2144|3.3543|🔴 1.04× (-4.35%)|0/4|
|cold.store min [ms ↓]|2.8283|2.8317|🔴 1.00× (-0.12%)|3/4|
|cold.store max [ms ↓]|3.9218|4.5047|🔴 1.15× (-14.86%)|0/4|
|cold.store p50 [ms ↓]|2.9734|2.9785|🔴 1.00× (-0.17%)|3/4|
|cold.store p95 [ms ↓]|3.9218|4.5047|🔴 1.15× (-14.86%)|0/4|
|cold.store p99 [ms ↓]|3.9218|4.5047|🔴 1.15× (-14.86%)|0/4|
|warm.lookup mean [ms ↓]|1.4386|1.5249|🔴 1.06× (-6.00%)|2/4|
|warm.lookup min [ms ↓]|1.3218|1.3102|🟢 1.01× (+0.88%)|1/4|
|warm.lookup max [ms ↓]|1.7050|1.8330|🔴 1.08× (-7.51%)|2/4|
|warm.lookup p50 [ms ↓]|1.3893|1.4706|🔴 1.06× (-5.85%)|1/4|
|warm.lookup p95 [ms ↓]|1.7050|1.8330|🔴 1.08× (-7.51%)|2/4|
|warm.lookup p99 [ms ↓]|1.7050|1.8330|🔴 1.08× (-7.51%)|2/4|
|warm.retrieve mean [ms ↓]|2.5436|1.8508|🟢 1.37× (+27.24%)|4/4|
|warm.retrieve min [ms ↓]|2.4279|1.7375|🟢 1.40× (+28.44%)|4/4|
|warm.retrieve max [ms ↓]|2.7723|1.9693|🟢 1.41× (+28.97%)|4/4|
|warm.retrieve p50 [ms ↓]|2.4525|1.8089|🟢 1.36× (+26.24%)|4/4|
|warm.retrieve p95 [ms ↓]|2.7723|1.9693|🟢 1.41× (+28.97%)|4/4|
|warm.retrieve p99 [ms ↓]|2.7723|1.9693|🟢 1.41× (+28.97%)|4/4|

## 1024 tokens · sequential

|Metric|B · dev|A · PR|A vs B|A wins|
|---|---:|---:|---:|---:|
|Loop [s ↓]|6.7874|6.8427|🔴 1.01× (-0.82%)|1/4|
|Cold + warm pairs [pairs/s ↑]|0.5893|0.5846|🔴 1.01× (-0.81%)|1/4|
|cold.lookup mean [ms ↓]|1.5592|1.6005|🔴 1.03× (-2.65%)|1/4|
|cold.lookup min [ms ↓]|1.4260|1.4848|🔴 1.04× (-4.12%)|1/4|
|cold.lookup max [ms ↓]|1.6866|1.7312|🔴 1.03× (-2.64%)|1/4|
|cold.lookup p50 [ms ↓]|1.5497|1.5326|🟢 1.01× (+1.10%)|2/4|
|cold.lookup p95 [ms ↓]|1.6866|1.7312|🔴 1.03× (-2.64%)|1/4|
|cold.lookup p99 [ms ↓]|1.6866|1.7312|🔴 1.03× (-2.64%)|1/4|
|cold.store mean [ms ↓]|6.1313|6.1854|🔴 1.01× (-0.88%)|2/4|
|cold.store min [ms ↓]|6.0127|5.9383|🟢 1.01× (+1.24%)|2/4|
|cold.store max [ms ↓]|6.3637|6.3951|🔴 1.00× (-0.49%)|2/4|
|cold.store p50 [ms ↓]|6.0538|6.1190|🔴 1.01× (-1.08%)|2/4|
|cold.store p95 [ms ↓]|6.3637|6.3951|🔴 1.00× (-0.49%)|2/4|
|cold.store p99 [ms ↓]|6.3637|6.3951|🔴 1.00× (-0.49%)|2/4|
|warm.lookup mean [ms ↓]|1.6661|1.5984|🟢 1.04× (+4.06%)|3/4|
|warm.lookup min [ms ↓]|1.3769|1.4310|🔴 1.04× (-3.93%)|0/4|
|warm.lookup max [ms ↓]|2.0762|1.9872|🟢 1.04× (+4.29%)|3/4|
|warm.lookup p50 [ms ↓]|1.4780|1.4693|🟢 1.01× (+0.59%)|2/4|
|warm.lookup p95 [ms ↓]|2.0762|1.9872|🟢 1.04× (+4.29%)|3/4|
|warm.lookup p99 [ms ↓]|2.0762|1.9872|🟢 1.04× (+4.29%)|3/4|
|warm.retrieve mean [ms ↓]|5.0842|3.9813|🟢 1.28× (+21.69%)|4/4|
|warm.retrieve min [ms ↓]|4.9562|3.9029|🟢 1.27× (+21.25%)|4/4|
|warm.retrieve max [ms ↓]|5.1871|4.0994|🟢 1.27× (+20.97%)|4/4|
|warm.retrieve p50 [ms ↓]|5.0333|3.9431|🟢 1.28× (+21.66%)|4/4|
|warm.retrieve p95 [ms ↓]|5.1871|4.0994|🟢 1.27× (+20.97%)|4/4|
|warm.retrieve p99 [ms ↓]|5.1871|4.0994|🟢 1.27× (+20.97%)|4/4|

## 4096 tokens · sequential

|Metric|B · dev|A · PR|A vs B|A wins|
|---|---:|---:|---:|---:|
|Loop [s ↓]|27.0079|27.0833|🔴 1.00× (-0.28%)|2/4|
|Cold + warm pairs [pairs/s ↑]|0.1481|0.1477|🔴 1.00× (-0.28%)|2/4|
|cold.lookup mean [ms ↓]|1.7685|1.7151|🟢 1.03× (+3.02%)|3/4|
|cold.lookup min [ms ↓]|1.6021|1.5772|🟢 1.02× (+1.56%)|3/4|
|cold.lookup max [ms ↓]|1.8668|1.7855|🟢 1.05× (+4.35%)|3/4|
|cold.lookup p50 [ms ↓]|1.6946|1.7381|🔴 1.03× (-2.57%)|1/4|
|cold.lookup p95 [ms ↓]|1.8668|1.7855|🟢 1.05× (+4.35%)|3/4|
|cold.lookup p99 [ms ↓]|1.8668|1.7855|🟢 1.05× (+4.35%)|3/4|
|cold.store mean [ms ↓]|16.9195|16.6212|🟢 1.02× (+1.76%)|4/4|
|cold.store min [ms ↓]|16.3263|16.3118|🟢 1.00× (+0.09%)|2/4|
|cold.store max [ms ↓]|17.8268|17.1770|🟢 1.04× (+3.65%)|3/4|
|cold.store p50 [ms ↓]|16.5708|16.4056|🟢 1.01× (+1.00%)|3/4|
|cold.store p95 [ms ↓]|17.8268|17.1770|🟢 1.04× (+3.65%)|3/4|
|cold.store p99 [ms ↓]|17.8268|17.1770|🟢 1.04× (+3.65%)|3/4|
|warm.lookup mean [ms ↓]|1.8033|1.9047|🔴 1.06× (-5.62%)|1/4|
|warm.lookup min [ms ↓]|1.5861|1.6125|🔴 1.02× (-1.67%)|2/4|
|warm.lookup max [ms ↓]|1.9940|2.5022|🔴 1.25× (-25.49%)|1/4|
|warm.lookup p50 [ms ↓]|1.6369|1.7218|🔴 1.05× (-5.18%)|0/4|
|warm.lookup p95 [ms ↓]|1.9940|2.5022|🔴 1.25× (-25.49%)|1/4|
|warm.lookup p99 [ms ↓]|1.9940|2.5022|🔴 1.25× (-25.49%)|1/4|
|warm.retrieve mean [ms ↓]|15.3258|12.6709|🟢 1.21× (+17.32%)|4/4|
|warm.retrieve min [ms ↓]|15.0250|12.5433|🟢 1.20× (+16.52%)|4/4|
|warm.retrieve max [ms ↓]|15.8622|12.8412|🟢 1.24× (+19.05%)|4/4|
|warm.retrieve p50 [ms ↓]|15.1272|12.5872|🟢 1.20× (+16.79%)|4/4|
|warm.retrieve p95 [ms ↓]|15.8622|12.8412|🟢 1.24× (+19.05%)|4/4|
|warm.retrieve p99 [ms ↓]|15.8622|12.8412|🟢 1.24× (+19.05%)|4/4|

## 4096 tokens · random

|Metric|B · dev|A · PR|A vs B|A wins|
|---|---:|---:|---:|---:|
|Loop [s ↓]|27.1051|27.0496|🟢 1.00× (+0.20%)|3/4|
|Cold + warm pairs [pairs/s ↑]|0.1476|0.1479|🟢 1.00× (+0.21%)|3/4|
|cold.lookup mean [ms ↓]|1.9775|1.8478|🟢 1.07× (+6.56%)|2/4|
|cold.lookup min [ms ↓]|1.7186|1.6222|🟢 1.06× (+5.61%)|3/4|
|cold.lookup max [ms ↓]|2.4521|2.1887|🟢 1.12× (+10.74%)|1/4|
|cold.lookup p50 [ms ↓]|1.7507|1.7808|🔴 1.02× (-1.72%)|0/4|
|cold.lookup p95 [ms ↓]|2.4521|2.1887|🟢 1.12× (+10.74%)|1/4|
|cold.lookup p99 [ms ↓]|2.4521|2.1887|🟢 1.12× (+10.74%)|1/4|
|cold.store mean [ms ↓]|17.3542|16.8131|🟢 1.03× (+3.12%)|3/4|
|cold.store min [ms ↓]|16.3755|16.3248|🟢 1.00× (+0.31%)|4/4|
|cold.store max [ms ↓]|18.3177|17.7861|🟢 1.03× (+2.90%)|3/4|
|cold.store p50 [ms ↓]|16.4287|16.4670|🔴 1.00× (-0.23%)|3/4|
|cold.store p95 [ms ↓]|18.3177|17.7861|🟢 1.03× (+2.90%)|3/4|
|cold.store p99 [ms ↓]|18.3177|17.7861|🟢 1.03× (+2.90%)|3/4|
|warm.lookup mean [ms ↓]|1.8621|1.9616|🔴 1.05× (-5.34%)|2/4|
|warm.lookup min [ms ↓]|1.5939|1.6279|🔴 1.02× (-2.14%)|1/4|
|warm.lookup max [ms ↓]|2.2359|2.6219|🔴 1.17× (-17.26%)|2/4|
|warm.lookup p50 [ms ↓]|1.6810|1.6879|🔴 1.00× (-0.41%)|1/4|
|warm.lookup p95 [ms ↓]|2.2359|2.6219|🔴 1.17× (-17.26%)|2/4|
|warm.lookup p99 [ms ↓]|2.2359|2.6219|🔴 1.17× (-17.26%)|2/4|
|warm.retrieve mean [ms ↓]|15.2874|15.1968|🟢 1.01× (+0.59%)|2/4|
|warm.retrieve min [ms ↓]|15.0227|14.9522|🟢 1.00× (+0.47%)|3/4|
|warm.retrieve max [ms ↓]|15.6000|15.6124|🔴 1.00× (-0.08%)|1/4|
|warm.retrieve p50 [ms ↓]|15.0925|15.1043|🔴 1.00× (-0.08%)|1/4|
|warm.retrieve p95 [ms ↓]|15.6000|15.6124|🔴 1.00× (-0.08%)|1/4|
|warm.retrieve p99 [ms ↓]|15.6000|15.6124|🔴 1.00× (-0.08%)|1/4|
