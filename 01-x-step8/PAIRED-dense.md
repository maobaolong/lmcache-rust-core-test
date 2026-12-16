# Interleaved runs of x-step8 dense layout (line1) vs Previous Step 7 #42 (line1)

[All trials](README.md) · [Individual pairs](paired-dense.csv) · [Run timeline](../timeline.csv)

Only rounds containing both builds on the same CPU set appear below. The first control block predates all of these pairs. Even rounds ran the control first. Odd rounds ran the candidate first. This table compares the medians in that block. All of these trials also count in the main report. The ObjectKey summary counts the 58 core rows. Worker timings are scheduling diagnostics. See the [measurement rules](../METHOD.md).

|Suite|Round IDs|Comparable|Faster|Slower|Loss >10%|Lowest change|
|---|---|---|---|---|---|---|
|ObjectKey|8,9,10,11|58|27|31|0|touch p99_ms (-6.27%)|
|StorageManager|8,9,10,11|40|35|5|0|random reserve p90_ms (-7.87%)|
|Worker diagnostics|36,37,38,39,40,41,42|20|8|10|0|8T max_ms (-5.85%)|
|Packed key cycle|16,17,18,19,20,21,22,23,24,25,26|48|37|11|1|overlapping reserve p99_ms (-11.21%)|

## ObjectKey

