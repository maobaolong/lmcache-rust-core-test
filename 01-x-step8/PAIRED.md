# Interleaved runs of x-step8 (line1) vs Previous Step 7 #42 (line1)

[All trials](README.md) · [Individual pairs](paired.csv) · [Run timeline](../timeline.csv)

Only rounds containing both builds on the same CPU set appear below. The first control block predates all of these pairs. Even rounds ran the control first. Odd rounds ran the candidate first. This table compares the medians in that block. All of these trials also count in the main report. The ObjectKey summary counts the 58 core rows. Worker timings are scheduling diagnostics. See the [measurement rules](../METHOD.md).

|Suite|Round IDs|Comparable|Faster|Slower|Loss >10%|Lowest change|
|---|---|---|---|---|---|---|
|ObjectKey|12,13,14,15,16,17,18|58|34|24|0|write overlapping 16T committed/s (-5.69%)|
|StorageManager|12,13,14,15,16,17,18|40|35|5|0|random reserve p99_ms (-4.57%)|
|Inline CPU copy|12,13,14|16|16|0|0|overlapping clone and finish p90_ms (+20.39%)|
|Worker diagnostics|43,44,45,46,47,48,49,50,51,52,53,54,55,56|20|6|13|0|1T max_ms (-4.40%)|
|Packed key cycle|27,28,29,30,31,32,33|48|43|5|0|overlapping finish p99_ms (-4.36%)|

## ObjectKey

