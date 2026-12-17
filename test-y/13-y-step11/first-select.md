# Select · first

[Method](METHOD.md) · [Overview](README.md)

A is the candidate and B is the named reference. For ↑, 🟢 +A/B and 🔴 −B/A.
For ↓, 🟢 +B/A and 🔴 −A/B. Positive percentages favor A and use B as the denominator.
⚪ marks equality, · a descriptive field and — a missing or undefined comparison.
The values are medians of run statistics. Geometric means use those medians.

## Geometric means

|Metric|Select A|#78|Select vs #78|
|---|---|---|---|
|Read + write [M key-ops/s] ↑|2.56635|2.50929|🟢 +1.02× (+2.27%)|
|Read [M key-ops/s] ↑|4.87456|4.82732|🟢 +1.01× (+0.98%)|
|Disjoint read [M key-ops/s] ↑|2.20412|2.17229|🟢 +1.01× (+1.47%)|
|Overlapping read [M key-ops/s] ↑|10.7804|10.7274|🟢 +1.005× (+0.49%)|
|Write [M key-ops/s] ↑|1.35113|1.30436|🟢 +1.04× (+3.59%)|
|Disjoint write [M key-ops/s] ↑|1.02145|0.961255|🟢 +1.06× (+6.26%)|
|Overlapping write [M key-ops/s] ↑|1.78721|1.76992|🟢 +1.01× (+0.98%)|
|Successful writes [M keys/s] ↑|0.254038|0.245044|🟢 +1.04× (+3.67%)|
|Disjoint commits [M keys/s] ↑|0.340483|0.320418|🟢 +1.06× (+6.26%)|
|Overlapping commits [M keys/s] ↑|0.189541|0.187401|🟢 +1.01× (+1.14%)|
|Batch latency [ms] ↓|0.514381|0.513628|🔴 −1.001× (-0.15%)|

## ObjectKey

