# Interleaved runs of x-step8 hash reuse (line1) vs Previous Step 7 #42 (line1)

[All trials](README.md) · [Individual pairs](paired-intermediate.csv) · [Run timeline](../timeline.csv)

Only rounds containing both builds on the same CPU set appear below. The first control block predates all of these pairs. Even rounds ran the control first. Odd rounds ran the candidate first. This table compares the medians in that block. All of these trials also count in the main report. The ObjectKey summary counts the 58 core rows. Worker timings are scheduling diagnostics. See the [measurement rules](../METHOD.md).

|Suite|Round IDs|Comparable|Faster|Slower|Loss >10%|Lowest change|
|---|---|---|---|---|---|---|
|ObjectKey|4,5,6,7|58|22|36|0|evict p99_ms (-5.24%)|
|StorageManager|4,5,6,7|40|35|5|1|random reserve p99_ms (-12.85%)|
|Worker diagnostics|15,16,17,18,19,20,21,22,23,24,25,26,27,28,29,30,31,32,33,34,35|20|12|7|1|16T p99_ms (-67.09%)|
|Packed key cycle|8,9,10,11,12,13,14,15|48|33|15|2|random read p90_ms (-10.92%)|

## ObjectKey

|Metric|x-step8 hash reuse (line1) A|Previous Step 7 #42 (line1)|x-step8 hash reuse (line1) vs Previous Step 7 #42 (line1)|
|---|---|---|---|
|fill (s) [s] ↓|1.77573|1.73597|🔴 −1.02× (-2.29%)|
|fill (keys/s) [keys/s] ↑|563165|576072|🔴 −1.02× (-2.24%)|
|peak RSS after fill (MiB) [MiB] ↓|761.951|761.854|🔴 −1.0001× (-0.01%)|
|GC tracked objects [count] ↓|210570|210465|🔴 −1.0005× (-0.05%)|
|GC median (ms) [ms] ↓|32.0168|32.7586|🟢 +1.02× (+2.26%)|
|GC 1 (ms) [ms] ↓|35.8091|33.0998|🔴 −1.08× (-8.19%)|
|GC 2 (ms) [ms] ↓|31.4798|32.6463|🟢 +1.04× (+3.57%)|
|GC 3 (ms) [ms] ↓|31.6347|32.3444|🟢 +1.02× (+2.19%)|
|reserve_write median_ms [ms] ↓|1.39119|1.38871|🔴 −1.002× (-0.18%)|
|reserve_write p90_ms [ms] ↓|1.52408|1.53185|🟢 +1.01× (+0.51%)|
|reserve_write mean_ms [ms] ↓|1.37923|1.37558|🔴 −1.003× (-0.27%)|
|reserve_write p99_ms [ms] ↓|1.66984|1.66331|🔴 −1.004× (-0.39%)|
|finish_write median_ms [ms] ↓|0.328908|0.325343|🔴 −1.01× (-1.10%)|
|finish_write p90_ms [ms] ↓|0.352793|0.348978|🔴 −1.01× (-1.09%)|
|finish_write mean_ms [ms] ↓|0.329985|0.324644|🔴 −1.02× (-1.64%)|
|finish_write p99_ms [ms] ↓|0.383356|0.36808|🔴 −1.04× (-4.15%)|
|reserve_read median_ms [ms] ↓|1.34437|1.28682|🔴 −1.04× (-4.47%)|
|reserve_read p90_ms [ms] ↓|1.44926|1.39565|🔴 −1.04× (-3.84%)|
|reserve_read mean_ms [ms] ↓|1.33499|1.282|🔴 −1.04× (-4.13%)|
|reserve_read p99_ms [ms] ↓|1.73671|1.65959|🔴 −1.05× (-4.65%)|
|unsafe_read median_ms [ms] ↓|0.327997|0.323852|🔴 −1.01× (-1.28%)|
|unsafe_read p90_ms [ms] ↓|0.68606|0.659118|🔴 −1.04× (-4.09%)|
|unsafe_read mean_ms [ms] ↓|0.367739|0.360234|🔴 −1.02× (-2.08%)|
|unsafe_read p99_ms [ms] ↓|0.793851|0.777691|🔴 −1.02× (-2.08%)|
|finish_read median_ms [ms] ↓|0.0635394|0.0612718|🔴 −1.04× (-3.70%)|
|finish_read p90_ms [ms] ↓|0.07229|0.0696805|🔴 −1.04× (-3.74%)|
|finish_read mean_ms [ms] ↓|0.0629702|0.0607454|🔴 −1.04× (-3.66%)|
|finish_read p99_ms [ms] ↓|0.0800765|0.078058|🔴 −1.03× (-2.59%)|
|touch median_ms [ms] ↓|0.452733|0.439401|🔴 −1.03× (-3.03%)|
|touch p90_ms [ms] ↓|0.48399|0.472931|🔴 −1.02× (-2.34%)|
|touch mean_ms [ms] ↓|0.448436|0.436745|🔴 −1.03× (-2.68%)|
|touch p99_ms [ms] ↓|0.52182|0.498355|🔴 −1.05× (-4.71%)|
|evict median_ms [ms] ↓|0.457092|0.447316|🔴 −1.02× (-2.19%)|
|evict p90_ms [ms] ↓|0.491324|0.48424|🔴 −1.01× (-1.46%)|
|evict mean_ms [ms] ↓|0.458953|0.449605|🔴 −1.02× (-2.08%)|
|evict p99_ms [ms] ↓|0.535489|0.508838|🔴 −1.05× (-5.24%)|
|read disjoint 1T seconds [s] ·|2.00075|2.00076|—|
|read disjoint 1T keys_per_s [key-ops/s] ↑|2.33302e+06|2.39161e+06|🔴 −1.03× (-2.45%)|
|read disjoint 1T calls_per_s [calls/s] ↑|2333.02|2391.61|🔴 −1.03× (-2.45%)|
|read disjoint 1T gc_seconds [s] ↓|0|0|⚪ 1.00× (0.00%)|
|read disjoint 2T seconds [s] ·|2.00123|2.00136|—|
|read disjoint 2T keys_per_s [key-ops/s] ↑|2.41876e+06|2.33269e+06|🟢 +1.04× (+3.69%)|
|read disjoint 2T calls_per_s [calls/s] ↑|2418.76|2332.69|🟢 +1.04× (+3.69%)|
|read disjoint 2T gc_seconds [s] ↓|0|0|⚪ 1.00× (0.00%)|
|read disjoint 4T seconds [s] ·|2.0029|2.00296|—|
|read disjoint 4T keys_per_s [key-ops/s] ↑|2.31828e+06|2.33029e+06|🔴 −1.01× (-0.52%)|
|read disjoint 4T calls_per_s [calls/s] ↑|2318.28|2330.29|🔴 −1.01× (-0.52%)|
|read disjoint 4T gc_seconds [s] ↓|0|0|⚪ 1.00× (0.00%)|
|read disjoint 8T seconds [s] ·|2.00456|2.0061|—|
|read disjoint 8T keys_per_s [key-ops/s] ↑|2.30924e+06|2.24829e+06|🟢 +1.03× (+2.71%)|
|read disjoint 8T calls_per_s [calls/s] ↑|2309.24|2248.29|🟢 +1.03× (+2.71%)|
|read disjoint 8T gc_seconds [s] ↓|0|0|⚪ 1.00× (0.00%)|
|read disjoint 16T seconds [s] ·|2.00917|2.01253|—|
|read disjoint 16T keys_per_s [key-ops/s] ↑|2.24794e+06|2.16869e+06|🟢 +1.04× (+3.65%)|
|read disjoint 16T calls_per_s [calls/s] ↑|2247.94|2168.69|🟢 +1.04× (+3.65%)|
|read disjoint 16T gc_seconds [s] ↓|0|0|⚪ 1.00× (0.00%)|
|read overlapping 1T seconds [s] ·|2.00025|2.00019|—|
|read overlapping 1T keys_per_s [key-ops/s] ↑|1.37759e+07|1.35166e+07|🟢 +1.02× (+1.92%)|
|read overlapping 1T calls_per_s [calls/s] ↑|13775.9|13516.6|🟢 +1.02× (+1.92%)|
|read overlapping 1T gc_seconds [s] ↓|0|0|⚪ 1.00× (0.00%)|
|read overlapping 2T seconds [s] ·|2.00041|2.00029|—|
|read overlapping 2T keys_per_s [key-ops/s] ↑|1.27569e+07|1.1523e+07|🟢 +1.11× (+10.71%)|
|read overlapping 2T calls_per_s [calls/s] ↑|12756.9|11523|🟢 +1.11× (+10.71%)|
|read overlapping 2T gc_seconds [s] ↓|0|0|⚪ 1.00× (0.00%)|
|read overlapping 4T seconds [s] ·|2.00082|2.00091|—|
|read overlapping 4T keys_per_s [key-ops/s] ↑|1.2106e+07|1.17447e+07|🟢 +1.03× (+3.08%)|
|read overlapping 4T calls_per_s [calls/s] ↑|12106|11744.7|🟢 +1.03× (+3.08%)|
|read overlapping 4T gc_seconds [s] ↓|0|0|⚪ 1.00× (0.00%)|
|read overlapping 8T seconds [s] ·|2.0016|2.00184|—|
|read overlapping 8T keys_per_s [key-ops/s] ↑|1.13632e+07|1.12476e+07|🟢 +1.01× (+1.03%)|
|read overlapping 8T calls_per_s [calls/s] ↑|11363.2|11247.6|🟢 +1.01× (+1.03%)|
|read overlapping 8T gc_seconds [s] ↓|0|0|⚪ 1.00× (0.00%)|
|read overlapping 16T seconds [s] ·|2.00368|2.00367|—|
|read overlapping 16T keys_per_s [key-ops/s] ↑|9.95707e+06|1.00179e+07|🔴 −1.01× (-0.61%)|
|read overlapping 16T calls_per_s [calls/s] ↑|9957.07|10017.9|🔴 −1.01× (-0.61%)|
|read overlapping 16T gc_seconds [s] ↓|0|0|⚪ 1.00× (0.00%)|
|write disjoint 1T seconds [s] ·|2.00115|2.00107|—|
|write disjoint 1T keys_per_s [key-ops/s] ↑|1.46916e+06|1.47446e+06|🔴 −1.004× (-0.36%)|
|write disjoint 1T calls_per_s [calls/s] ↑|1469.16|1474.46|🔴 −1.004× (-0.36%)|
|write disjoint 1T gc_seconds [s] ↓|0|0|⚪ 1.00× (0.00%)|
|write disjoint 1T attempted_keys [count] ·|980000|983500|—|
|write disjoint 1T committed_keys [count] ·|980000|983500|—|
|write disjoint 1T committed/s [keys/s] ↑|489719|491486|🔴 −1.004× (-0.36%)|
|write disjoint 2T seconds [s] ·|2.00237|2.00641|—|
|write disjoint 2T keys_per_s [key-ops/s] ↑|1.2112e+06|737692|🟢 +1.64× (+64.19%)|
|write disjoint 2T calls_per_s [calls/s] ↑|1211.2|737.692|🟢 +1.64× (+64.19%)|
|write disjoint 2T gc_seconds [s] ↓|0|0.287361|— (+100.00%)|
|write disjoint 2T attempted_keys [count] ·|808500|506500|—|
|write disjoint 2T committed_keys [count] ·|808500|506500|—|
|write disjoint 2T committed/s [keys/s] ↑|403733|245897|🟢 +1.64× (+64.19%)|
|write disjoint 4T seconds [s] ·|2.00397|2.00794|—|
|write disjoint 4T keys_per_s [key-ops/s] ↑|1.09657e+06|643868|🟢 +1.70× (+70.31%)|
|write disjoint 4T calls_per_s [calls/s] ↑|1096.57|643.868|🟢 +1.70× (+70.31%)|
|write disjoint 4T gc_seconds [s] ↓|0|0.135998|— (+100.00%)|
|write disjoint 4T attempted_keys [count] ·|732500|431000|—|
|write disjoint 4T committed_keys [count] ·|732500|431000|—|
|write disjoint 4T committed/s [keys/s] ↑|365524|214623|🟢 +1.70× (+70.31%)|
|write disjoint 8T seconds [s] ·|2.01348|2.02845|—|
|write disjoint 8T keys_per_s [key-ops/s] ↑|819457|393041|🟢 +2.08× (+108.49%)|
|write disjoint 8T calls_per_s [calls/s] ↑|819.457|393.041|🟢 +2.08× (+108.49%)|
|write disjoint 8T gc_seconds [s] ↓|0.140908|0.278472|🟢 +1.98× (+49.40%)|
|write disjoint 8T attempted_keys [count] ·|550000|266000|—|
|write disjoint 8T committed_keys [count] ·|550000|266000|—|
|write disjoint 8T committed/s [keys/s] ↑|273152|131014|🟢 +2.08× (+108.49%)|
|write disjoint 16T seconds [s] ·|2.03451|2.07591|—|
|write disjoint 16T keys_per_s [key-ops/s] ↑|855874|378632|🟢 +2.26× (+126.04%)|
|write disjoint 16T calls_per_s [calls/s] ↑|855.874|378.632|🟢 +2.26× (+126.04%)|
|write disjoint 16T gc_seconds [s] ↓|0|0.272011|— (+100.00%)|
|write disjoint 16T attempted_keys [count] ·|577000|262500|—|
|write disjoint 16T committed_keys [count] ·|577000|262500|—|
|write disjoint 16T committed/s [keys/s] ↑|285291|126211|🟢 +2.26× (+126.04%)|
|write overlapping 1T seconds [s] ·|2.00091|2.00162|—|
|write overlapping 1T keys_per_s [key-ops/s] ↑|1.41331e+06|1.45303e+06|🔴 −1.03× (-2.73%)|
|write overlapping 1T calls_per_s [calls/s] ↑|1413.31|1453.03|🔴 −1.03× (-2.73%)|
|write overlapping 1T gc_seconds [s] ↓|0|0|⚪ 1.00× (0.00%)|
|write overlapping 1T attempted_keys [count] ·|942500|969500|—|
|write overlapping 1T committed_keys [count] ·|942500|969500|—|
|write overlapping 1T committed/s [keys/s] ↑|471104|484342|🔴 −1.03× (-2.73%)|
|write overlapping 2T seconds [s] ·|2.0011|2.0027|—|
|write overlapping 2T keys_per_s [key-ops/s] ↑|1.61914e+06|1.53667e+06|🟢 +1.05× (+5.37%)|
|write overlapping 2T calls_per_s [calls/s] ↑|1619.14|1536.67|🟢 +1.05× (+5.37%)|
|write overlapping 2T gc_seconds [s] ↓|0|0|⚪ 1.00× (0.00%)|
|write overlapping 2T attempted_keys [count] ·|1.296e+06|1.231e+06|—|
|write overlapping 2T committed_keys [count] ·|648000|615500|—|
|write overlapping 2T committed/s [keys/s] ↑|323827|307333|🟢 +1.05× (+5.37%)|
|write overlapping 4T seconds [s] ·|2.00233|2.00413|—|
|write overlapping 4T keys_per_s [key-ops/s] ↑|1.6226e+06|1.64111e+06|🔴 −1.01× (-1.13%)|
|write overlapping 4T calls_per_s [calls/s] ↑|1622.6|1641.11|🔴 −1.01× (-1.13%)|
|write overlapping 4T gc_seconds [s] ↓|0.283539|0|—|
|write overlapping 4T attempted_keys [count] ·|1.444e+06|1.46e+06|—|
|write overlapping 4T committed_keys [count] ·|361000|368000|—|
|write overlapping 4T committed/s [keys/s] ↑|180289|183677|🔴 −1.02× (-1.84%)|
|write overlapping 8T seconds [s] ·|2.00494|2.00448|—|
|write overlapping 8T keys_per_s [key-ops/s] ↑|2.25961e+06|2.0931e+06|🟢 +1.08× (+7.96%)|
|write overlapping 8T calls_per_s [calls/s] ↑|2259.61|2093.1|🟢 +1.08× (+7.96%)|
|write overlapping 8T gc_seconds [s] ↓|0.138021|0|—|
|write overlapping 8T attempted_keys [count] ·|2.1305e+06|1.973e+06|—|
|write overlapping 8T committed_keys [count] ·|267500|247000|—|
|write overlapping 8T committed/s [keys/s] ↑|133476|123300|🟢 +1.08× (+8.25%)|
|write overlapping 16T seconds [s] ·|2.00674|2.00902|—|
|write overlapping 16T keys_per_s [key-ops/s] ↑|2.8008e+06|2.55984e+06|🟢 +1.09× (+9.41%)|
|write overlapping 16T calls_per_s [calls/s] ↑|2800.8|2559.84|🟢 +1.09× (+9.41%)|
|write overlapping 16T gc_seconds [s] ↓|0|0|⚪ 1.00× (0.00%)|
|write overlapping 16T attempted_keys [count] ·|2.7235e+06|2.491e+06|—|
|write overlapping 16T committed_keys [count] ·|173500|161000|—|
|write overlapping 16T committed/s [keys/s] ↑|86458.2|80190.9|🟢 +1.08× (+7.82%)|
|write disjoint 1T attempted/s [keys/s] ·|489719|491486|—|
|write disjoint 1T success_pct [%] ↑|100|100|⚪ 1.00× (0.00%)|
|write disjoint 2T attempted/s [keys/s] ·|403733|245897|—|
|write disjoint 2T success_pct [%] ↑|100|100|⚪ 1.00× (0.00%)|
|write disjoint 4T attempted/s [keys/s] ·|365524|214623|—|
|write disjoint 4T success_pct [%] ↑|100|100|⚪ 1.00× (0.00%)|
|write disjoint 8T attempted/s [keys/s] ·|273152|131014|—|
|write disjoint 8T success_pct [%] ↑|100|100|⚪ 1.00× (0.00%)|
|write disjoint 16T attempted/s [keys/s] ·|285291|126211|—|
|write disjoint 16T success_pct [%] ↑|100|100|⚪ 1.00× (0.00%)|
|write overlapping 1T attempted/s [keys/s] ·|471104|484342|—|
|write overlapping 1T success_pct [%] ↑|100|100|⚪ 1.00× (0.00%)|
|write overlapping 2T attempted/s [keys/s] ·|647655|614666|—|
|write overlapping 2T success_pct [%] ↑|50|50|⚪ 1.00× (0.00%)|
|write overlapping 4T attempted/s [keys/s] ·|721155|728716|—|
|write overlapping 4T success_pct [%] ↑|25|25.018|🔴 −1.001× (-0.07%)|
|write overlapping 8T attempted/s [keys/s] ·|1.06307e+06|984901|—|
|write overlapping 8T success_pct [%] ↑|12.5555|12.54|🟢 +1.001× (+0.12%)|
|write overlapping 16T attempted/s [keys/s] ·|1.35717e+06|1.23997e+06|—|
|write overlapping 16T success_pct [%] ↑|6.36187|6.47181|🔴 −1.02× (-1.70%)|
|GC total (s) [s] ↓|0.845144|0.714527|🔴 −1.18× (-18.28%)|

