# Mode comparison · #75 Full (line1)

[All metrics and Python controls](tables.md) · [Raw samples](raw/requests.jsonl.gz)

E = `engine_driven` (inline). L = `lmcache_driven` (CPU SHM). Read covers lookup through END_SESSION. Lookup includes prefetch wait. For A vs B, 🟢 favors A, 🔴 favors B and ⚪ marks a tie. The factor is the larger value divided by the smaller. The signed percentage uses B as denominator, with positive meaning better. Latency ↓ and throughput ↑. Wins count individual trial pairs favoring L.

|Study|Input|Chunks|Metric|#75 Full (line1) E|#75 Full (line1) L|#75 Full (line1) L vs #75 Full (line1) E|L wins|
|---|---|---|---|---|---|---|---|
|Single caller|Token IDs|4|Read p50 [ms] ↓|2.533|2.673|🔴 1.06× (-5.52%)|0/6|
|Single caller|Token IDs|4|Read p99 [ms] ↓|3.564|4.069|🔴 1.14× (-14.19%)|1/6|
|Single caller|Token IDs|4|Throughput [reads/s] ↑|380.154|365.332|🔴 1.04× (-3.90%)|1/6|
|Single caller|Token IDs|128|Read p50 [ms] ↓|5.468|13.839|🔴 2.53× (-153.09%)|0/6|
|Single caller|Token IDs|128|Read p99 [ms] ↓|6.486|24.345|🔴 3.75× (-275.33%)|2/6|
|Single caller|Token IDs|128|Throughput [reads/s] ↑|163.144|71.490|🔴 2.28× (-56.18%)|0/6|
|Single caller|Token IDs|512|Read p50 [ms] ↓|15.508|47.820|🔴 3.08× (-208.36%)|0/6|
|Single caller|Token IDs|512|Read p99 [ms] ↓|115.068|165.264|🔴 1.44× (-43.62%)|1/6|
|Single caller|Token IDs|512|Throughput [reads/s] ↑|49.390|18.216|🔴 2.71× (-63.12%)|0/6|
|Single caller|Client hashes|4|Read p50 [ms] ↓|2.486|2.265|🟢 1.10× (+8.88%)|5/6|
|Single caller|Client hashes|4|Read p99 [ms] ↓|3.527|3.155|🟢 1.12× (+10.55%)|4/6|
|Single caller|Client hashes|4|Throughput [reads/s] ↑|391.972|428.384|🟢 1.09× (+9.29%)|5/6|
|Single caller|Client hashes|128|Read p50 [ms] ↓|5.383|11.284|🔴 2.10× (-109.60%)|0/6|
|Single caller|Client hashes|128|Read p99 [ms] ↓|7.396|13.900|🔴 1.88× (-87.94%)|2/6|
|Single caller|Client hashes|128|Throughput [reads/s] ↑|168.697|86.593|🔴 1.95× (-48.67%)|0/6|
|Single caller|Client hashes|512|Read p50 [ms] ↓|14.896|39.197|🔴 2.63× (-163.15%)|0/6|
|Single caller|Client hashes|512|Read p99 [ms] ↓|111.993|147.437|🔴 1.32× (-31.65%)|0/6|
|Single caller|Client hashes|512|Throughput [reads/s] ↑|49.027|24.035|🔴 2.04× (-50.98%)|0/6|
|Four callers|Token IDs|4|Read p50 [ms] ↓|6.552|9.053|🔴 1.38× (-38.17%)|0/4|
|Four callers|Token IDs|4|Read p99 [ms] ↓|8.943|11.203|🔴 1.25× (-25.27%)|0/4|
|Four callers|Token IDs|4|Throughput [reads/s] ↑|590.615|435.909|🔴 1.35× (-26.19%)|0/4|
|Four callers|Token IDs|128|Read p50 [ms] ↓|15.952|54.418|🔴 3.41× (-241.15%)|0/4|
|Four callers|Token IDs|128|Read p99 [ms] ↓|109.757|162.335|🔴 1.48× (-47.90%)|0/4|
|Four callers|Token IDs|128|Throughput [reads/s] ↑|197.194|68.225|🔴 2.89× (-65.40%)|0/4|
|Four callers|Token IDs|512|Read p50 [ms] ↓|46.265|190.418|🔴 4.12× (-311.58%)|0/4|
|Four callers|Token IDs|512|Read p99 [ms] ↓|181.930|308.259|🔴 1.69× (-69.44%)|0/4|
|Four callers|Token IDs|512|Throughput [reads/s] ↑|52.701|17.858|🔴 2.95× (-66.11%)|0/4|
|Four callers|Client hashes|4|Read p50 [ms] ↓|6.566|6.929|🔴 1.06× (-5.53%)|1/4|
|Four callers|Client hashes|4|Read p99 [ms] ↓|8.762|9.003|🔴 1.03× (-2.75%)|1/4|
|Four callers|Client hashes|4|Throughput [reads/s] ↑|590.783|565.993|🔴 1.04× (-4.20%)|1/4|
|Four callers|Client hashes|128|Read p50 [ms] ↓|15.835|43.098|🔴 2.72× (-172.17%)|0/4|
|Four callers|Client hashes|128|Read p99 [ms] ↓|108.580|47.013|🟢 2.31× (+56.70%)|4/4|
|Four callers|Client hashes|128|Throughput [reads/s] ↑|198.777|91.937|🔴 2.16× (-53.75%)|0/4|
|Four callers|Client hashes|512|Read p50 [ms] ↓|45.329|154.259|🔴 3.40× (-240.31%)|0/4|
|Four callers|Client hashes|512|Read p99 [ms] ↓|189.383|279.403|🔴 1.48× (-47.53%)|0/4|
|Four callers|Client hashes|512|Throughput [reads/s] ↑|53.711|24.758|🔴 2.17× (-53.90%)|0/4|
|Longer single-caller confirmation|Token IDs|4|Read p50 [ms] ↓|2.405|2.681|🔴 1.11× (-11.49%)|0/4|
|Longer single-caller confirmation|Token IDs|4|Read p99 [ms] ↓|3.114|3.630|🔴 1.17× (-16.59%)|0/4|
|Longer single-caller confirmation|Token IDs|4|Throughput [reads/s] ↑|402.237|363.535|🔴 1.11× (-9.62%)|0/4|
|Longer single-caller confirmation|Token IDs|128|Read p50 [ms] ↓|5.547|13.838|🔴 2.49× (-149.47%)|0/4|
|Longer single-caller confirmation|Token IDs|128|Read p99 [ms] ↓|7.346|16.371|🔴 2.23× (-122.86%)|0/4|
|Longer single-caller confirmation|Token IDs|128|Throughput [reads/s] ↑|160.472|67.609|🔴 2.37× (-57.87%)|0/4|
|Longer single-caller confirmation|Token IDs|512|Read p50 [ms] ↓|15.853|47.737|🔴 3.01× (-201.12%)|0/4|
|Longer single-caller confirmation|Token IDs|512|Read p99 [ms] ↓|117.819|157.262|🔴 1.33× (-33.48%)|0/4|
|Longer single-caller confirmation|Token IDs|512|Throughput [reads/s] ↑|44.141|18.280|🔴 2.41× (-58.59%)|0/4|
|Longer single-caller confirmation|Client hashes|4|Read p50 [ms] ↓|2.429|2.030|🟢 1.20× (+16.42%)|4/4|
|Longer single-caller confirmation|Client hashes|4|Read p99 [ms] ↓|3.237|2.965|🟢 1.09× (+8.40%)|4/4|
|Longer single-caller confirmation|Client hashes|4|Throughput [reads/s] ↑|399.330|468.549|🟢 1.17× (+17.33%)|4/4|
|Longer single-caller confirmation|Client hashes|128|Read p50 [ms] ↓|5.298|11.199|🔴 2.11× (-111.36%)|0/4|
|Longer single-caller confirmation|Client hashes|128|Read p99 [ms] ↓|6.899|12.882|🔴 1.87× (-86.71%)|0/4|
|Longer single-caller confirmation|Client hashes|128|Throughput [reads/s] ↑|167.036|87.891|🔴 1.90× (-47.38%)|0/4|
|Longer single-caller confirmation|Client hashes|512|Read p50 [ms] ↓|15.057|39.305|🔴 2.61× (-161.04%)|0/4|
|Longer single-caller confirmation|Client hashes|512|Read p99 [ms] ↓|123.168|153.326|🔴 1.24× (-24.48%)|0/4|
|Longer single-caller confirmation|Client hashes|512|Throughput [reads/s] ↑|45.387|23.851|🔴 1.90× (-47.45%)|0/4|