|Metric|x-step8 dense layout (line1) A|Previous Step 7 #42 (line1)|x-step8 dense layout (line1) vs Previous Step 7 #42 (line1)|
|---|---|---|---|
|fill (s) [s] ↓|1.81056|1.79162|🔴 −1.01× (-1.06%)|
|fill (keys/s) [keys/s] ↑|552317|558163|🔴 −1.01× (-1.05%)|
|peak RSS after fill (MiB) [MiB] ↓|762.957|762.234|🔴 −1.001× (-0.09%)|
|GC tracked objects [count] ↓|210572|210465|🔴 −1.001× (-0.05%)|
|GC median (ms) [ms] ↓|33.5171|33.0444|🔴 −1.01× (-1.43%)|
|GC 1 (ms) [ms] ↓|36.4203|33.8351|🔴 −1.08× (-7.64%)|
|GC 2 (ms) [ms] ↓|32.7693|32.9104|🟢 +1.004× (+0.43%)|
|GC 3 (ms) [ms] ↓|33.4024|32.7679|🔴 −1.02× (-1.94%)|
|reserve_write median_ms [ms] ↓|1.42917|1.433|🟢 +1.003× (+0.27%)|
|reserve_write p90_ms [ms] ↓|1.55695|1.581|🟢 +1.02× (+1.52%)|
|reserve_write mean_ms [ms] ↓|1.43533|1.43907|🟢 +1.003× (+0.26%)|
|reserve_write p99_ms [ms] ↓|1.73906|1.73191|🔴 −1.004× (-0.41%)|
|finish_write median_ms [ms] ↓|0.336987|0.335308|🔴 −1.01× (-0.50%)|
|finish_write p90_ms [ms] ↓|0.357253|0.354659|🔴 −1.01× (-0.73%)|
|finish_write mean_ms [ms] ↓|0.337581|0.33592|🔴 −1.005× (-0.49%)|
|finish_write p99_ms [ms] ↓|0.391887|0.388846|🔴 −1.01× (-0.78%)|
|reserve_read median_ms [ms] ↓|1.36659|1.32804|🔴 −1.03× (-2.90%)|
|reserve_read p90_ms [ms] ↓|1.45938|1.42597|🔴 −1.02× (-2.34%)|
|reserve_read mean_ms [ms] ↓|1.37371|1.33252|🔴 −1.03× (-3.09%)|
|reserve_read p99_ms [ms] ↓|1.84782|1.8036|🔴 −1.02× (-2.45%)|
|unsafe_read median_ms [ms] ↓|0.327974|0.326217|🔴 −1.01× (-0.54%)|
|unsafe_read p90_ms [ms] ↓|0.736256|0.719312|🔴 −1.02× (-2.36%)|
|unsafe_read mean_ms [ms] ↓|0.379655|0.373902|🔴 −1.02× (-1.54%)|
|unsafe_read p99_ms [ms] ↓|0.796643|0.767477|🔴 −1.04× (-3.80%)|
|finish_read median_ms [ms] ↓|0.063022|0.0622593|🔴 −1.01× (-1.23%)|
|finish_read p90_ms [ms] ↓|0.0732525|0.072079|🔴 −1.02× (-1.63%)|
|finish_read mean_ms [ms] ↓|0.0640751|0.0631|🔴 −1.02× (-1.55%)|
|finish_read p99_ms [ms] ↓|0.0804894|0.07749|🔴 −1.04× (-3.87%)|
|touch median_ms [ms] ↓|0.472809|0.453479|🔴 −1.04× (-4.26%)|
|touch p90_ms [ms] ↓|0.500638|0.476786|🔴 −1.05× (-5.00%)|
|touch mean_ms [ms] ↓|0.471072|0.450905|🔴 −1.04× (-4.47%)|
|touch p99_ms [ms] ↓|0.537978|0.506232|🔴 −1.06× (-6.27%)|
|evict median_ms [ms] ↓|0.46947|0.462191|🔴 −1.02× (-1.57%)|
|evict p90_ms [ms] ↓|0.50393|0.489496|🔴 −1.03× (-2.95%)|
|evict mean_ms [ms] ↓|0.472936|0.462729|🔴 −1.02× (-2.21%)|
|evict p99_ms [ms] ↓|0.534028|0.517503|🔴 −1.03× (-3.19%)|
|read disjoint 1T seconds [s] ·|2.00076|2.00103|—|
|read disjoint 1T keys_per_s [key-ops/s] ↑|2.26328e+06|2.22887e+06|🟢 +1.02× (+1.54%)|
|read disjoint 1T calls_per_s [calls/s] ↑|2263.28|2228.87|🟢 +1.02× (+1.54%)|
|read disjoint 1T gc_seconds [s] ↓|0|0|⚪ 1.00× (0.00%)|
|read disjoint 2T seconds [s] ·|2.00138|2.00152|—|
|read disjoint 2T keys_per_s [key-ops/s] ↑|2.30126e+06|2.25786e+06|🟢 +1.02× (+1.92%)|
|read disjoint 2T calls_per_s [calls/s] ↑|2301.26|2257.86|🟢 +1.02× (+1.92%)|
|read disjoint 2T gc_seconds [s] ↓|0|0|⚪ 1.00× (0.00%)|
|read disjoint 4T seconds [s] ·|2.00342|2.00235|—|
|read disjoint 4T keys_per_s [key-ops/s] ↑|2.29782e+06|2.22564e+06|🟢 +1.03× (+3.24%)|
|read disjoint 4T calls_per_s [calls/s] ↑|2297.82|2225.64|🟢 +1.03× (+3.24%)|
|read disjoint 4T gc_seconds [s] ↓|0|0|⚪ 1.00× (0.00%)|
|read disjoint 8T seconds [s] ·|2.00566|2.00455|—|
|read disjoint 8T keys_per_s [key-ops/s] ↑|2.25211e+06|2.20871e+06|🟢 +1.02× (+1.96%)|
|read disjoint 8T calls_per_s [calls/s] ↑|2252.11|2208.71|🟢 +1.02× (+1.96%)|
|read disjoint 8T gc_seconds [s] ↓|0|0|⚪ 1.00× (0.00%)|
|read disjoint 16T seconds [s] ·|2.01118|2.01261|—|
|read disjoint 16T keys_per_s [key-ops/s] ↑|2.20291e+06|2.13132e+06|🟢 +1.03× (+3.36%)|
|read disjoint 16T calls_per_s [calls/s] ↑|2202.91|2131.32|🟢 +1.03× (+3.36%)|
|read disjoint 16T gc_seconds [s] ↓|0|0|⚪ 1.00× (0.00%)|
|read overlapping 1T seconds [s] ·|2.00017|2.00015|—|
|read overlapping 1T keys_per_s [key-ops/s] ↑|1.29034e+07|1.28639e+07|🟢 +1.003× (+0.31%)|
|read overlapping 1T calls_per_s [calls/s] ↑|12903.4|12863.9|🟢 +1.003× (+0.31%)|
|read overlapping 1T gc_seconds [s] ↓|0|0|⚪ 1.00× (0.00%)|
|read overlapping 2T seconds [s] ·|2.00047|2.00043|—|
|read overlapping 2T keys_per_s [key-ops/s] ↑|1.18513e+07|1.14201e+07|🟢 +1.04× (+3.78%)|
|read overlapping 2T calls_per_s [calls/s] ↑|11851.3|11420.1|🟢 +1.04× (+3.78%)|
|read overlapping 2T gc_seconds [s] ↓|0|0|⚪ 1.00× (0.00%)|
|read overlapping 4T seconds [s] ·|2.00089|2.0007|—|
|read overlapping 4T keys_per_s [key-ops/s] ↑|1.15074e+07|1.1324e+07|🟢 +1.02× (+1.62%)|
|read overlapping 4T calls_per_s [calls/s] ↑|11507.4|11324|🟢 +1.02× (+1.62%)|
|read overlapping 4T gc_seconds [s] ↓|0|0|⚪ 1.00× (0.00%)|
|read overlapping 8T seconds [s] ·|2.00166|2.00177|—|
|read overlapping 8T keys_per_s [key-ops/s] ↑|1.12389e+07|1.09662e+07|🟢 +1.02× (+2.49%)|
|read overlapping 8T calls_per_s [calls/s] ↑|11238.9|10966.2|🟢 +1.02× (+2.49%)|
|read overlapping 8T gc_seconds [s] ↓|0|0|⚪ 1.00× (0.00%)|
|read overlapping 16T seconds [s] ·|2.0037|2.00384|—|
|read overlapping 16T keys_per_s [key-ops/s] ↑|1.01001e+07|9.94481e+06|🟢 +1.02× (+1.56%)|
|read overlapping 16T calls_per_s [calls/s] ↑|10100.1|9944.81|🟢 +1.02× (+1.56%)|
|read overlapping 16T gc_seconds [s] ↓|0|0|⚪ 1.00× (0.00%)|
|write disjoint 1T seconds [s] ·|2.0008|2.00129|—|
|write disjoint 1T keys_per_s [key-ops/s] ↑|1.41736e+06|1.43441e+06|🔴 −1.01× (-1.19%)|
|write disjoint 1T calls_per_s [calls/s] ↑|1417.36|1434.41|🔴 −1.01× (-1.19%)|
|write disjoint 1T gc_seconds [s] ↓|0|0|⚪ 1.00× (0.00%)|
|write disjoint 1T attempted_keys [count] ·|945500|957000|—|
|write disjoint 1T committed_keys [count] ·|945500|957000|—|
|write disjoint 1T committed/s [keys/s] ↑|472453|478137|🔴 −1.01× (-1.19%)|
|write disjoint 2T seconds [s] ·|2.00184|2.00323|—|
|write disjoint 2T keys_per_s [key-ops/s] ↑|1.20562e+06|876909|🟢 +1.37× (+37.48%)|
|write disjoint 2T calls_per_s [calls/s] ↑|1205.62|876.909|🟢 +1.37× (+37.48%)|
|write disjoint 2T gc_seconds [s] ↓|0|0|⚪ 1.00× (0.00%)|
|write disjoint 2T attempted_keys [count] ·|804500|585000|—|
|write disjoint 2T committed_keys [count] ·|804500|585000|—|
|write disjoint 2T committed/s [keys/s] ↑|401872|292303|🟢 +1.37× (+37.48%)|
|write disjoint 4T seconds [s] ·|2.00399|2.01527|—|
|write disjoint 4T keys_per_s [key-ops/s] ↑|1.07111e+06|568190|🟢 +1.89× (+88.51%)|
|write disjoint 4T calls_per_s [calls/s] ↑|1071.11|568.19|🟢 +1.89× (+88.51%)|
|write disjoint 4T gc_seconds [s] ↓|0|0.293979|— (+100.00%)|
|write disjoint 4T attempted_keys [count] ·|715000|383000|—|
|write disjoint 4T committed_keys [count] ·|715000|383000|—|
|write disjoint 4T committed/s [keys/s] ↑|357037|189397|🟢 +1.89× (+88.51%)|
|write disjoint 8T seconds [s] ·|2.01544|2.02436|—|
|write disjoint 8T keys_per_s [key-ops/s] ↑|892059|380923|🟢 +2.34× (+134.18%)|
|write disjoint 8T calls_per_s [calls/s] ↑|892.059|380.923|🟢 +2.34× (+134.18%)|
|write disjoint 8T gc_seconds [s] ↓|0|0.290307|— (+100.00%)|
|write disjoint 8T attempted_keys [count] ·|599000|257000|—|
|write disjoint 8T committed_keys [count] ·|599000|257000|—|
|write disjoint 8T committed/s [keys/s] ↑|297353|126974|🟢 +2.34× (+134.18%)|
|write disjoint 16T seconds [s] ·|2.03745|2.05001|—|
|write disjoint 16T keys_per_s [key-ops/s] ↑|822734|364390|🟢 +2.26× (+125.78%)|
|write disjoint 16T calls_per_s [calls/s] ↑|822.734|364.39|🟢 +2.26× (+125.78%)|
|write disjoint 16T gc_seconds [s] ↓|0|0.297278|— (+100.00%)|
|write disjoint 16T attempted_keys [count] ·|556000|247500|—|
|write disjoint 16T committed_keys [count] ·|556000|247500|—|
|write disjoint 16T committed/s [keys/s] ↑|274245|121463|🟢 +2.26× (+125.78%)|
|write overlapping 1T seconds [s] ·|2.00114|2.00017|—|
|write overlapping 1T keys_per_s [key-ops/s] ↑|1.41145e+06|1.41666e+06|🔴 −1.004× (-0.37%)|
|write overlapping 1T calls_per_s [calls/s] ↑|1411.45|1416.66|🔴 −1.004× (-0.37%)|
|write overlapping 1T gc_seconds [s] ↓|0|0|⚪ 1.00× (0.00%)|
|write overlapping 1T attempted_keys [count] ·|941500|944500|—|
|write overlapping 1T committed_keys [count] ·|941500|944500|—|
|write overlapping 1T committed/s [keys/s] ↑|470483|472221|🔴 −1.004× (-0.37%)|
|write overlapping 2T seconds [s] ·|2.00251|2.00194|—|
|write overlapping 2T keys_per_s [key-ops/s] ↑|1.56649e+06|1.52299e+06|🟢 +1.03× (+2.86%)|
|write overlapping 2T calls_per_s [calls/s] ↑|1566.49|1522.99|🟢 +1.03× (+2.86%)|
|write overlapping 2T gc_seconds [s] ↓|0|0|⚪ 1.00× (0.00%)|
|write overlapping 2T attempted_keys [count] ·|1.255e+06|1.22e+06|—|
|write overlapping 2T committed_keys [count] ·|627500|610000|—|
|write overlapping 2T committed/s [keys/s] ↑|313298|304598|🟢 +1.03× (+2.86%)|
|write overlapping 4T seconds [s] ·|2.00391|2.0033|—|
|write overlapping 4T keys_per_s [key-ops/s] ↑|1.62289e+06|1.58457e+06|🟢 +1.02× (+2.42%)|
|write overlapping 4T calls_per_s [calls/s] ↑|1622.89|1584.57|🟢 +1.02× (+2.42%)|
|write overlapping 4T gc_seconds [s] ↓|0.285165|0.141738|🔴 −2.01× (-101.19%)|
|write overlapping 4T attempted_keys [count] ·|1.4455e+06|1.4565e+06|—|
|write overlapping 4T committed_keys [count] ·|361500|364500|—|
|write overlapping 4T committed/s [keys/s] ↑|180391|176227|🟢 +1.02× (+2.36%)|
|write overlapping 8T seconds [s] ·|2.00362|2.00768|—|
|write overlapping 8T keys_per_s [key-ops/s] ↑|1.99641e+06|2.11801e+06|🔴 −1.06× (-5.74%)|
|write overlapping 8T calls_per_s [calls/s] ↑|1996.41|2118.01|🔴 −1.06× (-5.74%)|
|write overlapping 8T gc_seconds [s] ↓|0.293492|0|—|
|write overlapping 8T attempted_keys [count] ·|1.903e+06|2.001e+06|—|
|write overlapping 8T committed_keys [count] ·|239000|251500|—|
|write overlapping 8T committed/s [keys/s] ↑|117959|125233|🔴 −1.06× (-5.81%)|
|write overlapping 16T seconds [s] ·|2.00699|2.00739|—|
|write overlapping 16T keys_per_s [key-ops/s] ↑|2.82255e+06|2.53816e+06|🟢 +1.11× (+11.20%)|
|write overlapping 16T calls_per_s [calls/s] ↑|2822.55|2538.16|🟢 +1.11× (+11.20%)|
|write overlapping 16T gc_seconds [s] ↓|0|0|⚪ 1.00× (0.00%)|
|write overlapping 16T attempted_keys [count] ·|2.744e+06|2.4675e+06|—|
|write overlapping 16T committed_keys [count] ·|174500|159000|—|
|write overlapping 16T committed/s [keys/s] ↑|86981.8|79224.1|🟢 +1.10× (+9.79%)|
|write disjoint 1T attempted/s [keys/s] ·|472453|478137|—|
|write disjoint 1T success_pct [%] ↑|100|100|⚪ 1.00× (0.00%)|
|write disjoint 2T attempted/s [keys/s] ·|401872|292303|—|
|write disjoint 2T success_pct [%] ↑|100|100|⚪ 1.00× (0.00%)|
|write disjoint 4T attempted/s [keys/s] ·|357037|189397|—|
|write disjoint 4T success_pct [%] ↑|100|100|⚪ 1.00× (0.00%)|
|write disjoint 8T attempted/s [keys/s] ·|297353|126974|—|
|write disjoint 8T success_pct [%] ↑|100|100|⚪ 1.00× (0.00%)|
|write disjoint 16T attempted/s [keys/s] ·|274245|121463|—|
|write disjoint 16T success_pct [%] ↑|100|100|⚪ 1.00× (0.00%)|
|write overlapping 1T attempted/s [keys/s] ·|470483|472221|—|
|write overlapping 1T success_pct [%] ↑|100|100|⚪ 1.00× (0.00%)|
|write overlapping 2T attempted/s [keys/s] ·|626595|609196|—|
|write overlapping 2T success_pct [%] ↑|50|50|⚪ 1.00× (0.00%)|
|write overlapping 4T attempted/s [keys/s] ·|721257|704174|—|
|write overlapping 4T success_pct [%] ↑|25.0173|25.009|🟢 +1.0003× (+0.03%)|
|write overlapping 8T attempted/s [keys/s] ·|939225|996387|—|
|write overlapping 8T success_pct [%] ↑|12.559|12.5543|🟢 +1.0004× (+0.04%)|
|write overlapping 16T attempted/s [keys/s] ·|1.36778e+06|1.22947e+06|—|
|write overlapping 16T success_pct [%] ↑|6.36365|6.44709|🔴 −1.01× (-1.29%)|
|GC total (s) [s] ↓|0.59272|1.03026|🟢 +1.74× (+42.47%)|