|Metric|x-step8 (line1) A|Previous Step 7 #42 (line1)|x-step8 (line1) vs Previous Step 7 #42 (line1)|
|---|---|---|---|
|fill (s) [s] ↓|1.79114|1.78335|🔴 −1.004× (-0.44%)|
|fill (keys/s) [keys/s] ↑|558304|560743|🔴 −1.004× (-0.43%)|
|peak RSS after fill (MiB) [MiB] ↓|762.363|762|🔴 −1.0005× (-0.05%)|
|GC tracked objects [count] ↓|210572|210465|🔴 −1.001× (-0.05%)|
|GC median (ms) [ms] ↓|32.2056|31.8183|🔴 −1.01× (-1.22%)|
|GC 1 (ms) [ms] ↓|34.2496|32.7849|🔴 −1.04× (-4.47%)|
|GC 2 (ms) [ms] ↓|32.0099|31.8637|🔴 −1.005× (-0.46%)|
|GC 3 (ms) [ms] ↓|32.0514|31.8183|🔴 −1.01× (-0.73%)|
|reserve_write median_ms [ms] ↓|1.39009|1.41177|🟢 +1.02× (+1.54%)|
|reserve_write p90_ms [ms] ↓|1.52609|1.5457|🟢 +1.01× (+1.27%)|
|reserve_write mean_ms [ms] ↓|1.38236|1.39736|🟢 +1.01× (+1.07%)|
|reserve_write p99_ms [ms] ↓|1.68728|1.65558|🔴 −1.02× (-1.91%)|
|finish_write median_ms [ms] ↓|0.329531|0.33144|🟢 +1.01× (+0.58%)|
|finish_write p90_ms [ms] ↓|0.350173|0.349494|🔴 −1.002× (-0.19%)|
|finish_write mean_ms [ms] ↓|0.328119|0.329337|🟢 +1.004× (+0.37%)|
|finish_write p99_ms [ms] ↓|0.378237|0.376931|🔴 −1.003× (-0.35%)|
|reserve_read median_ms [ms] ↓|1.34264|1.31141|🔴 −1.02× (-2.38%)|
|reserve_read p90_ms [ms] ↓|1.43349|1.41245|🔴 −1.01× (-1.49%)|
|reserve_read mean_ms [ms] ↓|1.3345|1.30544|🔴 −1.02× (-2.23%)|
|reserve_read p99_ms [ms] ↓|1.84008|1.76903|🔴 −1.04× (-4.02%)|
|unsafe_read median_ms [ms] ↓|0.325084|0.32793|🟢 +1.01× (+0.87%)|
|unsafe_read p90_ms [ms] ↓|0.715586|0.706329|🔴 −1.01× (-1.31%)|
|unsafe_read mean_ms [ms] ↓|0.366326|0.366602|🟢 +1.001× (+0.08%)|
|unsafe_read p99_ms [ms] ↓|0.786588|0.785471|🔴 −1.001× (-0.14%)|
|finish_read median_ms [ms] ↓|0.0620235|0.0623516|🟢 +1.01× (+0.53%)|
|finish_read p90_ms [ms] ↓|0.072161|0.071977|🔴 −1.003× (-0.26%)|
|finish_read mean_ms [ms] ↓|0.0622846|0.0620115|🔴 −1.004× (-0.44%)|
|finish_read p99_ms [ms] ↓|0.077948|0.0776888|🔴 −1.003× (-0.33%)|
|touch median_ms [ms] ↓|0.454669|0.450042|🔴 −1.01× (-1.03%)|
|touch p90_ms [ms] ↓|0.479275|0.474842|🔴 −1.01× (-0.93%)|
|touch mean_ms [ms] ↓|0.451593|0.445585|🔴 −1.01× (-1.35%)|
|touch p99_ms [ms] ↓|0.501526|0.495971|🔴 −1.01× (-1.12%)|
|evict median_ms [ms] ↓|0.461954|0.462305|🟢 +1.001× (+0.08%)|
|evict p90_ms [ms] ↓|0.492165|0.489707|🔴 −1.01× (-0.50%)|
|evict mean_ms [ms] ↓|0.463822|0.465757|🟢 +1.004× (+0.42%)|
|evict p99_ms [ms] ↓|0.526334|0.516761|🔴 −1.02× (-1.85%)|
|read disjoint 1T seconds [s] ·|2.00073|2.001|—|
|read disjoint 1T keys_per_s [key-ops/s] ↑|2.38008e+06|2.33046e+06|🟢 +1.02× (+2.13%)|
|read disjoint 1T calls_per_s [calls/s] ↑|2380.08|2330.46|🟢 +1.02× (+2.13%)|
|read disjoint 1T gc_seconds [s] ↓|0|0|⚪ 1.00× (0.00%)|
|read disjoint 2T seconds [s] ·|2.00141|2.00161|—|
|read disjoint 2T keys_per_s [key-ops/s] ↑|2.35144e+06|2.29326e+06|🟢 +1.03× (+2.54%)|
|read disjoint 2T calls_per_s [calls/s] ↑|2351.44|2293.26|🟢 +1.03× (+2.54%)|
|read disjoint 2T gc_seconds [s] ↓|0|0|⚪ 1.00× (0.00%)|
|read disjoint 4T seconds [s] ·|2.00237|2.00289|—|
|read disjoint 4T keys_per_s [key-ops/s] ↑|2.36965e+06|2.26648e+06|🟢 +1.05× (+4.55%)|
|read disjoint 4T calls_per_s [calls/s] ↑|2369.65|2266.48|🟢 +1.05× (+4.55%)|
|read disjoint 4T gc_seconds [s] ↓|0|0|⚪ 1.00× (0.00%)|
|read disjoint 8T seconds [s] ·|2.00522|2.00611|—|
|read disjoint 8T keys_per_s [key-ops/s] ↑|2.34453e+06|2.18924e+06|🟢 +1.07× (+7.09%)|
|read disjoint 8T calls_per_s [calls/s] ↑|2344.53|2189.24|🟢 +1.07× (+7.09%)|
|read disjoint 8T gc_seconds [s] ↓|0|0|⚪ 1.00× (0.00%)|
|read disjoint 16T seconds [s] ·|2.01076|2.0115|—|
|read disjoint 16T keys_per_s [key-ops/s] ↑|2.27896e+06|2.13155e+06|🟢 +1.07× (+6.92%)|
|read disjoint 16T calls_per_s [calls/s] ↑|2278.96|2131.55|🟢 +1.07× (+6.92%)|
|read disjoint 16T gc_seconds [s] ↓|0|0|⚪ 1.00× (0.00%)|
|read overlapping 1T seconds [s] ·|2.00016|2.00019|—|
|read overlapping 1T keys_per_s [key-ops/s] ↑|1.33721e+07|1.31701e+07|🟢 +1.02× (+1.53%)|
|read overlapping 1T calls_per_s [calls/s] ↑|13372.1|13170.1|🟢 +1.02× (+1.53%)|
|read overlapping 1T gc_seconds [s] ↓|0|0|⚪ 1.00× (0.00%)|
|read overlapping 2T seconds [s] ·|2.00039|2.00043|—|
|read overlapping 2T keys_per_s [key-ops/s] ↑|1.181e+07|1.17287e+07|🟢 +1.01× (+0.69%)|
|read overlapping 2T calls_per_s [calls/s] ↑|11810|11728.7|🟢 +1.01× (+0.69%)|
|read overlapping 2T gc_seconds [s] ↓|0|0|⚪ 1.00× (0.00%)|
|read overlapping 4T seconds [s] ·|2.00074|2.0009|—|
|read overlapping 4T keys_per_s [key-ops/s] ↑|1.15711e+07|1.15035e+07|🟢 +1.01× (+0.59%)|
|read overlapping 4T calls_per_s [calls/s] ↑|11571.1|11503.5|🟢 +1.01× (+0.59%)|
|read overlapping 4T gc_seconds [s] ↓|0|0|⚪ 1.00× (0.00%)|
|read overlapping 8T seconds [s] ·|2.00155|2.00158|—|
|read overlapping 8T keys_per_s [key-ops/s] ↑|1.12521e+07|1.11287e+07|🟢 +1.01× (+1.11%)|
|read overlapping 8T calls_per_s [calls/s] ↑|11252.1|11128.7|🟢 +1.01× (+1.11%)|
|read overlapping 8T gc_seconds [s] ↓|0|0|⚪ 1.00× (0.00%)|
|read overlapping 16T seconds [s] ·|2.00394|2.00351|—|
|read overlapping 16T keys_per_s [key-ops/s] ↑|1.00619e+07|1.00219e+07|🟢 +1.004× (+0.40%)|
|read overlapping 16T calls_per_s [calls/s] ↑|10061.9|10021.9|🟢 +1.004× (+0.40%)|
|read overlapping 16T gc_seconds [s] ↓|0|0|⚪ 1.00× (0.00%)|
|write disjoint 1T seconds [s] ·|2.00142|2.0008|—|
|write disjoint 1T keys_per_s [key-ops/s] ↑|1.46558e+06|1.47143e+06|🔴 −1.004× (-0.40%)|
|write disjoint 1T calls_per_s [calls/s] ↑|1465.58|1471.43|🔴 −1.004× (-0.40%)|
|write disjoint 1T gc_seconds [s] ↓|0|0|⚪ 1.00× (0.00%)|
|write disjoint 1T attempted_keys [count] ·|978000|982000|—|
|write disjoint 1T committed_keys [count] ·|978000|982000|—|
|write disjoint 1T committed/s [keys/s] ↑|488527|490475|🔴 −1.004× (-0.40%)|
|write disjoint 2T seconds [s] ·|2.00248|2.00651|—|
|write disjoint 2T keys_per_s [key-ops/s] ↑|1.17931e+06|864073|🟢 +1.36× (+36.48%)|
|write disjoint 2T calls_per_s [calls/s] ↑|1179.31|864.073|🟢 +1.36× (+36.48%)|
|write disjoint 2T gc_seconds [s] ↓|0|0|⚪ 1.00× (0.00%)|
|write disjoint 2T attempted_keys [count] ·|788000|577000|—|
|write disjoint 2T committed_keys [count] ·|788000|577000|—|
|write disjoint 2T committed/s [keys/s] ↑|393104|288024|🟢 +1.36× (+36.48%)|
|write disjoint 4T seconds [s] ·|2.00485|2.01481|—|
|write disjoint 4T keys_per_s [key-ops/s] ↑|1.0667e+06|603862|🟢 +1.77× (+76.65%)|
|write disjoint 4T calls_per_s [calls/s] ↑|1066.7|603.862|🟢 +1.77× (+76.65%)|
|write disjoint 4T gc_seconds [s] ↓|0|0.282733|— (+100.00%)|
|write disjoint 4T attempted_keys [count] ·|713000|418000|—|
|write disjoint 4T committed_keys [count] ·|713000|418000|—|
|write disjoint 4T committed/s [keys/s] ↑|355567|201287|🟢 +1.77× (+76.65%)|
|write disjoint 8T seconds [s] ·|2.01308|2.03359|—|
|write disjoint 8T keys_per_s [key-ops/s] ↑|883266|383265|🟢 +2.30× (+130.46%)|
|write disjoint 8T calls_per_s [calls/s] ↑|883.266|383.265|🟢 +2.30× (+130.46%)|
|write disjoint 8T gc_seconds [s] ↓|0|0.283941|— (+100.00%)|
|write disjoint 8T attempted_keys [count] ·|592000|260000|—|
|write disjoint 8T committed_keys [count] ·|592000|260000|—|
|write disjoint 8T committed/s [keys/s] ↑|294422|127755|🟢 +2.30× (+130.46%)|
|write disjoint 16T seconds [s] ·|2.03134|2.08502|—|
|write disjoint 16T keys_per_s [key-ops/s] ↑|846314|371701|🟢 +2.28× (+127.69%)|
|write disjoint 16T calls_per_s [calls/s] ↑|846.314|371.701|🟢 +2.28× (+127.69%)|
|write disjoint 16T gc_seconds [s] ↓|0|0.294477|— (+100.00%)|
|write disjoint 16T attempted_keys [count] ·|573000|258000|—|
|write disjoint 16T committed_keys [count] ·|573000|258000|—|
|write disjoint 16T committed/s [keys/s] ↑|282105|123900|🟢 +2.28× (+127.69%)|
|write overlapping 1T seconds [s] ·|2.00111|2.00149|—|
|write overlapping 1T keys_per_s [key-ops/s] ↑|1.40414e+06|1.46549e+06|🔴 −1.04× (-4.19%)|
|write overlapping 1T calls_per_s [calls/s] ↑|1404.14|1465.49|🔴 −1.04× (-4.19%)|
|write overlapping 1T gc_seconds [s] ↓|0|0|⚪ 1.00× (0.00%)|
|write overlapping 1T attempted_keys [count] ·|937000|978000|—|
|write overlapping 1T committed_keys [count] ·|937000|978000|—|
|write overlapping 1T committed/s [keys/s] ↑|468047|488498|🔴 −1.04× (-4.19%)|
|write overlapping 2T seconds [s] ·|2.00243|2.0019|—|
|write overlapping 2T keys_per_s [key-ops/s] ↑|1.57559e+06|1.52605e+06|🟢 +1.03× (+3.25%)|
|write overlapping 2T calls_per_s [calls/s] ↑|1575.59|1526.05|🟢 +1.03× (+3.25%)|
|write overlapping 2T gc_seconds [s] ↓|0|0|⚪ 1.00× (0.00%)|
|write overlapping 2T attempted_keys [count] ·|1.262e+06|1.222e+06|—|
|write overlapping 2T committed_keys [count] ·|631000|611000|—|
|write overlapping 2T committed/s [keys/s] ↑|315118|305210|🟢 +1.03× (+3.25%)|
|write overlapping 4T seconds [s] ·|2.00309|2.00271|—|
|write overlapping 4T keys_per_s [key-ops/s] ↑|1.6352e+06|1.46779e+06|🟢 +1.11× (+11.41%)|
|write overlapping 4T calls_per_s [calls/s] ↑|1635.2|1467.79|🟢 +1.11× (+11.41%)|
|write overlapping 4T gc_seconds [s] ↓|0.283325|0.267305|🔴 −1.06× (-5.99%)|
|write overlapping 4T attempted_keys [count] ·|1.455e+06|1.307e+06|—|
|write overlapping 4T committed_keys [count] ·|364000|327000|—|
|write overlapping 4T committed/s [keys/s] ↑|181800|163199|🟢 +1.11× (+11.40%)|
|write overlapping 8T seconds [s] ·|2.00497|2.00482|—|
|write overlapping 8T keys_per_s [key-ops/s] ↑|2.34516e+06|2.11536e+06|🟢 +1.11× (+10.86%)|
|write overlapping 8T calls_per_s [calls/s] ↑|2345.16|2115.36|🟢 +1.11× (+10.86%)|
|write overlapping 8T gc_seconds [s] ↓|0|0|⚪ 1.00× (0.00%)|
|write overlapping 8T attempted_keys [count] ·|2.213e+06|1.993e+06|—|
|write overlapping 8T committed_keys [count] ·|280000|250000|—|
|write overlapping 8T committed/s [keys/s] ↑|139683|124844|🟢 +1.12× (+11.89%)|
|write overlapping 16T seconds [s] ·|2.00817|2.0076|—|
|write overlapping 16T keys_per_s [key-ops/s] ↑|2.46807e+06|2.56977e+06|🔴 −1.04× (-3.96%)|
|write overlapping 16T calls_per_s [calls/s] ↑|2468.07|2569.77|🔴 −1.04× (-3.96%)|
|write overlapping 16T gc_seconds [s] ↓|0.269316|0|—|
|write overlapping 16T attempted_keys [count] ·|2.403e+06|2.497e+06|—|
|write overlapping 16T committed_keys [count] ·|153000|162000|—|
|write overlapping 16T committed/s [keys/s] ↑|76147.2|80741.5|🔴 −1.06× (-5.69%)|
|write disjoint 1T attempted/s [keys/s] ·|488527|490475|—|
|write disjoint 1T success_pct [%] ↑|100|100|⚪ 1.00× (0.00%)|
|write disjoint 2T attempted/s [keys/s] ·|393104|288024|—|
|write disjoint 2T success_pct [%] ↑|100|100|⚪ 1.00× (0.00%)|
|write disjoint 4T attempted/s [keys/s] ·|355567|201287|—|
|write disjoint 4T success_pct [%] ↑|100|100|⚪ 1.00× (0.00%)|
|write disjoint 8T attempted/s [keys/s] ·|294422|127755|—|
|write disjoint 8T success_pct [%] ↑|100|100|⚪ 1.00× (0.00%)|
|write disjoint 16T attempted/s [keys/s] ·|282105|123900|—|
|write disjoint 16T success_pct [%] ↑|100|100|⚪ 1.00× (0.00%)|
|write overlapping 1T attempted/s [keys/s] ·|468047|488498|—|
|write overlapping 1T success_pct [%] ↑|100|100|⚪ 1.00× (0.00%)|
|write overlapping 2T attempted/s [keys/s] ·|630236|610420|—|
|write overlapping 2T success_pct [%] ↑|50|50|⚪ 1.00× (0.00%)|
|write overlapping 4T attempted/s [keys/s] ·|726700|652297|—|
|write overlapping 4T success_pct [%] ↑|25.0334|25|🟢 +1.001× (+0.13%)|
|write overlapping 8T attempted/s [keys/s] ·|1.10231e+06|995258|—|
|write overlapping 8T success_pct [%] ↑|12.5598|12.5463|🟢 +1.001× (+0.11%)|
|write overlapping 16T attempted/s [keys/s] ·|1.19596e+06|1.24452e+06|—|
|write overlapping 16T success_pct [%] ↑|6.41166|6.48779|🔴 −1.01× (-1.17%)|
|GC total (s) [s] ↓|0.566184|1.14019|🟢 +2.01× (+50.34%)|

