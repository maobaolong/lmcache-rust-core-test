# Three-way comparisons

Each cell counts wins for A in A vs B. Ranges cover all six loads including regressions. A win in one run does not establish statistical significance. Each 108 includes p99 and max as separate reported statistics, and both rate units.

|Group|Mode|A vs B|GPU ready p50|GPU ready p99|Throughput|All|
|---|---|---|---|---|---|---|
|[gate](gate.md)|lmcache_driven|#79 (line1) vs Python|6/6 (+0.96% to +20.39%)|5/6 (-49.09% to +23.18%)|6/6 (+3.20% to +15.36%)|96/108|
|[gate](gate.md)|lmcache_driven|#79 (line1) vs #75 (line1)|6/6 (+2.70% to +29.28%)|5/6 (-62.70% to +31.47%)|6/6 (+5.60% to +22.32%)|96/108|
|[gate](gate.md)|engine_driven|#79 (line1) vs Python|4/6 (-12.18% to +4.32%)|5/6 (-7.45% to +15.52%)|5/6 (-3.15% to +3.51%)|74/108|
|[gate](gate.md)|engine_driven|#79 (line1) vs #75 (line1)|5/6 (-2.90% to +3.11%)|3/6 (-7.16% to +3.14%)|5/6 (-0.29% to +2.90%)|60/108|
|[hashes](hashes.md)|lmcache_driven|#79 (line1) vs Python|6/6 (+1.08% to +25.74%)|6/6 (+3.63% to +21.62%)|6/6 (+3.10% to +16.13%)|102/108|
|[hashes](hashes.md)|lmcache_driven|#79 (line1) vs #75 (line1)|4/6 (-0.94% to +7.15%)|5/6 (-0.66% to +12.37%)|4/6 (-0.50% to +4.08%)|73/108|

[All rows](tables.md) · [Method](METHOD.md)
