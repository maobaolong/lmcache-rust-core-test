# Time after lookup · p50 in ms ↓

[Full read and lookup](tables.md) · [Timing boundaries](METHOD.md) · [Source samples](raw/requests.jsonl.gz)

For each read, subtract the return time of WAIT_PREFETCH_STATUS from the return time of END_SESSION. Compute the median in each trial, then take the median across trials. This avoids subtracting independently aggregated percentiles. The interval includes RPC, scheduling and cleanup as well as data movement. E includes inline decode and commit. L includes placement into shared paged buffers and event synchronization.

E = `engine_driven`. L = `lmcache_driven`. For A vs B, 🟢 means A wins and 🔴 means B wins. The factor divides the larger value by the smaller. Percentage reduction is 100 × (B − A) / B.

## #75 Full (line1)

|Study|Input|Chunks|Python E|Python L|#75 Full (line1) E|#75 Full (line1) L|#75 Full (line1) E vs Python E|#75 Full (line1) L vs Python L|#75 Full (line1) L vs #75 Full (line1) E|Python L vs Python E|
|---|---|---|---|---|---|---|---|---|---|---|
|Single caller|Token IDs|4|1.5182|1.4407|1.4804|1.5830|🟢 1.03× (+2.49%)|🔴 1.10× (-9.87%)|🔴 1.07× (-6.93%)|🟢 1.05× (+5.10%)|
|Single caller|Token IDs|128|5.6252|11.1337|3.9421|11.8214|🟢 1.43× (+29.92%)|🔴 1.06× (-6.18%)|🔴 3.00× (-199.88%)|🔴 1.98× (-97.92%)|
|Single caller|Token IDs|512|18.9717|38.5294|12.4291|42.7969|🟢 1.53× (+34.49%)|🔴 1.11× (-11.08%)|🔴 3.44× (-244.33%)|🔴 2.03× (-103.09%)|
|Single caller|Client hashes|4|1.4820|1.4741|1.4401|1.5197|🟢 1.03× (+2.83%)|🔴 1.03× (-3.09%)|🔴 1.06× (-5.53%)|🟢 1.01× (+0.53%)|
|Single caller|Client hashes|128|5.4443|11.0673|3.9243|10.4593|🟢 1.39× (+27.92%)|🟢 1.06× (+5.49%)|🔴 2.67× (-166.53%)|🔴 2.03× (-103.28%)|
|Single caller|Client hashes|512|18.4455|38.5920|12.1773|38.1172|🟢 1.51× (+33.98%)|🟢 1.01× (+1.23%)|🔴 3.13× (-213.02%)|🔴 2.09× (-109.22%)|
|Four callers|Token IDs|4|3.8037|7.2979|3.9532|7.7803|🔴 1.04× (-3.93%)|🔴 1.07× (-6.61%)|🔴 1.97× (-96.81%)|🔴 1.92× (-91.86%)|
|Four callers|Token IDs|128|17.2798|51.1685|10.7341|52.5249|🟢 1.61× (+37.88%)|🔴 1.03× (-2.65%)|🔴 4.89× (-389.33%)|🔴 2.96× (-196.12%)|
|Four callers|Token IDs|512|59.0885|181.0532|32.5816|186.6275|🟢 1.81× (+44.86%)|🔴 1.03× (-3.08%)|🔴 5.73× (-472.80%)|🔴 3.06× (-206.41%)|
|Four callers|Client hashes|4|3.8564|7.1773|3.9414|6.0641|🔴 1.02× (-2.20%)|🟢 1.18× (+15.51%)|🔴 1.54× (-53.86%)|🔴 1.86× (-86.11%)|
|Four callers|Client hashes|128|16.7745|50.3336|10.9101|42.1551|🟢 1.54× (+34.96%)|🟢 1.19× (+16.25%)|🔴 3.86× (-286.39%)|🔴 3.00× (-200.06%)|
|Four callers|Client hashes|512|60.9330|178.5649|32.9902|153.1763|🟢 1.85× (+45.86%)|🟢 1.17× (+14.22%)|🔴 4.64× (-364.31%)|🔴 2.93× (-193.05%)|
|Longer single-caller confirmation|Token IDs|4|1.5050|1.5067|1.4022|1.5963|🟢 1.07× (+6.83%)|🔴 1.06× (-5.95%)|🔴 1.14× (-13.84%)|🔴 1.001× (-0.11%)|
|Longer single-caller confirmation|Token IDs|128|5.6228|11.2099|3.9943|11.8642|🟢 1.41× (+28.96%)|🔴 1.06× (-5.84%)|🔴 2.97× (-197.03%)|🔴 1.99× (-99.37%)|
|Longer single-caller confirmation|Token IDs|512|19.0215|38.5210|12.7681|42.9304|🟢 1.49× (+32.88%)|🔴 1.11× (-11.45%)|🔴 3.36× (-236.23%)|🔴 2.03× (-102.51%)|
|Longer single-caller confirmation|Client hashes|4|1.4272|1.4082|1.4166|1.3478|🟢 1.01× (+0.74%)|🟢 1.04× (+4.29%)|🟢 1.05× (+4.86%)|🟢 1.01× (+1.33%)|
|Longer single-caller confirmation|Client hashes|128|5.4557|11.0803|3.8739|10.4130|🟢 1.41× (+28.99%)|🟢 1.06× (+6.02%)|🔴 2.69× (-168.80%)|🔴 2.03× (-103.10%)|
|Longer single-caller confirmation|Client hashes|512|18.6611|40.2909|12.3679|38.2174|🟢 1.51× (+33.72%)|🟢 1.05× (+5.15%)|🔴 3.09× (-209.01%)|🔴 2.16× (-115.91%)|

## #75 L1 only (line1)

|Study|Input|Chunks|Python E|Python L|#75 L1 only (line1) E|#75 L1 only (line1) L|#75 L1 only (line1) E vs Python E|#75 L1 only (line1) L vs Python L|#75 L1 only (line1) L vs #75 L1 only (line1) E|Python L vs Python E|
|---|---|---|---|---|---|---|---|---|---|---|
|Single caller|Token IDs|4|1.5182|1.4407|1.4767|1.5828|🟢 1.03× (+2.73%)|🔴 1.10× (-9.86%)|🔴 1.07× (-7.18%)|🟢 1.05× (+5.10%)|
|Single caller|Token IDs|128|5.6252|11.1337|4.1137|11.7750|🟢 1.37× (+26.87%)|🔴 1.06× (-5.76%)|🔴 2.86× (-186.24%)|🔴 1.98× (-97.92%)|
|Single caller|Token IDs|512|18.9717|38.5294|13.3949|43.4071|🟢 1.42× (+29.40%)|🔴 1.13× (-12.66%)|🔴 3.24× (-224.06%)|🔴 2.03× (-103.09%)|
|Single caller|Client hashes|4|1.4820|1.4741|1.4524|1.6375|🟢 1.02× (+2.00%)|🔴 1.11× (-11.08%)|🔴 1.13× (-12.74%)|🟢 1.01× (+0.53%)|
|Single caller|Client hashes|128|5.4443|11.0673|4.0254|11.7445|🟢 1.35× (+26.06%)|🔴 1.06× (-6.12%)|🔴 2.92× (-191.76%)|🔴 2.03× (-103.28%)|
|Single caller|Client hashes|512|18.4455|38.5920|12.8900|43.1759|🟢 1.43× (+30.12%)|🔴 1.12× (-11.88%)|🔴 3.35× (-234.96%)|🔴 2.09× (-109.22%)|
