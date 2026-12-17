# GPU ready p50 · ms ↓

[Method](METHOD.md) · [Raw timestamps](raw/requests.jsonl.gz) · [Unrounded results](metrics.csv) · [Individual rounds](pairs.csv)

E = `engine_driven` inline. L = `lmcache_driven` CUDA IPC. A vs B uses max(A,B) / min(A,B). 🟢 A wins, 🔴 B wins, ⚪ tie. Percent change uses B as the denominator and positive means better. Latency ↓ and throughput ↑. Each Python comparison uses the same transfer mode. Wins count paired rounds with lower L latency.

|Callers|Input|Tokens|MiB|#75 Full (line1) E|#75 Full (line1) L|#75 Full (line1) E vs Python E|#75 Full (line1) L vs Python L|#75 Full (line1) L vs #75 Full (line1) E|L wins|
|---|---|---|---|---|---|---|---|---|---|
|1|Token IDs|256|36|100.998|3.697|🔴 1.003× (-0.31%)|🔴 1.05× (-4.63%)|🟢 27.32× (+96.34%)|4/4|
|1|Token IDs|1024|144|422.816|6.238|🔴 1.01× (-1.32%)|🔴 1.01× (-0.94%)|🟢 67.79× (+98.52%)|4/4|
|1|Token IDs|4096|576|1760.247|16.476|🔴 1.02× (-1.76%)|🔴 1.02× (-1.62%)|🟢 106.84× (+99.06%)|4/4|
|1|Client hashes|256|36|102.755|3.163|🔴 1.02× (-1.84%)|🟢 1.10× (+9.49%)|🟢 32.49× (+96.92%)|4/4|
|1|Client hashes|1024|144|437.679|5.623|🔴 1.04× (-4.26%)|🟢 1.07× (+6.37%)|🟢 77.84× (+98.72%)|4/4|
|1|Client hashes|4096|576|1767.021|15.192|🔴 1.01× (-0.85%)|🟢 1.07× (+6.58%)|🟢 116.31× (+99.14%)|4/4|
|4|Token IDs|256|36|232.946|8.155|🔴 1.06× (-5.67%)|🔴 1.07× (-6.55%)|🟢 28.56× (+96.50%)|4/4|
|4|Token IDs|1024|144|1034.288|16.026|🔴 1.11× (-10.52%)|🔴 1.04× (-3.70%)|🟢 64.54× (+98.45%)|4/4|
|4|Token IDs|4096|576|3815.373|52.376|🔴 1.06× (-5.78%)|🔴 1.02× (-1.89%)|🟢 72.85× (+98.63%)|4/4|
|4|Client hashes|256|36|223.378|5.546|🟢 1.003× (+0.32%)|🟢 1.34× (+25.49%)|🟢 40.27× (+97.52%)|4/4|
|4|Client hashes|1024|144|1027.977|14.072|🔴 1.03× (-3.30%)|🟢 1.09× (+8.12%)|🟢 73.05× (+98.63%)|4/4|
|4|Client hashes|4096|576|3794.873|50.814|🔴 1.07× (-6.67%)|🟢 1.03× (+2.98%)|🟢 74.68× (+98.66%)|4/4|