## StorageManager

|Metric|x-step8 hash reuse (line1) A|Previous Step 7 #42 (line1)|x-step8 hash reuse (line1) vs Previous Step 7 #42 (line1)|
|---|---|---|---|
|random reserve median_ms [ms] ↓|0.469001|0.449813|🔴 −1.04× (-4.27%)|
|random reserve p90_ms [ms] ↓|0.52459|0.484385|🔴 −1.08× (-8.30%)|
|random reserve mean_ms [ms] ↓|0.476192|0.448136|🔴 −1.06× (-6.26%)|
|random reserve p99_ms [ms] ↓|0.591556|0.524207|🔴 −1.13× (-12.85%)|
|random storage median_ms [ms] ↓|0.125265|0.368518|🟢 +2.94× (+66.01%)|
|random storage p90_ms [ms] ↓|0.142564|0.401937|🟢 +2.82× (+64.53%)|
|random storage mean_ms [ms] ↓|0.126515|0.363134|🟢 +2.87× (+65.16%)|
|random storage p99_ms [ms] ↓|0.156077|0.440067|🟢 +2.82× (+64.53%)|
|random finish median_ms [ms] ↓|0.330766|0.471991|🟢 +1.43× (+29.92%)|
|random finish p90_ms [ms] ↓|0.372762|0.504432|🟢 +1.35× (+26.10%)|
|random finish mean_ms [ms] ↓|0.335687|0.456723|🟢 +1.36× (+26.50%)|
|random finish p99_ms [ms] ↓|0.399652|0.554493|🟢 +1.39× (+27.92%)|
|random cycle median_ms [ms] ↓|0.923363|1.28522|🟢 +1.39× (+28.16%)|
|random cycle p90_ms [ms] ↓|1.03422|1.38104|🟢 +1.34× (+25.11%)|
|random cycle mean_ms [ms] ↓|0.936997|1.26799|🟢 +1.35× (+26.10%)|
|random cycle p99_ms [ms] ↓|1.13915|1.48872|🟢 +1.31× (+23.48%)|
|random ordered median_ms [ms] ↓|0.0752848|0.132424|🟢 +1.76× (+43.15%)|
|random ordered p90_ms [ms] ↓|0.0859004|0.14075|🟢 +1.64× (+38.97%)|
|random ordered mean_ms [ms] ↓|0.0765384|0.126467|🟢 +1.65× (+39.48%)|
|random ordered p99_ms [ms] ↓|0.102077|0.152246|🟢 +1.49× (+32.95%)|
|overlapping reserve median_ms [ms] ↓|0.112016|0.17295|🟢 +1.54× (+35.23%)|
|overlapping reserve p90_ms [ms] ↓|0.126935|0.221347|🟢 +1.74× (+42.65%)|
|overlapping reserve mean_ms [ms] ↓|0.130501|0.188686|🟢 +1.45× (+30.84%)|
|overlapping reserve p99_ms [ms] ↓|0.48332|0.479976|🔴 −1.01× (-0.70%)|
|overlapping storage median_ms [ms] ↓|0.111157|0.327429|🟢 +2.95× (+66.05%)|
|overlapping storage p90_ms [ms] ↓|0.121985|0.367723|🟢 +3.01× (+66.83%)|
|overlapping storage mean_ms [ms] ↓|0.111235|0.334964|🟢 +3.01× (+66.79%)|
|overlapping storage p99_ms [ms] ↓|0.129978|0.394666|🟢 +3.04× (+67.07%)|
|overlapping finish median_ms [ms] ↓|0.349773|0.439493|🟢 +1.26× (+20.41%)|
|overlapping finish p90_ms [ms] ↓|0.378216|0.493215|🟢 +1.30× (+23.32%)|
|overlapping finish mean_ms [ms] ↓|0.349415|0.450962|🟢 +1.29× (+22.52%)|
|overlapping finish p99_ms [ms] ↓|0.416885|0.534769|🟢 +1.28× (+22.04%)|
|overlapping cycle median_ms [ms] ↓|0.575506|0.963606|🟢 +1.67× (+40.28%)|
|overlapping cycle p90_ms [ms] ↓|0.631227|1.08245|🟢 +1.71× (+41.69%)|
|overlapping cycle mean_ms [ms] ↓|0.591151|0.97356|🟢 +1.65× (+39.28%)|
|overlapping cycle p99_ms [ms] ↓|0.935099|1.35341|🟢 +1.45× (+30.91%)|
|overlapping ordered median_ms [ms] ↓|0.0733346|0.124679|🟢 +1.70× (+41.18%)|
|overlapping ordered p90_ms [ms] ↓|0.0804645|0.14034|🟢 +1.74× (+42.66%)|
|overlapping ordered mean_ms [ms] ↓|0.0731455|0.127478|🟢 +1.74× (+42.62%)|
|overlapping ordered p99_ms [ms] ↓|0.0869435|0.150696|🟢 +1.73× (+42.31%)|

