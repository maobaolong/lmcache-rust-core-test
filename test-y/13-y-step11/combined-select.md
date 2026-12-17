# Select · combined

[Method](METHOD.md) · [Overview](README.md)

A is the candidate and B is the named reference. For ↑, 🟢 +A/B and 🔴 −B/A.
For ↓, 🟢 +B/A and 🔴 −A/B. Positive percentages favor A and use B as the denominator.
⚪ marks equality, · a descriptive field and — a missing or undefined comparison.
The values are medians of run statistics. Geometric means use those medians.

## Geometric means

|Metric|Select A|#78|Select vs #78|
|---|---|---|---|
|Read + write [M key-ops/s] ↑|2.56635|2.51234|🟢 +1.02× (+2.15%)|
|Read [M key-ops/s] ↑|4.87456|4.77113|🟢 +1.02× (+2.17%)|
|Disjoint read [M key-ops/s] ↑|2.20412|2.12177|🟢 +1.04× (+3.88%)|
|Overlapping read [M key-ops/s] ↑|10.7804|10.7287|🟢 +1.005× (+0.48%)|
|Write [M key-ops/s] ↑|1.35113|1.32293|🟢 +1.02× (+2.13%)|
|Disjoint write [M key-ops/s] ↑|1.02145|0.99911|🟢 +1.02× (+2.24%)|
|Overlapping write [M key-ops/s] ↑|1.78721|1.75169|🟢 +1.02× (+2.03%)|
|Successful writes [M keys/s] ↑|0.254038|0.248628|🟢 +1.02× (+2.18%)|
|Disjoint commits [M keys/s] ↑|0.340483|0.333037|🟢 +1.02× (+2.24%)|
|Overlapping commits [M keys/s] ↑|0.189541|0.185613|🟢 +1.02× (+2.12%)|
|Batch latency [ms] ↓|0.514381|0.517093|🟢 +1.01× (+0.52%)|

## ObjectKey