|Metric|Select A|#78|Select vs #78|
|---|---|---|---|
|fill (s) [s] ↓|1.93754|1.95781|🟢 +1.01× (+1.04%)|
|fill (keys/s) [keys/s] ↑|516118|510776|🟢 +1.01× (+1.05%)|
|peak RSS after fill (MiB) [MiB] ↓|763.355|764.758|🟢 +1.002× (+0.18%)|
|GC tracked objects [count] ↓|210645|210645|⚪ 1.00× (0.00%)|
|GC median (ms) [ms] ↓|38.7215|41.0605|🟢 +1.06× (+5.70%)|
|GC 1 (ms) [ms] ↓|44.0354|53.8336|🟢 +1.22× (+18.20%)|
|GC 2 (ms) [ms] ↓|38.7215|41.0605|🟢 +1.06× (+5.70%)|
|GC 3 (ms) [ms] ↓|36.1366|39.3979|🟢 +1.09× (+8.28%)|
|reserve_write median_ms [ms] ↓|1.53601|1.52965|🔴 −1.004× (-0.42%)|
|reserve_write p90_ms [ms] ↓|1.70474|1.68283|🔴 −1.01× (-1.30%)|
|reserve_write mean_ms [ms] ↓|1.56054|1.55246|🔴 −1.01× (-0.52%)|
|reserve_write p99_ms [ms] ↓|1.8963|1.82361|🔴 −1.04× (-3.99%)|
|finish_write median_ms [ms] ↓|0.320522|0.323303|🟢 +1.01× (+0.86%)|
|finish_write p90_ms [ms] ↓|0.339961|0.343526|🟢 +1.01× (+1.04%)|
|finish_write mean_ms [ms] ↓|0.322604|0.325235|🟢 +1.01× (+0.81%)|
|finish_write p99_ms [ms] ↓|0.366973|0.366872|🔴 −1.0003× (-0.03%)|
|reserve_read median_ms [ms] ↓|1.42533|1.42602|🟢 +1.0005× (+0.05%)|
|reserve_read p90_ms [ms] ↓|1.51724|1.51494|🔴 −1.002× (-0.15%)|
|reserve_read mean_ms [ms] ↓|1.44414|1.44519|🟢 +1.001× (+0.07%)|
|reserve_read p99_ms [ms] ↓|1.98592|1.96332|🔴 −1.01× (-1.15%)|
|unsafe_read median_ms [ms] ↓|0.347724|0.348627|🟢 +1.003× (+0.26%)|
|unsafe_read p90_ms [ms] ↓|0.76228|0.769118|🟢 +1.01× (+0.89%)|
|unsafe_read mean_ms [ms] ↓|0.571702|0.550022|🔴 −1.04× (-3.94%)|
|unsafe_read p99_ms [ms] ↓|0.788532|0.795085|🟢 +1.01× (+0.82%)|
|finish_read median_ms [ms] ↓|0.0669826|0.0671642|🟢 +1.003× (+0.27%)|
|finish_read p90_ms [ms] ↓|0.0776462|0.0773259|🔴 −1.004× (-0.41%)|
|finish_read mean_ms [ms] ↓|0.0689043|0.0687953|🔴 −1.002× (-0.16%)|
|finish_read p99_ms [ms] ↓|0.0819042|0.0833683|🟢 +1.02× (+1.76%)|
|touch median_ms [ms] ↓|0.491552|0.48793|🔴 −1.01× (-0.74%)|
|touch p90_ms [ms] ↓|0.510573|0.504797|🔴 −1.01× (-1.14%)|
|touch mean_ms [ms] ↓|0.491713|0.488512|🔴 −1.01× (-0.66%)|
|touch p99_ms [ms] ↓|0.522915|0.516305|🔴 −1.01× (-1.28%)|
|evict median_ms [ms] ↓|0.472914|0.480004|🟢 +1.01× (+1.48%)|
|evict p90_ms [ms] ↓|0.502668|0.509325|🟢 +1.01× (+1.31%)|
|evict mean_ms [ms] ↓|0.473436|0.480622|🟢 +1.02× (+1.50%)|
|evict p99_ms [ms] ↓|0.521855|0.524081|🟢 +1.004× (+0.42%)|
|read disjoint 1T seconds [s] ·|2.00029|2.00131|—|
|read disjoint 1T keys_per_s [key-ops/s] ↑|2.14319e+06|2.12411e+06|🟢 +1.01× (+0.90%)|
|read disjoint 1T calls_per_s [calls/s] ↑|2143.19|2124.11|🟢 +1.01× (+0.90%)|
|read disjoint 1T gc_seconds [s] ↓|0|0|⚪ 1.00× (0.00%)|
|read disjoint 2T seconds [s] ·|2.00094|2.00038|—|
|read disjoint 2T keys_per_s [key-ops/s] ↑|2.25344e+06|2.19408e+06|🟢 +1.03× (+2.71%)|
|read disjoint 2T calls_per_s [calls/s] ↑|2253.44|2194.08|🟢 +1.03× (+2.71%)|
|read disjoint 2T gc_seconds [s] ↓|0|0|⚪ 1.00× (0.00%)|
|read disjoint 4T seconds [s] ·|2.00194|2.00334|—|
|read disjoint 4T keys_per_s [key-ops/s] ↑|2.23434e+06|2.16988e+06|🟢 +1.03× (+2.97%)|
|read disjoint 4T calls_per_s [calls/s] ↑|2234.34|2169.88|🟢 +1.03× (+2.97%)|
|read disjoint 4T gc_seconds [s] ↓|0|0|⚪ 1.00× (0.00%)|
|read disjoint 8T seconds [s] ·|2.0075|2.00617|—|
|read disjoint 8T keys_per_s [key-ops/s] ↑|2.20723e+06|2.20271e+06|🟢 +1.002× (+0.21%)|
|read disjoint 8T calls_per_s [calls/s] ↑|2207.23|2202.71|🟢 +1.002× (+0.21%)|
|read disjoint 8T gc_seconds [s] ↓|0|0|⚪ 1.00× (0.00%)|
|read disjoint 16T seconds [s] ·|2.01229|2.01564|—|
|read disjoint 16T keys_per_s [key-ops/s] ↑|2.18408e+06|2.17152e+06|🟢 +1.01× (+0.58%)|
|read disjoint 16T calls_per_s [calls/s] ↑|2184.08|2171.52|🟢 +1.01× (+0.58%)|
|read disjoint 16T gc_seconds [s] ↓|0|0|⚪ 1.00× (0.00%)|
|read overlapping 1T seconds [s] ·|2.00014|2.00006|—|
|read overlapping 1T keys_per_s [key-ops/s] ↑|1.15837e+07|1.15676e+07|🟢 +1.001× (+0.14%)|
|read overlapping 1T calls_per_s [calls/s] ↑|11583.7|11567.6|🟢 +1.001× (+0.14%)|
|read overlapping 1T gc_seconds [s] ↓|0|0|⚪ 1.00× (0.00%)|
|read overlapping 2T seconds [s] ·|2.0005|2.00048|—|
|read overlapping 2T keys_per_s [key-ops/s] ↑|1.09997e+07|1.09804e+07|🟢 +1.002× (+0.18%)|
|read overlapping 2T calls_per_s [calls/s] ↑|10999.7|10980.4|🟢 +1.002× (+0.18%)|
|read overlapping 2T gc_seconds [s] ↓|0|0|⚪ 1.00× (0.00%)|
|read overlapping 4T seconds [s] ·|2.00092|2.00079|—|
|read overlapping 4T keys_per_s [key-ops/s] ↑|1.08445e+07|1.07402e+07|🟢 +1.01× (+0.97%)|
|read overlapping 4T calls_per_s [calls/s] ↑|10844.5|10740.2|🟢 +1.01× (+0.97%)|
|read overlapping 4T gc_seconds [s] ↓|0|0|⚪ 1.00× (0.00%)|
|read overlapping 8T seconds [s] ·|2.00206|2.00213|—|
|read overlapping 8T keys_per_s [key-ops/s] ↑|1.06465e+07|1.05338e+07|🟢 +1.01× (+1.07%)|
|read overlapping 8T calls_per_s [calls/s] ↑|10646.5|10533.8|🟢 +1.01× (+1.07%)|
|read overlapping 8T gc_seconds [s] ↓|0|0|⚪ 1.00× (0.00%)|
|read overlapping 16T seconds [s] ·|2.00381|2.00347|—|
|read overlapping 16T keys_per_s [key-ops/s] ↑|9.89764e+06|9.88585e+06|🟢 +1.001× (+0.12%)|
|read overlapping 16T calls_per_s [calls/s] ↑|9897.64|9885.85|🟢 +1.001× (+0.12%)|
|read overlapping 16T gc_seconds [s] ↓|0|0|⚪ 1.00× (0.00%)|
|write disjoint 1T seconds [s] ·|2.00195|2.00018|—|
|write disjoint 1T keys_per_s [key-ops/s] ↑|1.38615e+06|1.30188e+06|🟢 +1.06× (+6.47%)|
|write disjoint 1T calls_per_s [calls/s] ↑|1386.15|1301.88|🟢 +1.06× (+6.47%)|
|write disjoint 1T gc_seconds [s] ↓|0|0|⚪ 1.00× (0.00%)|
|write disjoint 1T attempted_keys [count] ·|925000|868000|—|
|write disjoint 1T committed_keys [count] ·|925000|868000|—|
|write disjoint 1T committed/s [keys/s] ↑|462049|433960|🟢 +1.06× (+6.47%)|
|write disjoint 2T seconds [s] ·|2.00166|2.00326|—|
|write disjoint 2T keys_per_s [key-ops/s] ↑|1.17053e+06|1.18007e+06|🔴 −1.01× (-0.81%)|
|write disjoint 2T calls_per_s [calls/s] ↑|1170.53|1180.07|🔴 −1.01× (-0.81%)|
|write disjoint 2T gc_seconds [s] ↓|0|0|⚪ 1.00× (0.00%)|
|write disjoint 2T attempted_keys [count] ·|781000|788000|—|
|write disjoint 2T committed_keys [count] ·|781000|788000|—|
|write disjoint 2T committed/s [keys/s] ↑|390177|393358|🔴 −1.01× (-0.81%)|
|write disjoint 4T seconds [s] ·|2.00239|2.00648|—|
|write disjoint 4T keys_per_s [key-ops/s] ↑|1.04725e+06|991288|🟢 +1.06× (+5.65%)|
|write disjoint 4T calls_per_s [calls/s] ↑|1047.25|991.288|🟢 +1.06× (+5.65%)|
|write disjoint 4T gc_seconds [s] ↓|0|0|⚪ 1.00× (0.00%)|
|write disjoint 4T attempted_keys [count] ·|699000|663000|—|
|write disjoint 4T committed_keys [count] ·|699000|663000|—|
|write disjoint 4T committed/s [keys/s] ↑|349083|330429|🟢 +1.06× (+5.65%)|
|write disjoint 8T seconds [s] ·|2.01556|2.02172|—|
|write disjoint 8T keys_per_s [key-ops/s] ↑|906448|765686|🟢 +1.18× (+18.38%)|
|write disjoint 8T calls_per_s [calls/s] ↑|906.448|765.686|🟢 +1.18× (+18.38%)|
|write disjoint 8T gc_seconds [s] ↓|0|0.302561|— (+100.00%)|
|write disjoint 8T attempted_keys [count] ·|609000|516000|—|
|write disjoint 8T committed_keys [count] ·|609000|516000|—|
|write disjoint 8T committed/s [keys/s] ↑|302149|255229|🟢 +1.18× (+18.38%)|
|write disjoint 16T seconds [s] ·|2.02373|2.02893|—|
|write disjoint 16T keys_per_s [key-ops/s] ↑|721934|703818|🟢 +1.03× (+2.57%)|
|write disjoint 16T calls_per_s [calls/s] ↑|721.934|703.818|🟢 +1.03× (+2.57%)|
|write disjoint 16T gc_seconds [s] ↓|0.311598|0.30225|🔴 −1.03× (-3.09%)|
|write disjoint 16T attempted_keys [count] ·|487000|476000|—|
|write disjoint 16T committed_keys [count] ·|487000|476000|—|
|write disjoint 16T committed/s [keys/s] ↑|240645|234606|🟢 +1.03× (+2.57%)|
|write overlapping 1T seconds [s] ·|2.00008|2.00141|—|
|write overlapping 1T keys_per_s [key-ops/s] ↑|1.31994e+06|1.33706e+06|🔴 −1.01× (-1.28%)|
|write overlapping 1T calls_per_s [calls/s] ↑|1319.94|1337.06|🔴 −1.01× (-1.28%)|
|write overlapping 1T gc_seconds [s] ↓|0|0|⚪ 1.00× (0.00%)|
|write overlapping 1T attempted_keys [count] ·|880000|892000|—|
|write overlapping 1T committed_keys [count] ·|880000|892000|—|
|write overlapping 1T committed/s [keys/s] ↑|439981|445686|🔴 −1.01× (-1.28%)|
|write overlapping 2T seconds [s] ·|2.00302|2.00094|—|
|write overlapping 2T keys_per_s [key-ops/s] ↑|1.48775e+06|1.47181e+06|🟢 +1.01× (+1.08%)|
|write overlapping 2T calls_per_s [calls/s] ↑|1487.75|1471.81|🟢 +1.01× (+1.08%)|
|write overlapping 2T gc_seconds [s] ↓|0|0|⚪ 1.00× (0.00%)|
|write overlapping 2T attempted_keys [count] ·|1.192e+06|1.178e+06|—|
|write overlapping 2T committed_keys [count] ·|596000|589000|—|
|write overlapping 2T committed/s [keys/s] ↑|297550|294361|🟢 +1.01× (+1.08%)|
|write overlapping 4T seconds [s] ·|2.23231|2.00358|—|
|write overlapping 4T keys_per_s [key-ops/s] ↑|1.60372e+06|1.59914e+06|🟢 +1.003× (+0.29%)|
|write overlapping 4T calls_per_s [calls/s] ↑|1603.72|1599.14|🟢 +1.003× (+0.29%)|
|write overlapping 4T gc_seconds [s] ↓|0.320385|0.294851|🔴 −1.09× (-8.66%)|
|write overlapping 4T attempted_keys [count] ·|1.591e+06|1.424e+06|—|
|write overlapping 4T committed_keys [count] ·|398000|356000|—|
|write overlapping 4T committed/s [keys/s] ↑|178291|177682|🟢 +1.003× (+0.34%)|
|write overlapping 8T seconds [s] ·|2.00621|2.00409|—|
|write overlapping 8T keys_per_s [key-ops/s] ↑|2.31232e+06|1.96099e+06|🟢 +1.18× (+17.92%)|
|write overlapping 8T calls_per_s [calls/s] ↑|2312.32|1960.99|🟢 +1.18× (+17.92%)|
|write overlapping 8T gc_seconds [s] ↓|0|0.318374|— (+100.00%)|
|write overlapping 8T attempted_keys [count] ·|2.183e+06|1.849e+06|—|
|write overlapping 8T committed_keys [count] ·|273000|232000|—|
|write overlapping 8T committed/s [keys/s] ↑|136077|115763|🟢 +1.18× (+17.55%)|
|write overlapping 16T seconds [s] ·|2.01247|2.00815|—|
|write overlapping 16T keys_per_s [key-ops/s] ↑|2.50389e+06|2.81453e+06|🔴 −1.12× (-11.04%)|
|write overlapping 16T calls_per_s [calls/s] ↑|2503.89|2814.53|🔴 −1.12× (-11.04%)|
|write overlapping 16T gc_seconds [s] ↓|0.310067|0|—|
|write overlapping 16T attempted_keys [count] ·|2.442e+06|2.74e+06|—|
|write overlapping 16T committed_keys [count] ·|155000|172000|—|
|write overlapping 16T committed/s [keys/s] ↑|77019.8|85651.1|🔴 −1.11× (-10.08%)|
|write disjoint 1T attempted/s [keys/s] ·|462049|433960|—|
|write disjoint 1T success_pct [%] ↑|100|100|⚪ 1.00× (0.00%)|
|write disjoint 2T attempted/s [keys/s] ·|390177|393358|—|
|write disjoint 2T success_pct [%] ↑|100|100|⚪ 1.00× (0.00%)|
|write disjoint 4T attempted/s [keys/s] ·|349083|330429|—|
|write disjoint 4T success_pct [%] ↑|100|100|⚪ 1.00× (0.00%)|
|write disjoint 8T attempted/s [keys/s] ·|302149|255229|—|
|write disjoint 8T success_pct [%] ↑|100|100|⚪ 1.00× (0.00%)|
|write disjoint 16T attempted/s [keys/s] ·|240645|234606|—|
|write disjoint 16T success_pct [%] ↑|100|100|⚪ 1.00× (0.00%)|
|write overlapping 1T attempted/s [keys/s] ·|439981|445686|—|
|write overlapping 1T success_pct [%] ↑|100|100|⚪ 1.00× (0.00%)|
|write overlapping 2T attempted/s [keys/s] ·|595100|588722|—|
|write overlapping 2T success_pct [%] ↑|50|50|⚪ 1.00× (0.00%)|
|write overlapping 4T attempted/s [keys/s] ·|712716|710729|—|
|write overlapping 4T success_pct [%] ↑|25.0157|25|🟢 +1.001× (+0.06%)|
|write overlapping 8T attempted/s [keys/s] ·|1.08812e+06|922613|—|
|write overlapping 8T success_pct [%] ↑|12.5057|12.5473|🔴 −1.003× (-0.33%)|
|write overlapping 16T attempted/s [keys/s] ·|1.21343e+06|1.36444e+06|—|
|write overlapping 16T success_pct [%] ↑|6.34726|6.27737|🟢 +1.01× (+1.11%)|
|GC total (s) [s] ↓|0.942051|1.21804|🟢 +1.29× (+22.66%)|