## StorageManager

|Metric|x-step8 (line1) A|Previous Step 7 #42 (line1)|x-step8 (line1) vs Previous Step 7 #42 (line1)|
|---|---|---|---|
|random reserve median_ms [ms] ↓|0.478363|0.458278|🔴 −1.04× (-4.38%)|
|random reserve p90_ms [ms] ↓|0.509257|0.487293|🔴 −1.05× (-4.51%)|
|random reserve mean_ms [ms] ↓|0.478098|0.460068|🔴 −1.04× (-3.92%)|
|random reserve p99_ms [ms] ↓|0.565943|0.54121|🔴 −1.05× (-4.57%)|
|random storage median_ms [ms] ↓|0.132903|0.379359|🟢 +2.85× (+64.97%)|
|random storage p90_ms [ms] ↓|0.144455|0.402962|🟢 +2.79× (+64.15%)|
|random storage mean_ms [ms] ↓|0.131357|0.371359|🟢 +2.83× (+64.63%)|
|random storage p99_ms [ms] ↓|0.157688|0.455226|🟢 +2.89× (+65.36%)|
|random finish median_ms [ms] ↓|0.217164|0.483232|🟢 +2.23× (+55.06%)|
|random finish p90_ms [ms] ↓|0.235496|0.518187|🟢 +2.20× (+54.55%)|
|random finish mean_ms [ms] ↓|0.213004|0.474367|🟢 +2.23× (+55.10%)|
|random finish p99_ms [ms] ↓|0.246937|0.557825|🟢 +2.26× (+55.73%)|
|random cycle median_ms [ms] ↓|0.830497|1.32265|🟢 +1.59× (+37.21%)|
|random cycle p90_ms [ms] ↓|0.889439|1.41613|🟢 +1.59× (+37.19%)|
|random cycle mean_ms [ms] ↓|0.826376|1.30696|🟢 +1.58× (+36.77%)|
|random cycle p99_ms [ms] ↓|0.959636|1.50886|🟢 +1.57× (+36.40%)|
|random ordered median_ms [ms] ↓|0.08026|0.133962|🟢 +1.67× (+40.09%)|
|random ordered p90_ms [ms] ↓|0.086586|0.141683|🟢 +1.64× (+38.89%)|
|random ordered mean_ms [ms] ↓|0.0793137|0.130383|🟢 +1.64× (+39.17%)|
|random ordered p99_ms [ms] ↓|0.0912531|0.157459|🟢 +1.73× (+42.05%)|
|overlapping reserve median_ms [ms] ↓|0.092012|0.172919|🟢 +1.88× (+46.79%)|
|overlapping reserve p90_ms [ms] ↓|0.108754|0.243204|🟢 +2.24× (+55.28%)|
|overlapping reserve mean_ms [ms] ↓|0.112028|0.195647|🟢 +1.75× (+42.74%)|
|overlapping reserve p99_ms [ms] ↓|0.493777|0.473358|🔴 −1.04× (-4.31%)|
|overlapping storage median_ms [ms] ↓|0.115658|0.345916|🟢 +2.99× (+66.56%)|
|overlapping storage p90_ms [ms] ↓|0.126089|0.373343|🟢 +2.96× (+66.23%)|
|overlapping storage mean_ms [ms] ↓|0.113722|0.343389|🟢 +3.02× (+66.88%)|
|overlapping storage p99_ms [ms] ↓|0.13392|0.410701|🟢 +3.07× (+67.39%)|
|overlapping finish median_ms [ms] ↓|0.206736|0.474243|🟢 +2.29× (+56.41%)|
|overlapping finish p90_ms [ms] ↓|0.220663|0.503568|🟢 +2.28× (+56.18%)|
|overlapping finish mean_ms [ms] ↓|0.20569|0.468349|🟢 +2.28× (+56.08%)|
|overlapping finish p99_ms [ms] ↓|0.230684|0.536073|🟢 +2.32× (+56.97%)|
|overlapping cycle median_ms [ms] ↓|0.416809|0.996672|🟢 +2.39× (+58.18%)|
|overlapping cycle p90_ms [ms] ↓|0.462966|1.07939|🟢 +2.33× (+57.11%)|
|overlapping cycle mean_ms [ms] ↓|0.435778|0.99663|🟢 +2.29× (+56.27%)|
|overlapping cycle p99_ms [ms] ↓|0.842007|1.34238|🟢 +1.59× (+37.27%)|
|overlapping ordered median_ms [ms] ↓|0.078761|0.132789|🟢 +1.69× (+40.69%)|
|overlapping ordered p90_ms [ms] ↓|0.084735|0.142319|🟢 +1.68× (+40.46%)|
|overlapping ordered mean_ms [ms] ↓|0.0768267|0.131459|🟢 +1.71× (+41.56%)|
|overlapping ordered p99_ms [ms] ↓|0.0886959|0.149361|🟢 +1.68× (+40.62%)|