## StorageManager

|Metric|x-step8 dense layout (line1) A|Previous Step 7 #42 (line1)|x-step8 dense layout (line1) vs Previous Step 7 #42 (line1)|
|---|---|---|---|
|random reserve median_ms [ms] ↓|0.507582|0.479028|🔴 −1.06× (-5.96%)|
|random reserve p90_ms [ms] ↓|0.552932|0.51258|🔴 −1.08× (-7.87%)|
|random reserve mean_ms [ms] ↓|0.512708|0.485955|🔴 −1.06× (-5.51%)|
|random reserve p99_ms [ms] ↓|0.628535|0.585382|🔴 −1.07× (-7.37%)|
|random storage median_ms [ms] ↓|0.137092|0.386613|🟢 +2.82× (+64.54%)|
|random storage p90_ms [ms] ↓|0.14692|0.410913|🟢 +2.80× (+64.25%)|
|random storage mean_ms [ms] ↓|0.137646|0.387093|🟢 +2.81× (+64.44%)|
|random storage p99_ms [ms] ↓|0.160203|0.464878|🟢 +2.90× (+65.54%)|
|random finish median_ms [ms] ↓|0.364762|0.490053|🟢 +1.34× (+25.57%)|
|random finish p90_ms [ms] ↓|0.388413|0.521398|🟢 +1.34× (+25.51%)|
|random finish mean_ms [ms] ↓|0.365434|0.492937|🟢 +1.35× (+25.87%)|
|random finish p99_ms [ms] ↓|0.421275|0.568178|🟢 +1.35× (+25.86%)|
|random cycle median_ms [ms] ↓|1.01115|1.35442|🟢 +1.34× (+25.34%)|
|random cycle p90_ms [ms] ↓|1.07893|1.44272|🟢 +1.34× (+25.22%)|
|random cycle mean_ms [ms] ↓|1.01579|1.36599|🟢 +1.34× (+25.64%)|
|random cycle p99_ms [ms] ↓|1.16633|1.56707|🟢 +1.34× (+25.57%)|
|random ordered median_ms [ms] ↓|0.0826865|0.134944|🟢 +1.63× (+38.73%)|
|random ordered p90_ms [ms] ↓|0.089559|0.142722|🟢 +1.59× (+37.25%)|
|random ordered mean_ms [ms] ↓|0.0839279|0.13579|🟢 +1.62× (+38.19%)|
|random ordered p99_ms [ms] ↓|0.095187|0.154667|🟢 +1.62× (+38.46%)|
|overlapping reserve median_ms [ms] ↓|0.121127|0.178913|🟢 +1.48× (+32.30%)|
|overlapping reserve p90_ms [ms] ↓|0.135079|0.221|🟢 +1.64× (+38.88%)|
|overlapping reserve mean_ms [ms] ↓|0.14385|0.19963|🟢 +1.39× (+27.94%)|
|overlapping reserve p99_ms [ms] ↓|0.524702|0.494769|🔴 −1.06× (-6.05%)|
|overlapping storage median_ms [ms] ↓|0.122124|0.351562|🟢 +2.88× (+65.26%)|
|overlapping storage p90_ms [ms] ↓|0.13126|0.374861|🟢 +2.86× (+64.98%)|
|overlapping storage mean_ms [ms] ↓|0.123805|0.354575|🟢 +2.86× (+65.08%)|
|overlapping storage p99_ms [ms] ↓|0.146394|0.410599|🟢 +2.80× (+64.35%)|
|overlapping finish median_ms [ms] ↓|0.374268|0.478363|🟢 +1.28× (+21.76%)|
|overlapping finish p90_ms [ms] ↓|0.400165|0.507261|🟢 +1.27× (+21.11%)|
|overlapping finish mean_ms [ms] ↓|0.377955|0.480909|🟢 +1.27× (+21.41%)|
|overlapping finish p99_ms [ms] ↓|0.431571|0.538941|🟢 +1.25× (+19.92%)|
|overlapping cycle median_ms [ms] ↓|0.620196|1.01158|🟢 +1.63× (+38.69%)|
|overlapping cycle p90_ms [ms] ↓|0.671668|1.09472|🟢 +1.63× (+38.64%)|
|overlapping cycle mean_ms [ms] ↓|0.64561|1.03693|🟢 +1.61× (+37.74%)|
|overlapping cycle p99_ms [ms] ↓|1.01622|1.36615|🟢 +1.34× (+25.61%)|
|overlapping ordered median_ms [ms] ↓|0.0811638|0.135506|🟢 +1.67× (+40.10%)|
|overlapping ordered p90_ms [ms] ↓|0.0867634|0.143117|🟢 +1.65× (+39.38%)|
|overlapping ordered mean_ms [ms] ↓|0.082099|0.135726|🟢 +1.65× (+39.51%)|
|overlapping ordered p99_ms [ms] ↓|0.0947581|0.151944|🟢 +1.60× (+37.64%)|