## StorageManager

|Metric|Select A|#78|Select vs #78|
|---|---|---|---|
|random reserve median_ms [ms] ↓|0.548323|0.543843|🔴 −1.01× (-0.82%)|
|random reserve p90_ms [ms] ↓|0.578985|0.569576|🔴 −1.02× (-1.65%)|
|random reserve mean_ms [ms] ↓|0.560114|0.54831|🔴 −1.02× (-2.15%)|
|random reserve p99_ms [ms] ↓|0.926849|0.623135|🔴 −1.49× (-48.74%)|
|random storage median_ms [ms] ↓|0.146315|0.140429|🔴 −1.04× (-4.19%)|
|random storage p90_ms [ms] ↓|0.153039|0.14725|🔴 −1.04× (-3.93%)|
|random storage mean_ms [ms] ↓|0.149246|0.142228|🔴 −1.05× (-4.93%)|
|random storage p99_ms [ms] ↓|0.188418|0.167288|🔴 −1.13× (-12.63%)|
|random finish median_ms [ms] ↓|0.237483|0.235402|🔴 −1.01× (-0.88%)|
|random finish p90_ms [ms] ↓|0.246296|0.241218|🔴 −1.02× (-2.10%)|
|random finish mean_ms [ms] ↓|0.242034|0.236366|🔴 −1.02× (-2.40%)|
|random finish p99_ms [ms] ↓|0.366043|0.258008|🔴 −1.42× (-41.87%)|
|random cycle median_ms [ms] ↓|0.932339|0.919476|🔴 −1.01× (-1.40%)|
|random cycle p90_ms [ms] ↓|0.976756|0.952227|🔴 −1.03× (-2.58%)|
|random cycle mean_ms [ms] ↓|0.951394|0.926904|🔴 −1.03× (-2.64%)|
|random cycle p99_ms [ms] ↓|1.32976|1.04064|🔴 −1.28× (-27.78%)|
|random ordered median_ms [ms] ↓|0.0873338|0.0877939|🟢 +1.01× (+0.52%)|
|random ordered p90_ms [ms] ↓|0.0910554|0.0913367|🟢 +1.003× (+0.31%)|
|random ordered mean_ms [ms] ↓|0.0903504|0.0888705|🔴 −1.02× (-1.67%)|
|random ordered p99_ms [ms] ↓|0.158357|0.0952203|🔴 −1.66× (-66.31%)|
|overlapping reserve median_ms [ms] ↓|0.10134|0.100345|🔴 −1.01× (-0.99%)|
|overlapping reserve p90_ms [ms] ↓|0.125481|0.114119|🔴 −1.10× (-9.96%)|
|overlapping reserve mean_ms [ms] ↓|0.129654|0.125235|🔴 −1.04× (-3.53%)|
|overlapping reserve p99_ms [ms] ↓|0.560367|0.551475|🔴 −1.02× (-1.61%)|
|overlapping storage median_ms [ms] ↓|0.130817|0.124869|🔴 −1.05× (-4.76%)|
|overlapping storage p90_ms [ms] ↓|0.137629|0.130072|🔴 −1.06× (-5.81%)|
|overlapping storage mean_ms [ms] ↓|0.133686|0.126162|🔴 −1.06× (-5.96%)|
|overlapping storage p99_ms [ms] ↓|0.222784|0.142278|🔴 −1.57× (-56.58%)|
|overlapping finish median_ms [ms] ↓|0.227381|0.224659|🔴 −1.01× (-1.21%)|
|overlapping finish p90_ms [ms] ↓|0.23333|0.230424|🔴 −1.01× (-1.26%)|
|overlapping finish mean_ms [ms] ↓|0.231043|0.225573|🔴 −1.02× (-2.42%)|
|overlapping finish p99_ms [ms] ↓|0.352653|0.236388|🔴 −1.49× (-49.18%)|
|overlapping cycle median_ms [ms] ↓|0.460071|0.450652|🔴 −1.02× (-2.09%)|
|overlapping cycle p90_ms [ms] ↓|0.49012|0.470042|🔴 −1.04× (-4.27%)|
|overlapping cycle mean_ms [ms] ↓|0.494383|0.476971|🔴 −1.04× (-3.65%)|
|overlapping cycle p99_ms [ms] ↓|0.943277|0.914084|🔴 −1.03× (-3.19%)|
|overlapping ordered median_ms [ms] ↓|0.086355|0.0857422|🔴 −1.01× (-0.71%)|
|overlapping ordered p90_ms [ms] ↓|0.0901483|0.0879504|🔴 −1.02× (-2.50%)|
|overlapping ordered mean_ms [ms] ↓|0.0879741|0.0861608|🔴 −1.02× (-2.10%)|
|overlapping ordered p99_ms [ms] ↓|0.136379|0.0915937|🔴 −1.49× (-48.90%)|

