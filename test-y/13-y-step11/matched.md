# Matched final blocks

[Method](METHOD.md). Only the extra alternating #78 and #80 pairs appear here. All original and repeat data remain in the [combined report](combined-tuned.md). The public timings ran in separate processes and are not part of these paired blocks.

## StorageManager

10/40 wins. 0 losses over 10%.

|Metric|#80 A|#78|#80 vs #78|
|---|---|---|---|
|random reserve median_ms [ms] ↓|0.542108|0.547093|🟢 +1.01× (+0.91%)|
|random reserve p90_ms [ms] ↓|0.571341|0.581122|🟢 +1.02× (+1.68%)|
|random reserve mean_ms [ms] ↓|0.547483|0.554112|🟢 +1.01× (+1.20%)|
|random reserve p99_ms [ms] ↓|0.648653|0.657471|🟢 +1.01× (+1.34%)|
|random storage median_ms [ms] ↓|0.142688|0.140873|🔴 −1.01× (-1.29%)|
|random storage p90_ms [ms] ↓|0.149557|0.147878|🔴 −1.01× (-1.14%)|
|random storage mean_ms [ms] ↓|0.14449|0.142717|🔴 −1.01× (-1.24%)|
|random storage p99_ms [ms] ↓|0.167347|0.166595|🔴 −1.005× (-0.45%)|
|random finish median_ms [ms] ↓|0.237752|0.235817|🔴 −1.01× (-0.82%)|
|random finish p90_ms [ms] ↓|0.24479|0.243175|🔴 −1.01× (-0.66%)|
|random finish mean_ms [ms] ↓|0.239207|0.237756|🔴 −1.01× (-0.61%)|
|random finish p99_ms [ms] ↓|0.264987|0.261955|🔴 −1.01× (-1.16%)|
|random cycle median_ms [ms] ↓|0.920922|0.924702|🟢 +1.004× (+0.41%)|
|random cycle p90_ms [ms] ↓|0.960684|0.965547|🟢 +1.01× (+0.50%)|
|random cycle mean_ms [ms] ↓|0.93114|0.934689|🟢 +1.004× (+0.38%)|
|random cycle p99_ms [ms] ↓|1.07572|1.08725|🟢 +1.01× (+1.06%)|
|random ordered median_ms [ms] ↓|0.0876361|0.086871|🔴 −1.01× (-0.88%)|
|random ordered p90_ms [ms] ↓|0.0910489|0.090519|🔴 −1.01× (-0.59%)|
|random ordered mean_ms [ms] ↓|0.0888361|0.0881151|🔴 −1.01× (-0.82%)|
|random ordered p99_ms [ms] ↓|0.0983085|0.0957809|🔴 −1.03× (-2.64%)|
|overlapping reserve median_ms [ms] ↓|0.101336|0.101015|🔴 −1.003× (-0.32%)|
|overlapping reserve p90_ms [ms] ↓|0.115866|0.114677|🔴 −1.01× (-1.04%)|
|overlapping reserve mean_ms [ms] ↓|0.127251|0.126891|🔴 −1.003× (-0.28%)|
|overlapping reserve p99_ms [ms] ↓|0.555384|0.565959|🟢 +1.02× (+1.87%)|
|overlapping storage median_ms [ms] ↓|0.126769|0.12526|🔴 −1.01× (-1.20%)|
|overlapping storage p90_ms [ms] ↓|0.132107|0.130231|🔴 −1.01× (-1.44%)|
|overlapping storage mean_ms [ms] ↓|0.128193|0.126417|🔴 −1.01× (-1.40%)|
|overlapping storage p99_ms [ms] ↓|0.146131|0.142665|🔴 −1.02× (-2.43%)|
|overlapping finish median_ms [ms] ↓|0.226785|0.225089|🔴 −1.01× (-0.75%)|
|overlapping finish p90_ms [ms] ↓|0.23252|0.230832|🔴 −1.01× (-0.73%)|
|overlapping finish mean_ms [ms] ↓|0.228182|0.226387|🔴 −1.01× (-0.79%)|
|overlapping finish p99_ms [ms] ↓|0.245206|0.24325|🔴 −1.01× (-0.80%)|
|overlapping cycle median_ms [ms] ↓|0.456061|0.452709|🔴 −1.01× (-0.74%)|
|overlapping cycle p90_ms [ms] ↓|0.476924|0.470247|🔴 −1.01× (-1.42%)|
|overlapping cycle mean_ms [ms] ↓|0.483986|0.479846|🔴 −1.01× (-0.86%)|
|overlapping cycle p99_ms [ms] ↓|0.931674|0.951984|🟢 +1.02× (+2.13%)|
|overlapping ordered median_ms [ms] ↓|0.0858712|0.0850121|🔴 −1.01× (-1.01%)|
|overlapping ordered p90_ms [ms] ↓|0.0884077|0.0878405|🔴 −1.01× (-0.65%)|
|overlapping ordered mean_ms [ms] ↓|0.0863312|0.0858489|🔴 −1.01× (-0.56%)|
|overlapping ordered p99_ms [ms] ↓|0.093176|0.0920566|🔴 −1.01× (-1.22%)|