## Worker diagnostics

|Metric|x-step8 dense layout (line1) A|Previous Step 7 #42 (line1)|x-step8 dense layout (line1) vs Previous Step 7 #42 (line1)|
|---|---|---|---|
|1T switches [count] ↓|2|2|⚪ 1.00× (0.00%)|
|1T p50_ms [ms] ↓|0.197743|0.19909|🟢 +1.01× (+0.68%)|
|1T p99_ms [ms] ↓|0.264805|0.303813|🟢 +1.15× (+12.84%)|
|1T max_ms [ms] ↓|0.330865|0.33453|🟢 +1.01× (+1.10%)|
|1T min_cycles [count] ·|9928|9816|—|
|1T max_cycles [count] ·|9928|9816|—|
|1T total_cycles [count] ·|9928|9816|—|
|2T switches [count] ↓|7363|7363|⚪ 1.00× (0.00%)|
|2T p50_ms [ms] ↓|0.254009|0.251944|🔴 −1.01× (-0.82%)|
|2T p99_ms [ms] ↓|0.906972|0.903107|🔴 −1.004× (-0.43%)|
|2T max_ms [ms] ↓|5.44563|5.4158|🔴 −1.01× (-0.55%)|
|2T min_cycles [count] ·|4223|4253|—|
|2T max_cycles [count] ·|4246|4297|—|
|2T total_cycles [count] ·|8469|8535|—|
|4T switches [count] ↓|7384|7372|🔴 −1.002× (-0.16%)|
|4T p50_ms [ms] ↓|0.247501|0.253771|🟢 +1.03× (+2.47%)|
|4T p99_ms [ms] ↓|2.01414|2.02077|🟢 +1.003× (+0.33%)|
|4T max_ms [ms] ↓|7.15364|7.21439|🟢 +1.01× (+0.84%)|
|4T min_cycles [count] ·|2089|2083|—|
|4T max_cycles [count] ·|2181|2168|—|
|4T total_cycles [count] ·|8592|8486|—|
|8T switches [count] ↓|7371|7389|🟢 +1.002× (+0.24%)|
|8T p50_ms [ms] ↓|0.264893|0.257144|🔴 −1.03× (-3.01%)|
|8T p99_ms [ms] ↓|4.28292|4.26853|🔴 −1.003× (-0.34%)|
|8T max_ms [ms] ↓|14.6094|13.8014|🔴 −1.06× (-5.85%)|
|8T min_cycles [count] ·|1010|1023|—|
|8T max_cycles [count] ·|1061|1075|—|
|8T total_cycles [count] ·|8246|8420|—|
|16T switches [count] ↓|13431|13459|🟢 +1.002× (+0.21%)|
|16T p50_ms [ms] ↓|4.7417|4.71023|🔴 −1.01× (-0.67%)|
|16T p99_ms [ms] ↓|5.39528|5.29889|🔴 −1.02× (-1.82%)|
|16T max_ms [ms] ↓|14.9479|14.6431|🔴 −1.02× (-2.08%)|
|16T min_cycles [count] ·|414|428|—|
|16T max_cycles [count] ·|488|466|—|
|16T total_cycles [count] ·|7125|7096|—|