## Inline CPU copy

|Metric|Select A|#78|Select vs #78|
|---|---|---|---|
|random clone and finish median_ms [ms] ↓|5.3827|5.36002|🔴 −1.004× (-0.42%)|
|random clone and finish p90_ms [ms] ↓|5.53423|5.50064|🔴 −1.01× (-0.61%)|
|random clone and finish mean_ms [ms] ↓|5.40869|5.38374|🔴 −1.005× (-0.46%)|
|random clone and finish p99_ms [ms] ↓|5.70655|5.65027|🔴 −1.01× (-1.00%)|
|random inline cycle median_ms [ms] ↓|5.94941|5.92848|🔴 −1.004× (-0.35%)|
|random inline cycle p90_ms [ms] ↓|6.13779|6.11371|🔴 −1.004× (-0.39%)|
|random inline cycle mean_ms [ms] ↓|5.98013|5.95843|🔴 −1.004× (-0.36%)|
|random inline cycle p99_ms [ms] ↓|6.33566|6.21698|🔴 −1.02× (-1.91%)|
|overlapping clone and finish median_ms [ms] ↓|5.29637|5.2974|🟢 +1.0002× (+0.02%)|
|overlapping clone and finish p90_ms [ms] ↓|5.35927|5.34098|🔴 −1.003× (-0.34%)|
|overlapping clone and finish mean_ms [ms] ↓|5.53857|5.53883|🟢 +1.00005× (+0.00463%)|
|overlapping clone and finish p99_ms [ms] ↓|5.5305|5.43561|🔴 −1.02× (-1.75%)|
|overlapping inline cycle median_ms [ms] ↓|5.4179|5.41709|🔴 −1.0002× (-0.02%)|
|overlapping inline cycle p90_ms [ms] ↓|5.49341|5.47765|🔴 −1.003× (-0.29%)|
|overlapping inline cycle mean_ms [ms] ↓|5.68308|5.68234|🔴 −1.0001× (-0.01%)|
|overlapping inline cycle p99_ms [ms] ↓|5.96254|5.90075|🔴 −1.01× (-1.05%)|