|Metric|Select A|#78|Select vs #78|
|---|---|---|---|
|fill (s) [s] ↓|1.93754|1.96468|🟢 +1.01× (+1.38%)|
|fill (keys/s) [keys/s] ↑|516118|508988|🟢 +1.01× (+1.40%)|
|peak RSS after fill (MiB) [MiB] ↓|763.355|803.492|🟢 +1.05× (+5.00%)|
|GC tracked objects [count] ↓|210645|210645|⚪ 1.00× (0.00%)|
|GC median (ms) [ms] ↓|38.7215|40.3185|🟢 +1.04× (+3.96%)|
|GC 1 (ms) [ms] ↓|44.0354|46.368|🟢 +1.05× (+5.03%)|
|GC 2 (ms) [ms] ↓|38.7215|40.3185|🟢 +1.04× (+3.96%)|
|GC 3 (ms) [ms] ↓|36.1366|39.3979|🟢 +1.09× (+8.28%)|
|reserve_write median_ms [ms] ↓|1.53601|1.53937|🟢 +1.002× (+0.22%)|
|reserve_write p90_ms [ms] ↓|1.70474|1.70609|🟢 +1.001× (+0.08%)|
|reserve_write mean_ms [ms] ↓|1.56054|1.56365|🟢 +1.002× (+0.20%)|
|reserve_write p99_ms [ms] ↓|1.8963|1.85438|🔴 −1.02× (-2.26%)|
|finish_write median_ms [ms] ↓|0.320522|0.324602|🟢 +1.01× (+1.26%)|
|finish_write p90_ms [ms] ↓|0.339961|0.346858|🟢 +1.02× (+1.99%)|
|finish_write mean_ms [ms] ↓|0.322604|0.327644|🟢 +1.02× (+1.54%)|
|finish_write p99_ms [ms] ↓|0.366973|0.377551|🟢 +1.03× (+2.80%)|
|reserve_read median_ms [ms] ↓|1.42533|1.42885|🟢 +1.002× (+0.25%)|
|reserve_read p90_ms [ms] ↓|1.51724|1.52546|🟢 +1.01× (+0.54%)|
|reserve_read mean_ms [ms] ↓|1.44414|1.45315|🟢 +1.01× (+0.62%)|
|reserve_read p99_ms [ms] ↓|1.98592|2.00681|🟢 +1.01× (+1.04%)|
|unsafe_read median_ms [ms] ↓|0.347724|0.348313|🟢 +1.002× (+0.17%)|
|unsafe_read p90_ms [ms] ↓|0.76228|0.766711|🟢 +1.01× (+0.58%)|
|unsafe_read mean_ms [ms] ↓|0.571702|0.544683|🔴 −1.05× (-4.96%)|
|unsafe_read p99_ms [ms] ↓|0.788532|0.789171|🟢 +1.001× (+0.08%)|
|finish_read median_ms [ms] ↓|0.0669826|0.067289|🟢 +1.005× (+0.46%)|
|finish_read p90_ms [ms] ↓|0.0776462|0.0775773|🔴 −1.001× (-0.09%)|
|finish_read mean_ms [ms] ↓|0.0689043|0.0690096|🟢 +1.002× (+0.15%)|
|finish_read p99_ms [ms] ↓|0.0819042|0.0833683|🟢 +1.02× (+1.76%)|
|touch median_ms [ms] ↓|0.491552|0.492857|🟢 +1.003× (+0.26%)|
|touch p90_ms [ms] ↓|0.510573|0.50973|🔴 −1.002× (-0.17%)|
|touch mean_ms [ms] ↓|0.491713|0.494316|🟢 +1.01× (+0.53%)|
|touch p99_ms [ms] ↓|0.522915|0.526881|🟢 +1.01× (+0.75%)|
|evict median_ms [ms] ↓|0.472914|0.480004|🟢 +1.01× (+1.48%)|
|evict p90_ms [ms] ↓|0.502668|0.509325|🟢 +1.01× (+1.31%)|
|evict mean_ms [ms] ↓|0.473436|0.482563|🟢 +1.02× (+1.89%)|
|evict p99_ms [ms] ↓|0.521855|0.532197|🟢 +1.02× (+1.94%)|
|read disjoint 1T seconds [s] ·|2.00029|2.00043|—|
|read disjoint 1T keys_per_s [key-ops/s] ↑|2.14319e+06|2.07556e+06|🟢 +1.03× (+3.26%)|
|read disjoint 1T calls_per_s [calls/s] ↑|2143.19|2075.56|🟢 +1.03× (+3.26%)|
|read disjoint 1T gc_seconds [s] ↓|0|0|⚪ 1.00× (0.00%)|
|read disjoint 2T seconds [s] ·|2.00094|2.00077|—|
|read disjoint 2T keys_per_s [key-ops/s] ↑|2.25344e+06|2.14418e+06|🟢 +1.05× (+5.10%)|
|read disjoint 2T calls_per_s [calls/s] ↑|2253.44|2144.18|🟢 +1.05× (+5.10%)|
|read disjoint 2T gc_seconds [s] ↓|0|0|⚪ 1.00× (0.00%)|
|read disjoint 4T seconds [s] ·|2.00194|2.00334|—|
|read disjoint 4T keys_per_s [key-ops/s] ↑|2.23434e+06|2.12272e+06|🟢 +1.05× (+5.26%)|
|read disjoint 4T calls_per_s [calls/s] ↑|2234.34|2122.72|🟢 +1.05× (+5.26%)|
|read disjoint 4T gc_seconds [s] ↓|0|0|⚪ 1.00× (0.00%)|
|read disjoint 8T seconds [s] ·|2.0075|2.00617|—|
|read disjoint 8T keys_per_s [key-ops/s] ↑|2.20723e+06|2.10327e+06|🟢 +1.05× (+4.94%)|
|read disjoint 8T calls_per_s [calls/s] ↑|2207.23|2103.27|🟢 +1.05× (+4.94%)|
|read disjoint 8T gc_seconds [s] ↓|0|0|⚪ 1.00× (0.00%)|
|read disjoint 16T seconds [s] ·|2.01229|2.0141|—|
|read disjoint 16T keys_per_s [key-ops/s] ↑|2.18408e+06|2.16425e+06|🟢 +1.01× (+0.92%)|
|read disjoint 16T calls_per_s [calls/s] ↑|2184.08|2164.25|🟢 +1.01× (+0.92%)|
|read disjoint 16T gc_seconds [s] ↓|0|0|⚪ 1.00× (0.00%)|
|read overlapping 1T seconds [s] ·|2.00014|2.00012|—|
|read overlapping 1T keys_per_s [key-ops/s] ↑|1.15837e+07|1.15294e+07|🟢 +1.005× (+0.47%)|
|read overlapping 1T calls_per_s [calls/s] ↑|11583.7|11529.4|🟢 +1.005× (+0.47%)|
|read overlapping 1T gc_seconds [s] ↓|0|0|⚪ 1.00× (0.00%)|
|read overlapping 2T seconds [s] ·|2.0005|2.00037|—|
|read overlapping 2T keys_per_s [key-ops/s] ↑|1.09997e+07|1.09804e+07|🟢 +1.002× (+0.18%)|
|read overlapping 2T calls_per_s [calls/s] ↑|10999.7|10980.4|🟢 +1.002× (+0.18%)|
|read overlapping 2T gc_seconds [s] ↓|0|0|⚪ 1.00× (0.00%)|
|read overlapping 4T seconds [s] ·|2.00092|2.00079|—|
|read overlapping 4T keys_per_s [key-ops/s] ↑|1.08445e+07|1.07821e+07|🟢 +1.01× (+0.58%)|
|read overlapping 4T calls_per_s [calls/s] ↑|10844.5|10782.1|🟢 +1.01× (+0.58%)|
|read overlapping 4T gc_seconds [s] ↓|0|0|⚪ 1.00× (0.00%)|
|read overlapping 8T seconds [s] ·|2.00206|2.00209|—|
|read overlapping 8T keys_per_s [key-ops/s] ↑|1.06465e+07|1.05338e+07|🟢 +1.01× (+1.07%)|
|read overlapping 8T calls_per_s [calls/s] ↑|10646.5|10533.8|🟢 +1.01× (+1.07%)|
|read overlapping 8T gc_seconds [s] ↓|0|0|⚪ 1.00× (0.00%)|
|read overlapping 16T seconds [s] ·|2.00381|2.00354|—|
|read overlapping 16T keys_per_s [key-ops/s] ↑|9.89764e+06|9.88585e+06|🟢 +1.001× (+0.12%)|
|read overlapping 16T calls_per_s [calls/s] ↑|9897.64|9885.85|🟢 +1.001× (+0.12%)|
|read overlapping 16T gc_seconds [s] ↓|0|0|⚪ 1.00× (0.00%)|
|write disjoint 1T seconds [s] ·|2.00195|2.00097|—|
|write disjoint 1T keys_per_s [key-ops/s] ↑|1.38615e+06|1.34853e+06|🟢 +1.03× (+2.79%)|
|write disjoint 1T calls_per_s [calls/s] ↑|1386.15|1348.53|🟢 +1.03× (+2.79%)|
|write disjoint 1T gc_seconds [s] ↓|0|0|⚪ 1.00× (0.00%)|
|write disjoint 1T attempted_keys [count] ·|925000|900000|—|
|write disjoint 1T committed_keys [count] ·|925000|900000|—|
|write disjoint 1T committed/s [keys/s] ↑|462049|449510|🟢 +1.03× (+2.79%)|
|write disjoint 2T seconds [s] ·|2.00166|2.00284|—|
|write disjoint 2T keys_per_s [key-ops/s] ↑|1.17053e+06|1.16984e+06|🟢 +1.001× (+0.06%)|
|write disjoint 2T calls_per_s [calls/s] ↑|1170.53|1169.84|🟢 +1.001× (+0.06%)|
|write disjoint 2T gc_seconds [s] ↓|0|0|⚪ 1.00× (0.00%)|
|write disjoint 2T attempted_keys [count] ·|781000|781000|—|
|write disjoint 2T committed_keys [count] ·|781000|781000|—|
|write disjoint 2T committed/s [keys/s] ↑|390177|389946|🟢 +1.001× (+0.06%)|
|write disjoint 4T seconds [s] ·|2.00239|2.00648|—|
|write disjoint 4T keys_per_s [key-ops/s] ↑|1.04725e+06|991288|🟢 +1.06× (+5.65%)|
|write disjoint 4T calls_per_s [calls/s] ↑|1047.25|991.288|🟢 +1.06× (+5.65%)|
|write disjoint 4T gc_seconds [s] ↓|0|0|⚪ 1.00× (0.00%)|
|write disjoint 4T attempted_keys [count] ·|699000|663000|—|
|write disjoint 4T committed_keys [count] ·|699000|663000|—|
|write disjoint 4T committed/s [keys/s] ↑|349083|330429|🟢 +1.06× (+5.65%)|
|write disjoint 8T seconds [s] ·|2.01556|2.01579|—|
|write disjoint 8T keys_per_s [key-ops/s] ↑|906448|890932|🟢 +1.02× (+1.74%)|
|write disjoint 8T calls_per_s [calls/s] ↑|906.448|890.932|🟢 +1.02× (+1.74%)|
|write disjoint 8T gc_seconds [s] ↓|0|0|⚪ 1.00× (0.00%)|
|write disjoint 8T attempted_keys [count] ·|609000|597000|—|
|write disjoint 8T committed_keys [count] ·|609000|597000|—|
|write disjoint 8T committed/s [keys/s] ↑|302149|296977|🟢 +1.02× (+1.74%)|
|write disjoint 16T seconds [s] ·|2.02373|2.02784|—|
|write disjoint 16T keys_per_s [key-ops/s] ↑|721934|714554|🟢 +1.01× (+1.03%)|
|write disjoint 16T calls_per_s [calls/s] ↑|721.934|714.554|🟢 +1.01× (+1.03%)|
|write disjoint 16T gc_seconds [s] ↓|0.311598|0.30225|🔴 −1.03× (-3.09%)|
|write disjoint 16T attempted_keys [count] ·|487000|482000|—|
|write disjoint 16T committed_keys [count] ·|487000|482000|—|
|write disjoint 16T committed/s [keys/s] ↑|240645|238185|🟢 +1.01× (+1.03%)|
|write overlapping 1T seconds [s] ·|2.00008|2.0014|—|
|write overlapping 1T keys_per_s [key-ops/s] ↑|1.31994e+06|1.31504e+06|🟢 +1.004× (+0.37%)|
|write overlapping 1T calls_per_s [calls/s] ↑|1319.94|1315.04|🟢 +1.004× (+0.37%)|
|write overlapping 1T gc_seconds [s] ↓|0|0|⚪ 1.00× (0.00%)|
|write overlapping 1T attempted_keys [count] ·|880000|877000|—|
|write overlapping 1T committed_keys [count] ·|880000|877000|—|
|write overlapping 1T committed/s [keys/s] ↑|439981|438347|🟢 +1.004× (+0.37%)|
|write overlapping 2T seconds [s] ·|2.00302|2.0016|—|
|write overlapping 2T keys_per_s [key-ops/s] ↑|1.48775e+06|1.47181e+06|🟢 +1.01× (+1.08%)|
|write overlapping 2T calls_per_s [calls/s] ↑|1487.75|1471.81|🟢 +1.01× (+1.08%)|
|write overlapping 2T gc_seconds [s] ↓|0|0|⚪ 1.00× (0.00%)|
|write overlapping 2T attempted_keys [count] ·|1.192e+06|1.178e+06|—|
|write overlapping 2T committed_keys [count] ·|596000|589000|—|
|write overlapping 2T committed/s [keys/s] ↑|297550|294361|🟢 +1.01× (+1.08%)|
|write overlapping 4T seconds [s] ·|2.23231|2.00358|—|
|write overlapping 4T keys_per_s [key-ops/s] ↑|1.60372e+06|1.54613e+06|🟢 +1.04× (+3.73%)|
|write overlapping 4T calls_per_s [calls/s] ↑|1603.72|1546.13|🟢 +1.04× (+3.73%)|
|write overlapping 4T gc_seconds [s] ↓|0.320385|0.303846|🔴 −1.05× (-5.44%)|
|write overlapping 4T attempted_keys [count] ·|1.591e+06|1.376e+06|—|
|write overlapping 4T committed_keys [count] ·|398000|344000|—|
|write overlapping 4T committed/s [keys/s] ↑|178291|171792|🟢 +1.04× (+3.78%)|
|write overlapping 8T seconds [s] ·|2.00621|2.00636|—|
|write overlapping 8T keys_per_s [key-ops/s] ↑|2.31232e+06|1.9483e+06|🟢 +1.19× (+18.68%)|
|write overlapping 8T calls_per_s [calls/s] ↑|2312.32|1948.3|🟢 +1.19× (+18.68%)|
|write overlapping 8T gc_seconds [s] ↓|0|0.318374|— (+100.00%)|
|write overlapping 8T attempted_keys [count] ·|2.183e+06|1.849e+06|—|
|write overlapping 8T committed_keys [count] ·|273000|232000|—|
|write overlapping 8T committed/s [keys/s] ↑|136077|115134|🟢 +1.18× (+18.19%)|
|write overlapping 16T seconds [s] ·|2.01247|2.00405|—|
|write overlapping 16T keys_per_s [key-ops/s] ↑|2.50389e+06|2.82877e+06|🔴 −1.13× (-11.48%)|
|write overlapping 16T calls_per_s [calls/s] ↑|2503.89|2828.77|🔴 −1.13× (-11.48%)|
|write overlapping 16T gc_seconds [s] ↓|0.310067|0|—|
|write overlapping 16T attempted_keys [count] ·|2.442e+06|2.748e+06|—|
|write overlapping 16T committed_keys [count] ·|155000|173000|—|
|write overlapping 16T committed/s [keys/s] ↑|77019.8|86325|🔴 −1.12× (-10.78%)|
|write disjoint 1T attempted/s [keys/s] ·|462049|449510|—|
|write disjoint 1T success_pct [%] ↑|100|100|⚪ 1.00× (0.00%)|
|write disjoint 2T attempted/s [keys/s] ·|390177|389946|—|
|write disjoint 2T success_pct [%] ↑|100|100|⚪ 1.00× (0.00%)|
|write disjoint 4T attempted/s [keys/s] ·|349083|330429|—|
|write disjoint 4T success_pct [%] ↑|100|100|⚪ 1.00× (0.00%)|
|write disjoint 8T attempted/s [keys/s] ·|302149|296977|—|
|write disjoint 8T success_pct [%] ↑|100|100|⚪ 1.00× (0.00%)|
|write disjoint 16T attempted/s [keys/s] ·|240645|238185|—|
|write disjoint 16T success_pct [%] ↑|100|100|⚪ 1.00× (0.00%)|
|write overlapping 1T attempted/s [keys/s] ·|439981|438347|—|
|write overlapping 1T success_pct [%] ↑|100|100|⚪ 1.00× (0.00%)|
|write overlapping 2T attempted/s [keys/s] ·|595100|588722|—|
|write overlapping 2T success_pct [%] ↑|50|50|⚪ 1.00× (0.00%)|
|write overlapping 4T attempted/s [keys/s] ·|712716|687168|—|
|write overlapping 4T success_pct [%] ↑|25.0157|25|🟢 +1.001× (+0.06%)|
|write overlapping 8T attempted/s [keys/s] ·|1.08812e+06|916583|—|
|write overlapping 8T success_pct [%] ↑|12.5057|12.5473|🔴 −1.003× (-0.33%)|
|write overlapping 16T attempted/s [keys/s] ·|1.21343e+06|1.37122e+06|—|
|write overlapping 16T success_pct [%] ↑|6.34726|6.29549|🟢 +1.01× (+0.82%)|
|GC total (s) [s] ↓|0.942051|0.991139|🟢 +1.05× (+4.95%)|

