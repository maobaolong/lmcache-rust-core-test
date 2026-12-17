# Stage comparisons

Each cell counts wins for A in A vs B. Ranges cover all six loads including regressions. A win in one run does not establish statistical significance. Each 108 includes p99 and max as separate reported statistics, and both rate units.

|Group|Mode|A vs B|GPU ready p50|GPU ready p99|Throughput|All|
|---|---|---|---|---|---|---|
|[first](first.md)|lmcache_driven|A (line1) vs Python|6/6 (+0.07% to +16.70%)|5/6 (-2.84% to +20.86%)|6/6 (+1.71% to +11.80%)|96/108|
|[first](first.md)|lmcache_driven|A (line1) vs #75 (line1)|6/6 (+2.28% to +21.16%)|5/6 (-0.16% to +23.82%)|6/6 (+3.23% to +15.83%)|98/108|
|[second](second.md)|lmcache_driven|B (line1) vs Python|6/6 (+1.13% to +17.96%)|5/6 (-23.26% to +17.24%)|6/6 (+1.83% to +14.31%)|89/108|
|[second](second.md)|lmcache_driven|B (line1) vs A (line1)|5/6 (-0.05% to +4.72%)|2/6 (-13.71% to +3.53%)|5/6 (-0.76% to +2.92%)|55/108|
|[third](third.md)|lmcache_driven|C (line1) vs Python|6/6 (+17.97% to +43.54%)|6/6 (+15.87% to +46.20%)|6/6 (+17.82% to +46.72%)|105/108|
|[third](third.md)|lmcache_driven|C (line1) vs B (line1)|6/6 (+15.46% to +40.02%)|6/6 (+14.73% to +23.37%)|6/6 (+5.82% to +35.48%)|94/108|
|[fourth](fourth.md)|lmcache_driven|D (line1) vs Python|6/6 (+19.47% to +45.33%)|6/6 (+18.71% to +41.77%)|6/6 (+20.13% to +49.91%)|108/108|
|[fourth](fourth.md)|lmcache_driven|D (line1) vs C (line1)|4/6 (-5.30% to +3.85%)|5/6 (-6.57% to +12.50%)|6/6 (+0.08% to +5.45%)|86/108|
|[fifth (disturbed)](fifth.md)|lmcache_driven|#79 (line1) vs Python|6/6 (+19.71% to +40.62%)|6/6 (+15.03% to +43.02%)|6/6 (+15.47% to +45.44%)|106/108|
|[fifth (disturbed)](fifth.md)|lmcache_driven|#79 (line1) vs D (line1)|1/6 (-2.61% to +0.65%)|4/6 (-13.55% to +5.44%)|4/6 (-2.69% to +1.29%)|56/108|
|[repeat](repeat.md)|lmcache_driven|#79 (line1) vs Python|6/6 (+20.96% to +40.87%)|6/6 (+21.70% to +45.46%)|6/6 (+19.13% to +48.03%)|108/108|
|[repeat](repeat.md)|lmcache_driven|#79 (line1) vs D (line1)|3/6 (-1.63% to +4.40%)|4/6 (-3.15% to +24.98%)|5/6 (-1.66% to +5.34%)|78/108|
|[gate](gate.md)|lmcache_driven|#79 (line1) vs Python|6/6 (+19.54% to +40.39%)|6/6 (+21.02% to +43.03%)|6/6 (+19.44% to +46.80%)|108/108|
|[gate](gate.md)|lmcache_driven|#79 (line1) vs #75 (line1)|6/6 (+20.25% to +44.06%)|6/6 (+22.87% to +44.55%)|6/6 (+21.63% to +51.57%)|108/108|
|[gate](gate.md)|engine_driven|#79 (line1) vs Python|3/6 (-9.64% to +6.82%)|4/6 (-15.06% to +14.27%)|3/6 (-8.71% to +5.23%)|61/108|
|[gate](gate.md)|engine_driven|#79 (line1) vs #75 (line1)|4/6 (-5.89% to +3.55%)|4/6 (-2.66% to +3.41%)|4/6 (-2.73% to +4.19%)|64/108|
|[hashes](hashes.md)|lmcache_driven|#79 (line1) vs Python|6/6 (+19.87% to +41.21%)|5/6 (-15.00% to +31.30%)|6/6 (+18.18% to +45.14%)|101/108|
|[hashes](hashes.md)|lmcache_driven|#79 (line1) vs #75 (line1)|6/6 (+16.53% to +36.42%)|5/6 (-26.95% to +29.05%)|6/6 (+5.35% to +34.75%)|85/108|

[All rows](tables.md) · [Method](METHOD.md)