## Worker diagnostics

|Metric|Select A|#78|Select vs #78|
|---|---|---|---|
|1T switches [count] ↓|2|1|🔴 −2.00× (-100.00%)|
|1T p50_ms [ms] ↓|0.263866|0.263694|🔴 −1.001× (-0.07%)|
|1T p99_ms [ms] ↓|0.283576|0.282851|🔴 −1.003× (-0.26%)|
|1T max_ms [ms] ↓|1.2261|1.29239|🟢 +1.05× (+5.13%)|
|1T min_cycles [count] ·|7535|7527|—|
|1T max_cycles [count] ·|7535|7527|—|
|1T total_cycles [count] ·|7535|7527|—|
|2T switches [count] ↓|6991|6987|🔴 −1.001× (-0.06%)|
|2T p50_ms [ms] ↓|0.812746|0.815531|🟢 +1.003× (+0.34%)|
|2T p99_ms [ms] ↓|0.949961|0.933865|🔴 −1.02× (-1.72%)|
|2T max_ms [ms] ↓|5.52961|5.50986|🔴 −1.004× (-0.36%)|
|2T min_cycles [count] ·|3407|3389|—|
|2T max_cycles [count] ·|3439|3422|—|
|2T total_cycles [count] ·|6846|6811|—|
|4T switches [count] ↓|7009|7187|🟢 +1.03× (+2.48%)|
|4T p50_ms [ms] ↓|1.90301|1.88753|🔴 −1.01× (-0.82%)|
|4T p99_ms [ms] ↓|2.10748|2.21006|🟢 +1.05× (+4.64%)|
|4T max_ms [ms] ↓|11.7109|7.19436|🔴 −1.63× (-62.78%)|
|4T min_cycles [count] ·|1684|1628|—|
|4T max_cycles [count] ·|1728|1650|—|
|4T total_cycles [count] ·|6806|6562|—|
|8T switches [count] ↓|7259|7367|🟢 +1.01× (+1.47%)|
|8T p50_ms [ms] ↓|4.03268|4.00957|🔴 −1.01× (-0.58%)|
|8T p99_ms [ms] ↓|4.48774|4.68816|🟢 +1.04× (+4.27%)|
|8T max_ms [ms] ↓|14.5999|9.45816|🔴 −1.54× (-54.36%)|
|8T min_cycles [count] ·|800|796|—|
|8T max_cycles [count] ·|833|811|—|
|8T total_cycles [count] ·|6522|6440|—|
|16T switches [count] ↓|12063|12102|🟢 +1.003× (+0.32%)|
|16T p50_ms [ms] ↓|5.28322|5.26301|🔴 −1.004× (-0.38%)|
|16T p99_ms [ms] ↓|6.20606|6.58347|🟢 +1.06× (+5.73%)|
|16T max_ms [ms] ↓|15.3336|16.9359|🟢 +1.10× (+9.46%)|
|16T min_cycles [count] ·|372|373|—|
|16T max_cycles [count] ·|394|395|—|
|16T total_cycles [count] ·|6004|6026|—|