## Worker diagnostics

|Metric|x-step8 hash reuse (line1) A|Previous Step 7 #42 (line1)|x-step8 hash reuse (line1) vs Previous Step 7 #42 (line1)|
|---|---|---|---|
|1T switches [count] ↓|2|2|⚪ 1.00× (0.00%)|
|1T p50_ms [ms] ↓|0.217061|0.206167|🔴 −1.05× (-5.28%)|
|1T p99_ms [ms] ↓|0.258152|0.261037|🟢 +1.01× (+1.11%)|
|1T max_ms [ms] ↓|0.364924|0.369286|🟢 +1.01× (+1.18%)|
|1T min_cycles [count] ·|9210|9295|—|
|1T max_cycles [count] ·|9210|9295|—|
|1T total_cycles [count] ·|9210|9295|—|
|2T switches [count] ↓|7340|7343|🟢 +1.0004× (+0.04%)|
|2T p50_ms [ms] ↓|0.277365|0.288032|🟢 +1.04× (+3.70%)|
|2T p99_ms [ms] ↓|0.920344|0.925768|🟢 +1.01× (+0.59%)|
|2T max_ms [ms] ↓|5.46895|5.48223|🟢 +1.002× (+0.24%)|
|2T min_cycles [count] ·|3940|3843|—|
|2T max_cycles [count] ·|3959|3958|—|
|2T total_cycles [count] ·|7890|7801|—|
|4T switches [count] ↓|7375|7394|🟢 +1.003× (+0.26%)|
|4T p50_ms [ms] ↓|0.273273|0.279465|🟢 +1.02× (+2.22%)|
|4T p99_ms [ms] ↓|2.01963|2.01627|🔴 −1.002× (-0.17%)|
|4T max_ms [ms] ↓|7.23683|7.19348|🔴 −1.01× (-0.60%)|
|4T min_cycles [count] ·|1960|1945|—|
|4T max_cycles [count] ·|2006|1978|—|
|4T total_cycles [count] ·|7923|7844|—|
|8T switches [count] ↓|7366|7347|🔴 −1.003× (-0.26%)|
|8T p50_ms [ms] ↓|0.302544|0.3067|🟢 +1.01× (+1.36%)|
|8T p99_ms [ms] ↓|4.28688|4.30097|🟢 +1.003× (+0.33%)|
|8T max_ms [ms] ↓|9.82026|9.53194|🔴 −1.03× (-3.02%)|
|8T min_cycles [count] ·|922|914|—|
|8T max_cycles [count] ·|957|954|—|
|8T total_cycles [count] ·|7499|7447|—|
|16T switches [count] ↓|13462|13388|🔴 −1.01× (-0.55%)|
|16T p50_ms [ms] ↓|4.73296|4.74943|🟢 +1.003× (+0.35%)|
|16T p99_ms [ms] ↓|8.89922|5.32604|🔴 −1.67× (-67.09%)|
|16T max_ms [ms] ↓|15.6443|18.9042|🟢 +1.21× (+17.24%)|
|16T min_cycles [count] ·|414|411|—|
|16T max_cycles [count] ·|437|437|—|
|16T total_cycles [count] ·|6714|6703|—|