## Inline CPU copy

16/16 wins. 0 losses over 10%.

|Metric|#80 A|#78|#80 vs #78|
|---|---|---|---|
|random clone and finish median_ms [ms] ↓|5.12641|5.16491|🟢 +1.01× (+0.75%)|
|random clone and finish p90_ms [ms] ↓|5.32889|5.39351|🟢 +1.01× (+1.20%)|
|random clone and finish mean_ms [ms] ↓|5.20714|5.26675|🟢 +1.01× (+1.13%)|
|random clone and finish p99_ms [ms] ↓|6.81983|7.02689|🟢 +1.03× (+2.95%)|
|random inline cycle median_ms [ms] ↓|5.69834|5.73686|🟢 +1.01× (+0.67%)|
|random inline cycle p90_ms [ms] ↓|5.94487|5.98268|🟢 +1.01× (+0.63%)|
|random inline cycle mean_ms [ms] ↓|5.78966|5.85238|🟢 +1.01× (+1.07%)|
|random inline cycle p99_ms [ms] ↓|7.39431|7.61054|🟢 +1.03× (+2.84%)|
|overlapping clone and finish median_ms [ms] ↓|5.07937|5.10331|🟢 +1.005× (+0.47%)|
|overlapping clone and finish p90_ms [ms] ↓|5.15553|5.16992|🟢 +1.003× (+0.28%)|
|overlapping clone and finish mean_ms [ms] ↓|5.34625|5.43345|🟢 +1.02× (+1.60%)|
|overlapping clone and finish p99_ms [ms] ↓|6.40929|6.9499|🟢 +1.08× (+7.78%)|
|overlapping inline cycle median_ms [ms] ↓|5.21847|5.24005|🟢 +1.004× (+0.41%)|
|overlapping inline cycle p90_ms [ms] ↓|5.36445|5.58365|🟢 +1.04× (+3.93%)|
|overlapping inline cycle mean_ms [ms] ↓|5.49853|5.59479|🟢 +1.02× (+1.72%)|
|overlapping inline cycle p99_ms [ms] ↓|6.57627|7.09995|🟢 +1.08× (+7.38%)|

## Packed key cycle

13/48 wins. 0 losses over 10%.