## Packed key cycle

|Metric|Select A|#78|Select vs #78|
|---|---|---|---|
|random decode median_ms [ms] ↓|0.0255248|0.0257287|🟢 +1.01× (+0.79%)|
|random decode p90_ms [ms] ↓|0.0269916|0.0281483|🟢 +1.04× (+4.11%)|
|random decode mean_ms [ms] ↓|0.0261343|0.0262529|🟢 +1.005× (+0.45%)|
|random decode p99_ms [ms] ↓|0.0376273|0.0360887|🔴 −1.04× (-4.26%)|
|random reserve median_ms [ms] ↓|0.596976|0.565496|🔴 −1.06× (-5.57%)|
|random reserve p90_ms [ms] ↓|0.63191|0.622828|🔴 −1.01× (-1.46%)|
|random reserve mean_ms [ms] ↓|0.600372|0.572984|🔴 −1.05× (-4.78%)|
|random reserve p99_ms [ms] ↓|0.735916|0.663403|🔴 −1.11× (-10.93%)|
|random read median_ms [ms] ↓|0.0607427|0.0619199|🟢 +1.02× (+1.90%)|
|random read p90_ms [ms] ↓|0.0624247|0.0636633|🟢 +1.02× (+1.95%)|
|random read mean_ms [ms] ↓|0.0613213|0.0622866|🟢 +1.02× (+1.55%)|
|random read p99_ms [ms] ↓|0.0668727|0.0701994|🟢 +1.05× (+4.74%)|
|random views median_ms [ms] ↓|1.62355|1.62331|🔴 −1.0001× (-0.01%)|
|random views p90_ms [ms] ↓|1.659|1.6956|🟢 +1.02× (+2.16%)|
|random views mean_ms [ms] ↓|1.88866|1.90145|🟢 +1.01× (+0.67%)|
|random views p99_ms [ms] ↓|1.74585|3.21256|🟢 +1.84× (+45.66%)|
|random finish median_ms [ms] ↓|0.233772|0.205759|🔴 −1.14× (-13.61%)|
|random finish p90_ms [ms] ↓|0.251727|0.223642|🔴 −1.13× (-12.56%)|
|random finish mean_ms [ms] ↓|0.236766|0.209636|🔴 −1.13× (-12.94%)|
|random finish p99_ms [ms] ↓|0.315687|0.30918|🔴 −1.02× (-2.10%)|
|random cycle median_ms [ms] ↓|2.54386|2.49008|🔴 −1.02× (-2.16%)|
|random cycle p90_ms [ms] ↓|2.62796|2.58494|🔴 −1.02× (-1.66%)|
|random cycle mean_ms [ms] ↓|2.81325|2.77261|🔴 −1.01× (-1.47%)|
|random cycle p99_ms [ms] ↓|2.93394|4.11045|🟢 +1.40× (+28.62%)|
|overlapping decode median_ms [ms] ↓|0.0255909|0.0255797|🔴 −1.0004× (-0.04%)|
|overlapping decode p90_ms [ms] ↓|0.0275262|0.027664|🟢 +1.01× (+0.50%)|
|overlapping decode mean_ms [ms] ↓|0.0267202|0.0270926|🟢 +1.01× (+1.37%)|
|overlapping decode p99_ms [ms] ↓|0.0501405|0.033088|🔴 −1.52× (-51.54%)|
|overlapping reserve median_ms [ms] ↓|0.446397|0.316166|🔴 −1.41× (-41.19%)|
|overlapping reserve p90_ms [ms] ↓|0.603912|0.58954|🔴 −1.02× (-2.44%)|
|overlapping reserve mean_ms [ms] ↓|0.473696|0.382037|🔴 −1.24× (-23.99%)|
|overlapping reserve p99_ms [ms] ↓|0.728989|0.638943|🔴 −1.14× (-14.09%)|
|overlapping read median_ms [ms] ↓|0.0585029|0.0570808|🔴 −1.02× (-2.49%)|
|overlapping read p90_ms [ms] ↓|0.0619162|0.0619683|🟢 +1.001× (+0.08%)|
|overlapping read mean_ms [ms] ↓|0.0600185|0.0583552|🔴 −1.03× (-2.85%)|
|overlapping read p99_ms [ms] ↓|0.0661239|0.0678729|🟢 +1.03× (+2.58%)|
|overlapping views median_ms [ms] ↓|1.61534|1.62651|🟢 +1.01× (+0.69%)|
|overlapping views p90_ms [ms] ↓|1.68622|1.69727|🟢 +1.01× (+0.65%)|
|overlapping views mean_ms [ms] ↓|2.0852|2.10939|🟢 +1.01× (+1.15%)|
|overlapping views p99_ms [ms] ↓|1.7864|2.07166|🟢 +1.16× (+13.77%)|
|overlapping finish median_ms [ms] ↓|0.183539|0.164255|🔴 −1.12× (-11.74%)|
|overlapping finish p90_ms [ms] ↓|0.231585|0.212112|🔴 −1.09× (-9.18%)|
|overlapping finish mean_ms [ms] ↓|0.197338|0.176532|🔴 −1.12× (-11.79%)|
|overlapping finish p99_ms [ms] ↓|0.460818|0.25836|🔴 −1.78× (-78.36%)|
|overlapping cycle median_ms [ms] ↓|2.33705|2.20976|🔴 −1.06× (-5.76%)|
|overlapping cycle p90_ms [ms] ↓|2.55103|2.52628|🔴 −1.01× (-0.98%)|
|overlapping cycle mean_ms [ms] ↓|2.84298|2.7534|🔴 −1.03× (-3.25%)|
|overlapping cycle p99_ms [ms] ↓|3.1542|3.20392|🟢 +1.02× (+1.55%)|