## Inline CPU copy

|Metric|x-step8 (line1) A|Previous Step 7 #42 (line1)|x-step8 (line1) vs Previous Step 7 #42 (line1)|
|---|---|---|---|
|random clone and finish median_ms [ms] ↓|4.73739|6.17664|🟢 +1.30× (+23.30%)|
|random clone and finish p90_ms [ms] ↓|5.00986|6.5784|🟢 +1.31× (+23.84%)|
|random clone and finish mean_ms [ms] ↓|4.70909|6.52095|🟢 +1.38× (+27.79%)|
|random clone and finish p99_ms [ms] ↓|5.35753|7.30137|🟢 +1.36× (+26.62%)|
|random inline cycle median_ms [ms] ↓|5.24285|6.67318|🟢 +1.27× (+21.43%)|
|random inline cycle p90_ms [ms] ↓|5.53802|7.08302|🟢 +1.28× (+21.81%)|
|random inline cycle mean_ms [ms] ↓|5.21465|7.00584|🟢 +1.34× (+25.57%)|
|random inline cycle p99_ms [ms] ↓|5.89067|7.84741|🟢 +1.33× (+24.93%)|
|overlapping clone and finish median_ms [ms] ↓|4.67118|5.98466|🟢 +1.28× (+21.95%)|
|overlapping clone and finish p90_ms [ms] ↓|5.07441|6.37426|🟢 +1.26× (+20.39%)|
|overlapping clone and finish mean_ms [ms] ↓|4.68617|6.15714|🟢 +1.31× (+23.89%)|
|overlapping clone and finish p99_ms [ms] ↓|5.19777|6.8894|🟢 +1.33× (+24.55%)|
|overlapping inline cycle median_ms [ms] ↓|4.78968|6.18592|🟢 +1.29× (+22.57%)|
|overlapping inline cycle p90_ms [ms] ↓|5.21898|6.68214|🟢 +1.28× (+21.90%)|
|overlapping inline cycle mean_ms [ms] ↓|4.81676|6.36848|🟢 +1.32× (+24.37%)|
|overlapping inline cycle p99_ms [ms] ↓|5.57873|7.15533|🟢 +1.28× (+22.03%)|