## Packed key cycle

|Metric|x-step8 hash reuse (line1) A|Previous Step 7 #42 (line1)|x-step8 hash reuse (line1) vs Previous Step 7 #42 (line1)|
|---|---|---|---|
|random decode median_ms [ms] ↓|0.0243841|0.0247667|🟢 +1.02× (+1.54%)|
|random decode p90_ms [ms] ↓|0.0266271|0.0265066|🔴 −1.005× (-0.45%)|
|random decode mean_ms [ms] ↓|0.0243925|0.0248871|🟢 +1.02× (+1.99%)|
|random decode p99_ms [ms] ↓|0.0339345|0.0346625|🟢 +1.02× (+2.10%)|
|random reserve median_ms [ms] ↓|0.616347|0.615533|🔴 −1.001× (-0.13%)|
|random reserve p90_ms [ms] ↓|0.679537|0.657738|🔴 −1.03× (-3.31%)|
|random reserve mean_ms [ms] ↓|0.615941|0.611094|🔴 −1.01× (-0.79%)|
|random reserve p99_ms [ms] ↓|0.735098|0.703146|🔴 −1.05× (-4.54%)|
|random read median_ms [ms] ↓|0.0572426|0.0571667|🔴 −1.001× (-0.13%)|
|random read p90_ms [ms] ↓|0.0665155|0.0599689|🔴 −1.11× (-10.92%)|
|random read mean_ms [ms] ↓|0.0584032|0.0570658|🔴 −1.02× (-2.34%)|
|random read p99_ms [ms] ↓|0.0705494|0.063843|🔴 −1.11× (-10.50%)|
|random views median_ms [ms] ↓|1.82461|1.83421|🟢 +1.01× (+0.52%)|
|random views p90_ms [ms] ↓|1.90657|1.91381|🟢 +1.004× (+0.38%)|
|random views mean_ms [ms] ↓|2.15546|2.0048|🔴 −1.08× (-7.51%)|
|random views p99_ms [ms] ↓|2.00457|2.01857|🟢 +1.01× (+0.69%)|
|random finish median_ms [ms] ↓|0.235694|0.241636|🟢 +1.03× (+2.46%)|
|random finish p90_ms [ms] ↓|0.257661|0.26066|🟢 +1.01× (+1.15%)|
|random finish mean_ms [ms] ↓|0.236012|0.24218|🟢 +1.03× (+2.55%)|
|random finish p99_ms [ms] ↓|0.292582|0.288099|🔴 −1.02× (-1.56%)|
|random cycle median_ms [ms] ↓|2.73911|2.77937|🟢 +1.01× (+1.45%)|
|random cycle p90_ms [ms] ↓|2.89722|2.88659|🔴 −1.004× (-0.37%)|
|random cycle mean_ms [ms] ↓|3.09963|2.94551|🔴 −1.05× (-5.23%)|
|random cycle p99_ms [ms] ↓|3.07968|3.0534|🔴 −1.01× (-0.86%)|
|overlapping decode median_ms [ms] ↓|0.0236395|0.024226|🟢 +1.02× (+2.42%)|
|overlapping decode p90_ms [ms] ↓|0.0255326|0.0263005|🟢 +1.03× (+2.92%)|
|overlapping decode mean_ms [ms] ↓|0.0234218|0.024191|🟢 +1.03× (+3.18%)|
|overlapping decode p99_ms [ms] ↓|0.0294604|0.0311815|🟢 +1.06× (+5.52%)|
|overlapping reserve median_ms [ms] ↓|0.357177|0.369874|🟢 +1.04× (+3.43%)|
|overlapping reserve p90_ms [ms] ↓|0.548534|0.564775|🟢 +1.03× (+2.88%)|
|overlapping reserve mean_ms [ms] ↓|0.385655|0.410222|🟢 +1.06× (+5.99%)|
|overlapping reserve p99_ms [ms] ↓|0.641902|0.663543|🟢 +1.03× (+3.26%)|
|overlapping read median_ms [ms] ↓|0.0535127|0.0534145|🔴 −1.002× (-0.18%)|
|overlapping read p90_ms [ms] ↓|0.056266|0.057185|🟢 +1.02× (+1.61%)|
|overlapping read mean_ms [ms] ↓|0.0520652|0.0528651|🟢 +1.02× (+1.51%)|
|overlapping read p99_ms [ms] ↓|0.0604555|0.0612075|🟢 +1.01× (+1.23%)|
|overlapping views median_ms [ms] ↓|1.7999|1.81892|🟢 +1.01× (+1.05%)|
|overlapping views p90_ms [ms] ↓|1.87463|1.93709|🟢 +1.03× (+3.22%)|
|overlapping views mean_ms [ms] ↓|1.91015|2.17312|🟢 +1.14× (+12.10%)|
|overlapping views p99_ms [ms] ↓|1.95656|2.04778|🟢 +1.05× (+4.45%)|
|overlapping finish median_ms [ms] ↓|0.184358|0.186032|🟢 +1.01× (+0.90%)|
|overlapping finish p90_ms [ms] ↓|0.218802|0.233482|🟢 +1.07× (+6.29%)|
|overlapping finish mean_ms [ms] ↓|0.187475|0.194398|🟢 +1.04× (+3.56%)|
|overlapping finish p99_ms [ms] ↓|0.254851|0.262751|🟢 +1.03× (+3.01%)|
|overlapping cycle median_ms [ms] ↓|2.44592|2.51297|🟢 +1.03× (+2.67%)|
|overlapping cycle p90_ms [ms] ↓|2.57985|2.7806|🟢 +1.08× (+7.22%)|
|overlapping cycle mean_ms [ms] ↓|2.57746|2.88494|🟢 +1.12× (+10.66%)|
|overlapping cycle p99_ms [ms] ↓|2.88194|2.97416|🟢 +1.03× (+3.10%)|