|Metric|#80 A|#78|#80 vs #78|
|---|---|---|---|
|random decode median_ms [ms] ↓|0.0251955|0.0252891|🟢 +1.004× (+0.37%)|
|random decode p90_ms [ms] ↓|0.0273548|0.0274424|🟢 +1.003× (+0.32%)|
|random decode mean_ms [ms] ↓|0.0260573|0.0262098|🟢 +1.01× (+0.58%)|
|random decode p99_ms [ms] ↓|0.0386471|0.039815|🟢 +1.03× (+2.93%)|
|random reserve median_ms [ms] ↓|0.604309|0.597826|🔴 −1.01× (-1.08%)|
|random reserve p90_ms [ms] ↓|0.629371|0.624084|🔴 −1.01× (-0.85%)|
|random reserve mean_ms [ms] ↓|0.606136|0.600441|🔴 −1.01× (-0.95%)|
|random reserve p99_ms [ms] ↓|0.680225|0.699837|🟢 +1.03× (+2.80%)|
|random read median_ms [ms] ↓|0.0614342|0.0607069|🔴 −1.01× (-1.20%)|
|random read p90_ms [ms] ↓|0.0629639|0.0626044|🔴 −1.01× (-0.57%)|
|random read mean_ms [ms] ↓|0.0620971|0.0624649|🟢 +1.01× (+0.59%)|
|random read p99_ms [ms] ↓|0.0678031|0.0769002|🟢 +1.13× (+11.83%)|
|random views median_ms [ms] ↓|1.62868|1.60956|🔴 −1.01× (-1.19%)|
|random views p90_ms [ms] ↓|1.69474|1.68427|🔴 −1.01× (-0.62%)|
|random views mean_ms [ms] ↓|1.90908|1.8848|🔴 −1.01× (-1.29%)|
|random views p99_ms [ms] ↓|2.40872|2.95949|🟢 +1.23× (+18.61%)|
|random finish median_ms [ms] ↓|0.238357|0.231748|🔴 −1.03× (-2.85%)|
|random finish p90_ms [ms] ↓|0.255817|0.249481|🔴 −1.03× (-2.54%)|
|random finish mean_ms [ms] ↓|0.243393|0.235185|🔴 −1.03× (-3.49%)|
|random finish p99_ms [ms] ↓|0.335792|0.319188|🔴 −1.05× (-5.20%)|
|random cycle median_ms [ms] ↓|2.55611|2.52367|🔴 −1.01× (-1.29%)|
|random cycle p90_ms [ms] ↓|2.63654|2.6081|🔴 −1.01× (-1.09%)|
|random cycle mean_ms [ms] ↓|2.82797|2.80256|🔴 −1.01× (-0.91%)|
|random cycle p99_ms [ms] ↓|3.5807|4.14895|🟢 +1.16× (+13.70%)|
|overlapping decode median_ms [ms] ↓|0.0249539|0.025257|🟢 +1.01× (+1.20%)|
|overlapping decode p90_ms [ms] ↓|0.0269404|0.0270242|🟢 +1.003× (+0.31%)|
|overlapping decode mean_ms [ms] ↓|0.0260426|0.0258345|🔴 −1.01× (-0.81%)|
|overlapping decode p99_ms [ms] ↓|0.0353688|0.0329036|🔴 −1.07× (-7.49%)|
|overlapping reserve median_ms [ms] ↓|0.442746|0.432776|🔴 −1.02× (-2.30%)|
|overlapping reserve p90_ms [ms] ↓|0.599935|0.581704|🔴 −1.03× (-3.13%)|
|overlapping reserve mean_ms [ms] ↓|0.453472|0.444884|🔴 −1.02× (-1.93%)|
|overlapping reserve p99_ms [ms] ↓|0.642686|0.637066|🔴 −1.01× (-0.88%)|
|overlapping read median_ms [ms] ↓|0.058874|0.0581844|🔴 −1.01× (-1.19%)|
|overlapping read p90_ms [ms] ↓|0.0614421|0.0607185|🔴 −1.01× (-1.19%)|
|overlapping read mean_ms [ms] ↓|0.0600268|0.0590716|🔴 −1.02× (-1.62%)|
|overlapping read p99_ms [ms] ↓|0.0660839|0.0654152|🔴 −1.01× (-1.02%)|
|overlapping views median_ms [ms] ↓|1.63051|1.61409|🔴 −1.01× (-1.02%)|
|overlapping views p90_ms [ms] ↓|1.69688|1.68703|🔴 −1.01× (-0.58%)|
|overlapping views mean_ms [ms] ↓|2.10911|2.09375|🔴 −1.01× (-0.73%)|
|overlapping views p99_ms [ms] ↓|1.84732|2.25487|🟢 +1.22× (+18.07%)|
|overlapping finish median_ms [ms] ↓|0.19342|0.1791|🔴 −1.08× (-8.00%)|
|overlapping finish p90_ms [ms] ↓|0.23952|0.22095|🔴 −1.08× (-8.40%)|
|overlapping finish mean_ms [ms] ↓|0.202294|0.188709|🔴 −1.07× (-7.20%)|
|overlapping finish p99_ms [ms] ↓|0.309166|0.284305|🔴 −1.09× (-8.74%)|
|overlapping cycle median_ms [ms] ↓|2.36479|2.31561|🔴 −1.02× (-2.12%)|
|overlapping cycle p90_ms [ms] ↓|2.57032|2.52501|🔴 −1.02× (-1.79%)|
|overlapping cycle mean_ms [ms] ↓|2.84634|2.79658|🔴 −1.02× (-1.78%)|
|overlapping cycle p99_ms [ms] ↓|2.85713|3.26729|🟢 +1.14× (+12.55%)|