## Worker diagnostics

|Metric|x-step8 (line1) A|Previous Step 7 #42 (line1)|x-step8 (line1) vs Previous Step 7 #42 (line1)|
|---|---|---|---|
|1T switches [count] ↓|2|2|⚪ 1.00× (0.00%)|
|1T p50_ms [ms] ↓|0.198976|0.199086|🟢 +1.001× (+0.06%)|
|1T p99_ms [ms] ↓|0.31007|0.309092|🔴 −1.003× (-0.32%)|
|1T max_ms [ms] ↓|0.357078|0.342035|🔴 −1.04× (-4.40%)|
|1T min_cycles [count] ·|9710|9687.5|—|
|1T max_cycles [count] ·|9710|9687.5|—|
|1T total_cycles [count] ·|9710|9687.5|—|
|2T switches [count] ↓|7345.5|7344|🔴 −1.0002× (-0.02%)|
|2T p50_ms [ms] ↓|0.256049|0.255205|🔴 −1.003× (-0.33%)|
|2T p99_ms [ms] ↓|0.906529|0.905793|🔴 −1.001× (-0.08%)|
|2T max_ms [ms] ↓|5.43979|5.49983|🟢 +1.01× (+1.09%)|
|2T min_cycles [count] ·|4227|4227.5|—|
|2T max_cycles [count] ·|4283|4295.5|—|
|2T total_cycles [count] ·|8503|8531.5|—|
|4T switches [count] ↓|7371.5|7378|🟢 +1.001× (+0.09%)|
|4T p50_ms [ms] ↓|0.263541|0.25266|🔴 −1.04× (-4.31%)|
|4T p99_ms [ms] ↓|2.03135|2.03092|🔴 −1.0002× (-0.02%)|
|4T max_ms [ms] ↓|7.10297|7.14511|🟢 +1.01× (+0.59%)|
|4T min_cycles [count] ·|2078|2095|—|
|4T max_cycles [count] ·|2125.5|2164.5|—|
|4T total_cycles [count] ·|8389.5|8543.5|—|
|8T switches [count] ↓|7383|7393.5|🟢 +1.001× (+0.14%)|
|8T p50_ms [ms] ↓|0.270891|0.264403|🔴 −1.02× (-2.45%)|
|8T p99_ms [ms] ↓|4.31873|4.29726|🔴 −1.005× (-0.50%)|
|8T max_ms [ms] ↓|9.56186|9.48008|🔴 −1.01× (-0.86%)|
|8T min_cycles [count] ·|999.5|1023.5|—|
|8T max_cycles [count] ·|1045.5|1064.5|—|
|8T total_cycles [count] ·|8157.5|8360|—|
|16T switches [count] ↓|13467.5|13452|🔴 −1.001× (-0.12%)|
|16T p50_ms [ms] ↓|4.69372|4.68596|🔴 −1.002× (-0.17%)|
|16T p99_ms [ms] ↓|5.25384|5.24132|🔴 −1.002× (-0.24%)|
|16T max_ms [ms] ↓|14.7653|15.0813|🟢 +1.02× (+2.10%)|
|16T min_cycles [count] ·|433.5|447.5|—|
|16T max_cycles [count] ·|472.5|499.5|—|
|16T total_cycles [count] ·|7265.5|7492.5|—|