## Packed key cycle

|Metric|x-step8 dense layout (line1) A|Previous Step 7 #42 (line1)|x-step8 dense layout (line1) vs Previous Step 7 #42 (line1)|
|---|---|---|---|
|random decode median_ms [ms] ↓|0.0215597|0.0218711|🟢 +1.01× (+1.42%)|
|random decode p90_ms [ms] ↓|0.0244861|0.0237809|🔴 −1.03× (-2.97%)|
|random decode mean_ms [ms] ↓|0.0222688|0.0223623|🟢 +1.004× (+0.42%)|
|random decode p99_ms [ms] ↓|0.0344939|0.032932|🔴 −1.05× (-4.74%)|
|random reserve median_ms [ms] ↓|0.572956|0.565892|🔴 −1.01× (-1.25%)|
|random reserve p90_ms [ms] ↓|0.652463|0.63917|🔴 −1.02× (-2.08%)|
|random reserve mean_ms [ms] ↓|0.574331|0.569737|🔴 −1.01× (-0.81%)|
|random reserve p99_ms [ms] ↓|0.708962|0.722446|🟢 +1.02× (+1.87%)|
|random read median_ms [ms] ↓|0.049989|0.050205|🟢 +1.004× (+0.43%)|
|random read p90_ms [ms] ↓|0.0586072|0.054409|🔴 −1.08× (-7.72%)|
|random read mean_ms [ms] ↓|0.0519734|0.0513756|🔴 −1.01× (-1.16%)|
|random read p99_ms [ms] ↓|0.067842|0.073472|🟢 +1.08× (+7.66%)|
|random views median_ms [ms] ↓|1.24821|1.55709|🟢 +1.25× (+19.84%)|
|random views p90_ms [ms] ↓|1.39232|1.62876|🟢 +1.17× (+14.52%)|
|random views mean_ms [ms] ↓|1.6652|1.78029|🟢 +1.07× (+6.46%)|
|random views p99_ms [ms] ↓|2.53382|3.13352|🟢 +1.24× (+19.14%)|
|random finish median_ms [ms] ↓|0.218126|0.222284|🟢 +1.02× (+1.87%)|
|random finish p90_ms [ms] ↓|0.242646|0.248295|🟢 +1.02× (+2.28%)|
|random finish mean_ms [ms] ↓|0.222048|0.225222|🟢 +1.01× (+1.41%)|
|random finish p99_ms [ms] ↓|0.293673|0.295519|🟢 +1.01× (+0.62%)|
|random cycle median_ms [ms] ↓|2.13441|2.43629|🟢 +1.14× (+12.39%)|
|random cycle p90_ms [ms] ↓|2.29995|2.57352|🟢 +1.12× (+10.63%)|
|random cycle mean_ms [ms] ↓|2.53435|2.6568|🟢 +1.05× (+4.61%)|
|random cycle p99_ms [ms] ↓|3.60291|4.16247|🟢 +1.16× (+13.44%)|
|overlapping decode median_ms [ms] ↓|0.0214475|0.0217954|🟢 +1.02× (+1.60%)|
|overlapping decode p90_ms [ms] ↓|0.0245131|0.023785|🔴 −1.03× (-3.06%)|
|overlapping decode mean_ms [ms] ↓|0.0221758|0.0222715|🟢 +1.004× (+0.43%)|
|overlapping decode p99_ms [ms] ↓|0.0328671|0.032959|🟢 +1.003× (+0.28%)|
|overlapping reserve median_ms [ms] ↓|0.335353|0.348946|🟢 +1.04× (+3.90%)|
|overlapping reserve p90_ms [ms] ↓|0.499541|0.515476|🟢 +1.03× (+3.09%)|
|overlapping reserve mean_ms [ms] ↓|0.370945|0.379808|🟢 +1.02× (+2.33%)|
|overlapping reserve p99_ms [ms] ↓|0.635752|0.571667|🔴 −1.11× (-11.21%)|
|overlapping read median_ms [ms] ↓|0.0452395|0.0458761|🟢 +1.01× (+1.39%)|
|overlapping read p90_ms [ms] ↓|0.052375|0.05031|🔴 −1.04× (-4.10%)|
|overlapping read mean_ms [ms] ↓|0.0469977|0.047332|🟢 +1.01× (+0.71%)|
|overlapping read p99_ms [ms] ↓|0.066695|0.0680939|🟢 +1.02× (+2.05%)|
|overlapping views median_ms [ms] ↓|1.25294|1.56147|🟢 +1.25× (+19.76%)|
|overlapping views p90_ms [ms] ↓|1.44893|1.65415|🟢 +1.14× (+12.41%)|
|overlapping views mean_ms [ms] ↓|1.49043|1.95868|🟢 +1.31× (+23.91%)|
|overlapping views p99_ms [ms] ↓|2.34936|3.17047|🟢 +1.35× (+25.90%)|
|overlapping finish median_ms [ms] ↓|0.164096|0.167606|🟢 +1.02× (+2.09%)|
|overlapping finish p90_ms [ms] ↓|0.212272|0.213799|🟢 +1.01× (+0.71%)|
|overlapping finish mean_ms [ms] ↓|0.176052|0.179416|🟢 +1.02× (+1.88%)|
|overlapping finish p99_ms [ms] ↓|0.259685|0.253051|🔴 −1.03× (-2.62%)|
|overlapping cycle median_ms [ms] ↓|1.83287|2.16803|🟢 +1.18× (+15.46%)|
|overlapping cycle p90_ms [ms] ↓|2.14759|2.44101|🟢 +1.14× (+12.02%)|
|overlapping cycle mean_ms [ms] ↓|2.11195|2.58158|🟢 +1.22× (+18.19%)|
|overlapping cycle p99_ms [ms] ↓|3.2766|3.89447|🟢 +1.19× (+15.87%)|