## StorageManager

|Metric|Select A|#78|Select vs #78|
|---|---|---|---|
|random reserve median_ms [ms] ↓|0.551147|0.547568|🔴 −1.01× (-0.65%)|
|random reserve p90_ms [ms] ↓|0.578985|0.574768|🔴 −1.01× (-0.73%)|
|random reserve mean_ms [ms] ↓|0.560114|0.553754|🔴 −1.01× (-1.15%)|
|random reserve p99_ms [ms] ↓|0.662282|0.640968|🔴 −1.03× (-3.33%)|
|random storage median_ms [ms] ↓|0.143122|0.141142|🔴 −1.01× (-1.40%)|
|random storage p90_ms [ms] ↓|0.15099|0.147689|🔴 −1.02× (-2.23%)|
|random storage mean_ms [ms] ↓|0.145116|0.142689|🔴 −1.02× (-1.70%)|
|random storage p99_ms [ms] ↓|0.170609|0.166878|🔴 −1.02× (-2.24%)|
|random finish median_ms [ms] ↓|0.237483|0.235754|🔴 −1.01× (-0.73%)|
|random finish p90_ms [ms] ↓|0.246296|0.242896|🔴 −1.01× (-1.40%)|
|random finish mean_ms [ms] ↓|0.239826|0.237069|🔴 −1.01× (-1.16%)|
|random finish p99_ms [ms] ↓|0.26514|0.260564|🔴 −1.02× (-1.76%)|
|random cycle median_ms [ms] ↓|0.933183|0.926577|🔴 −1.01× (-0.71%)|
|random cycle p90_ms [ms] ↓|0.976458|0.960708|🔴 −1.02× (-1.64%)|
|random cycle mean_ms [ms] ↓|0.94435|0.933548|🔴 −1.01× (-1.16%)|
|random cycle p99_ms [ms] ↓|1.08829|1.06397|🔴 −1.02× (-2.29%)|
|random ordered median_ms [ms] ↓|0.0875415|0.0871038|🔴 −1.01× (-0.50%)|
|random ordered p90_ms [ms] ↓|0.0911225|0.0906084|🔴 −1.01× (-0.57%)|
|random ordered mean_ms [ms] ↓|0.0890087|0.088142|🔴 −1.01× (-0.98%)|
|random ordered p99_ms [ms] ↓|0.0992678|0.0953544|🔴 −1.04× (-4.10%)|
|overlapping reserve median_ms [ms] ↓|0.102177|0.101018|🔴 −1.01× (-1.15%)|
|overlapping reserve p90_ms [ms] ↓|0.117345|0.114154|🔴 −1.03× (-2.80%)|
|overlapping reserve mean_ms [ms] ↓|0.129217|0.127084|🔴 −1.02× (-1.68%)|
|overlapping reserve p99_ms [ms] ↓|0.567786|0.564892|🔴 −1.01× (-0.51%)|
|overlapping storage median_ms [ms] ↓|0.127162|0.125245|🔴 −1.02× (-1.53%)|
|overlapping storage p90_ms [ms] ↓|0.132428|0.130188|🔴 −1.02× (-1.72%)|
|overlapping storage mean_ms [ms] ↓|0.128545|0.126739|🔴 −1.01× (-1.43%)|
|overlapping storage p99_ms [ms] ↓|0.146098|0.142716|🔴 −1.02× (-2.37%)|
|overlapping finish median_ms [ms] ↓|0.226599|0.225157|🔴 −1.01× (-0.64%)|
|overlapping finish p90_ms [ms] ↓|0.232598|0.230603|🔴 −1.01× (-0.87%)|
|overlapping finish mean_ms [ms] ↓|0.228352|0.226287|🔴 −1.01× (-0.91%)|
|overlapping finish p99_ms [ms] ↓|0.244431|0.243494|🔴 −1.004× (-0.38%)|
|overlapping cycle median_ms [ms] ↓|0.457725|0.452949|🔴 −1.01× (-1.05%)|
|overlapping cycle p90_ms [ms] ↓|0.480011|0.471029|🔴 −1.02× (-1.91%)|
|overlapping cycle mean_ms [ms] ↓|0.486056|0.480404|🔴 −1.01× (-1.18%)|
|overlapping cycle p99_ms [ms] ↓|0.949396|0.946704|🔴 −1.003× (-0.28%)|
|overlapping ordered median_ms [ms] ↓|0.0856314|0.0853539|🔴 −1.003× (-0.33%)|
|overlapping ordered p90_ms [ms] ↓|0.0894275|0.0880305|🔴 −1.02× (-1.59%)|
|overlapping ordered mean_ms [ms] ↓|0.0865715|0.0860045|🔴 −1.01× (-0.66%)|
|overlapping ordered p99_ms [ms] ↓|0.0950228|0.0919271|🔴 −1.03× (-3.37%)|