## Packed key cycle

|Metric|x-step8 (line1) A|Previous Step 7 #42 (line1)|x-step8 (line1) vs Previous Step 7 #42 (line1)|
|---|---|---|---|
|random decode median_ms [ms] ↓|0.0210599|0.021931|🟢 +1.04× (+3.97%)|
|random decode p90_ms [ms] ↓|0.024427|0.0240959|🔴 −1.01× (-1.37%)|
|random decode mean_ms [ms] ↓|0.0218517|0.0225693|🟢 +1.03× (+3.18%)|
|random decode p99_ms [ms] ↓|0.032821|0.0339882|🟢 +1.04× (+3.43%)|
|random reserve median_ms [ms] ↓|0.531044|0.571859|🟢 +1.08× (+7.14%)|
|random reserve p90_ms [ms] ↓|0.605764|0.629725|🟢 +1.04× (+3.81%)|
|random reserve mean_ms [ms] ↓|0.531127|0.572898|🟢 +1.08× (+7.29%)|
|random reserve p99_ms [ms] ↓|0.689308|0.718601|🟢 +1.04× (+4.08%)|
|random read median_ms [ms] ↓|0.0496195|0.0502054|🟢 +1.01× (+1.17%)|
|random read p90_ms [ms] ↓|0.057122|0.0566691|🔴 −1.01× (-0.80%)|
|random read mean_ms [ms] ↓|0.0510652|0.051983|🟢 +1.02× (+1.77%)|
|random read p99_ms [ms] ↓|0.0734809|0.072154|🔴 −1.02× (-1.84%)|
|random views median_ms [ms] ↓|1.24047|1.54158|🟢 +1.24× (+19.53%)|
|random views p90_ms [ms] ↓|1.44797|1.62142|🟢 +1.12× (+10.70%)|
|random views mean_ms [ms] ↓|1.63652|1.76134|🟢 +1.08× (+7.09%)|
|random views p99_ms [ms] ↓|2.55044|3.1124|🟢 +1.22× (+18.06%)|
|random finish median_ms [ms] ↓|0.208493|0.224529|🟢 +1.08× (+7.14%)|
|random finish p90_ms [ms] ↓|0.23115|0.246464|🟢 +1.07× (+6.21%)|
|random finish mean_ms [ms] ↓|0.210269|0.227391|🟢 +1.08× (+7.53%)|
|random finish p99_ms [ms] ↓|0.285629|0.288575|🟢 +1.01× (+1.02%)|
|random cycle median_ms [ms] ↓|2.06243|2.41323|🟢 +1.17× (+14.54%)|
|random cycle p90_ms [ms] ↓|2.26955|2.54555|🟢 +1.12× (+10.84%)|
|random cycle mean_ms [ms] ↓|2.4376|2.6411|🟢 +1.08× (+7.71%)|
|random cycle p99_ms [ms] ↓|3.57307|4.06698|🟢 +1.14× (+12.14%)|
|overlapping decode median_ms [ms] ↓|0.0206454|0.0218931|🟢 +1.06× (+5.70%)|
|overlapping decode p90_ms [ms] ↓|0.0224558|0.0249699|🟢 +1.11× (+10.07%)|
|overlapping decode mean_ms [ms] ↓|0.0212206|0.0226151|🟢 +1.07× (+6.17%)|
|overlapping decode p99_ms [ms] ↓|0.032095|0.0324689|🟢 +1.01× (+1.15%)|
|overlapping reserve median_ms [ms] ↓|0.289965|0.336211|🟢 +1.16× (+13.76%)|
|overlapping reserve p90_ms [ms] ↓|0.449942|0.499072|🟢 +1.11× (+9.84%)|
|overlapping reserve mean_ms [ms] ↓|0.331754|0.375716|🟢 +1.13× (+11.70%)|
|overlapping reserve p99_ms [ms] ↓|0.565976|0.559053|🔴 −1.01× (-1.24%)|
|overlapping read median_ms [ms] ↓|0.044644|0.045425|🟢 +1.02× (+1.72%)|
|overlapping read p90_ms [ms] ↓|0.049531|0.0512248|🟢 +1.03× (+3.31%)|
|overlapping read mean_ms [ms] ↓|0.046419|0.0471791|🟢 +1.02× (+1.61%)|
|overlapping read p99_ms [ms] ↓|0.0682331|0.068448|🟢 +1.003× (+0.31%)|
|overlapping views median_ms [ms] ↓|1.24515|1.54028|🟢 +1.24× (+19.16%)|
|overlapping views p90_ms [ms] ↓|1.31413|1.67544|🟢 +1.27× (+21.57%)|
|overlapping views mean_ms [ms] ↓|1.48888|1.96521|🟢 +1.32× (+24.24%)|
|overlapping views p99_ms [ms] ↓|2.53295|3.14646|🟢 +1.24× (+19.50%)|
|overlapping finish median_ms [ms] ↓|0.155755|0.166423|🟢 +1.07× (+6.41%)|
|overlapping finish p90_ms [ms] ↓|0.197424|0.212167|🟢 +1.07× (+6.95%)|
|overlapping finish mean_ms [ms] ↓|0.166266|0.176814|🟢 +1.06× (+5.97%)|
|overlapping finish p99_ms [ms] ↓|0.244387|0.234174|🔴 −1.04× (-4.36%)|
|overlapping cycle median_ms [ms] ↓|1.76691|2.13529|🟢 +1.21× (+17.25%)|
|overlapping cycle p90_ms [ms] ↓|2.07825|2.44762|🟢 +1.18× (+15.09%)|
|overlapping cycle mean_ms [ms] ↓|2.05588|2.58614|🟢 +1.26× (+20.50%)|
|overlapping cycle p99_ms [ms] ↓|3.25164|3.88659|🟢 +1.20× (+16.34%)|