## Inline CPU copy

|Metric|Select A|#78|Select vs #78|
|---|---|---|---|
|random clone and finish median_ms [ms] ↓|5.13202|5.12915|🔴 −1.001× (-0.06%)|
|random clone and finish p90_ms [ms] ↓|5.3406|5.33899|🔴 −1.0003× (-0.03%)|
|random clone and finish mean_ms [ms] ↓|5.20687|5.16998|🔴 −1.01× (-0.71%)|
|random clone and finish p99_ms [ms] ↓|5.8339|5.90293|🟢 +1.01× (+1.17%)|
|random inline cycle median_ms [ms] ↓|5.69819|5.69833|🟢 +1.00002× (+0.00242%)|
|random inline cycle p90_ms [ms] ↓|5.93479|5.91754|🔴 −1.003× (-0.29%)|
|random inline cycle mean_ms [ms] ↓|5.78385|5.75134|🔴 −1.01× (-0.57%)|
|random inline cycle p99_ms [ms] ↓|6.39872|6.73249|🟢 +1.05× (+4.96%)|
|overlapping clone and finish median_ms [ms] ↓|5.07849|5.08397|🟢 +1.001× (+0.11%)|
|overlapping clone and finish p90_ms [ms] ↓|5.14973|5.15153|🟢 +1.0004× (+0.04%)|
|overlapping clone and finish mean_ms [ms] ↓|5.38616|5.43113|🟢 +1.01× (+0.83%)|
|overlapping clone and finish p99_ms [ms] ↓|5.5305|6.79429|🟢 +1.23× (+18.60%)|
|overlapping inline cycle median_ms [ms] ↓|5.21294|5.22729|🟢 +1.003× (+0.27%)|
|overlapping inline cycle p90_ms [ms] ↓|5.49341|5.40179|🔴 −1.02× (-1.70%)|
|overlapping inline cycle mean_ms [ms] ↓|5.54627|5.59024|🟢 +1.01× (+0.79%)|
|overlapping inline cycle p99_ms [ms] ↓|5.96254|6.98362|🟢 +1.17× (+14.62%)|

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
|random decode median_ms [ms] ↓|0.0250004|0.0252724|🟢 +1.01× (+1.08%)|
|random decode p90_ms [ms] ↓|0.0269916|0.0272486|🟢 +1.01× (+0.94%)|
|random decode mean_ms [ms] ↓|0.0257333|0.0261302|🟢 +1.02× (+1.52%)|
|random decode p99_ms [ms] ↓|0.0376273|0.0373293|🔴 −1.01× (-0.80%)|
|random reserve median_ms [ms] ↓|0.600098|0.58442|🔴 −1.03× (-2.68%)|
|random reserve p90_ms [ms] ↓|0.63191|0.622828|🔴 −1.01× (-1.46%)|
|random reserve mean_ms [ms] ↓|0.598407|0.581551|🔴 −1.03× (-2.90%)|
|random reserve p99_ms [ms] ↓|0.674868|0.690367|🟢 +1.02× (+2.25%)|
|random read median_ms [ms] ↓|0.0608228|0.060753|🔴 −1.001× (-0.11%)|
|random read p90_ms [ms] ↓|0.0624247|0.0631195|🟢 +1.01× (+1.10%)|
|random read mean_ms [ms] ↓|0.0613213|0.0619459|🟢 +1.01× (+1.01%)|
|random read p99_ms [ms] ↓|0.0670981|0.0692047|🟢 +1.03× (+3.04%)|
|random views median_ms [ms] ↓|1.60966|1.6107|🟢 +1.001× (+0.06%)|
|random views p90_ms [ms] ↓|1.65848|1.68128|🟢 +1.01× (+1.36%)|
|random views mean_ms [ms] ↓|1.86364|1.883|🟢 +1.01× (+1.03%)|
|random views p99_ms [ms] ↓|1.74585|2.64613|🟢 +1.52× (+34.02%)|
|random finish median_ms [ms] ↓|0.219714|0.218408|🔴 −1.01× (-0.60%)|
|random finish p90_ms [ms] ↓|0.239998|0.236496|🔴 −1.01× (-1.48%)|
|random finish mean_ms [ms] ↓|0.22208|0.221743|🔴 −1.002× (-0.15%)|
|random finish p99_ms [ms] ↓|0.275966|0.314536|🟢 +1.14× (+12.26%)|
|random cycle median_ms [ms] ↓|2.5244|2.49677|🔴 −1.01× (-1.11%)|
|random cycle p90_ms [ms] ↓|2.59493|2.60567|🟢 +1.004× (+0.41%)|
|random cycle mean_ms [ms] ↓|2.75366|2.77261|🟢 +1.01× (+0.68%)|
|random cycle p99_ms [ms] ↓|2.93394|3.61744|🟢 +1.23× (+18.89%)|
|overlapping decode median_ms [ms] ↓|0.024681|0.0253301|🟢 +1.03× (+2.56%)|
|overlapping decode p90_ms [ms] ↓|0.0270326|0.0270121|🔴 −1.001× (-0.08%)|
|overlapping decode mean_ms [ms] ↓|0.0257775|0.025875|🟢 +1.004× (+0.38%)|
|overlapping decode p99_ms [ms] ↓|0.0435319|0.0327118|🔴 −1.33× (-33.08%)|
|overlapping reserve median_ms [ms] ↓|0.407368|0.416062|🟢 +1.02× (+2.09%)|
|overlapping reserve p90_ms [ms] ↓|0.595173|0.58954|🔴 −1.01× (-0.96%)|
|overlapping reserve mean_ms [ms] ↓|0.432148|0.434282|🟢 +1.005× (+0.49%)|
|overlapping reserve p99_ms [ms] ↓|0.663791|0.637658|🔴 −1.04× (-4.10%)|
|overlapping read median_ms [ms] ↓|0.0581807|0.0581462|🔴 −1.001× (-0.06%)|
|overlapping read p90_ms [ms] ↓|0.0619162|0.0608806|🔴 −1.02× (-1.70%)|
|overlapping read mean_ms [ms] ↓|0.0600185|0.0587765|🔴 −1.02× (-2.11%)|
|overlapping read p99_ms [ms] ↓|0.0678431|0.0653118|🔴 −1.04× (-3.88%)|
|overlapping views median_ms [ms] ↓|1.61159|1.61615|🟢 +1.003× (+0.28%)|
|overlapping views p90_ms [ms] ↓|1.68901|1.68856|🔴 −1.0003× (-0.03%)|
|overlapping views mean_ms [ms] ↓|2.0852|2.09355|🟢 +1.004× (+0.40%)|
|overlapping views p99_ms [ms] ↓|1.8623|2.16462|🟢 +1.16× (+13.97%)|
|overlapping finish median_ms [ms] ↓|0.17856|0.174473|🔴 −1.02× (-2.34%)|
|overlapping finish p90_ms [ms] ↓|0.224393|0.222329|🔴 −1.01× (-0.93%)|
|overlapping finish mean_ms [ms] ↓|0.19094|0.186621|🔴 −1.02× (-2.31%)|
|overlapping finish p99_ms [ms] ↓|0.455359|0.277476|🔴 −1.64× (-64.11%)|
|overlapping cycle median_ms [ms] ↓|2.29088|2.27679|🔴 −1.01× (-0.62%)|
|overlapping cycle p90_ms [ms] ↓|2.54455|2.52565|🔴 −1.01× (-0.75%)|
|overlapping cycle mean_ms [ms] ↓|2.81294|2.7711|🔴 −1.02× (-1.51%)|
|overlapping cycle p99_ms [ms] ↓|3.1542|3.21673|🟢 +1.02× (+1.94%)|
