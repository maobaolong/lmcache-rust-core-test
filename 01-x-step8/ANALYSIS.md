# What changed during x-step8 (line1)

[Complete comparison](README.md) · [Interleaved trials of the intermediate build](PAIRED-intermediate.md) · [Dense layout trials](PAIRED-dense.md) · [Interleaved trials of the final build](PAIRED.md)

|Metric|x-step8 initial (line1)|x-step8 hash reuse (line1)|x-step8 dense layout (line1)|x-step8 (line1)|Previous Step 7 #42 (line1)|
|---|---|---|---|---|---|
|Read (M key-ops/s) ↑|4.4935|5.2619|5.0669|5.2073|5.0573|
|Write (M key-ops/s) ↑|0.76325|1.4148|1.3794|1.3997|1.0763|
|Successful writes (M commits/s) ↑|0.1439|0.26627|0.25959|0.26356|0.20275|
|Batch latency (ms) ↓|0.81|0.47846|0.49819|0.48202|0.47976|
|unsafe_read mean (ms) ↓|5.8207|0.3672|0.37754|0.36633|0.36621|
|unsafe_read p99 (ms) ↓|46.241|0.78591|0.79583|0.78659|0.77108|
|Packed random view mean (ms) ↓|2.0255|2.142|1.6549|1.6365|1.8063|
|Packed overlapping view mean (ms) ↓|1.8655|1.9001|1.4673|1.4889|1.9781|
|Peak RSS after fill (MiB) ↓|763.23|761.96|762.79|762.36|762|
|Full collections during scaling (s) ↓|4.1255|0.84784|0.60628|0.56618|0.89016|

## Where performance fell short

Every directional metric with a loss over 10% against at least one Step 7 control is shown below. The archive is a different measurement window on the same host. The paired column restricts the control to rounds that measured both builds on the same CPU set. Comparing those columns shows how much the control itself varied. No time correction has been applied. The measurements cannot distinguish CPU frequency changes from other host effects. A generation-2 collection in a different two-second window can create a large percentage change against a near-zero baseline. Check the seconds as well as the percentage.

|Suite|Metric|x-step8 (line1) A|Archived Step 7 #42 (line1)|Previous Step 7 #42 (line1)|Paired Step 7 #42 (line1)|x-step8 (line1) vs Archived Step 7 #42 (line1)|x-step8 (line1) vs Previous Step 7 #42 (line1)|x-step8 (line1) vs Paired Step 7 #42 (line1)|
|---|---|---|---|---|---|---|---|---|
|public|reserve_read p99_ms [ms] ↓|1.84008|1.64067|1.79109|1.76903|🔴 −1.12× (-12.15%)|🔴 −1.03× (-2.74%)|🔴 −1.04× (-4.02%)|
|packed|random views p99_ms [ms] ↓|2.55044|2.01243|2.58545|3.1124|🔴 −1.27× (-26.73%)|🟢 +1.01× (+1.35%)|🟢 +1.22× (+18.06%)|
|packed|random cycle p99_ms [ms] ↓|3.57307|2.98529|3.53998|4.06698|🔴 −1.20× (-19.69%)|🔴 −1.01× (-0.93%)|🟢 +1.14× (+12.14%)|
|packed|overlapping read p99_ms [ms] ↓|0.0682331|0.0618231|0.067367|0.068448|🔴 −1.10× (-10.37%)|🔴 −1.01× (-1.29%)|🟢 +1.003× (+0.31%)|
|packed|overlapping views p99_ms [ms] ↓|2.53295|2.14951|2.86701|3.14646|🔴 −1.18× (-17.84%)|🟢 +1.13× (+11.65%)|🟢 +1.24× (+19.50%)|
|packed|overlapping cycle p99_ms [ms] ↓|3.25164|2.94699|3.61689|3.88659|🔴 −1.10× (-10.34%)|🟢 +1.11× (+10.10%)|🟢 +1.20× (+16.34%)|
|workers|1T p99_ms [ms] ↓|0.31007|0.255829|0.267577|0.309092|🔴 −1.21× (-21.20%)|🔴 −1.16× (-15.88%)|🔴 −1.003× (-0.32%)|

## Python result construction

The previous Step 7 #42 (line1) included Python key optimizations outside the new implementation boundary. The initial x-step8 (line1) kept the stock ObjectKey. Its hash method accesses the instance dictionary. A batch can therefore materialize many dictionaries before the caller consumes a single result. The [allocation diagnostic](../scripts/lifetime.py) isolates this effect on 1,000 cold keys following a 64,000-key fill. It records the generation-zero allocation counter and direct referents of the first key at each operation. The [outputs](allocations/) contain interpreter counters, not exact object sizes. Automatic GC is paused only in this separate allocation probe.

The intermediate version caches the exact identity hash without forcing a dictionary on every key. It preserves duplicates and independent leases. On CPython 3.12 with the required interpreter symbols, native dictionary operations reuse known hashes. Other builds take the portable path. The manager also checks slot generations before reusing an ordered plan, checks every owner before taking the single-pool path and avoids victim conversion when no observer or revoked writer needs it.

The next revision consults the existing cached hash at result group boundaries. It also keeps one immutable dense layout description per pool. It checks shape and dtype identity, valid size and allocation extent on every use. Each buffer retains its own block and pool. These changes landed together, so the table cannot attribute their separate effects from timing alone.

The final version records prefetched positions within each shard instead of copying the key into a second hash table. On swap removal it updates the position of the moved entry. A reentrant listener can change the index, so the reservation still has to match the original serial and lock epoch. Final release clears the mark. This change targets prefetch and does not change the public method signatures.

## Overlapping reads at 16 threads

The intermediate build incurred full collections inside several two-second measurement windows. The GC time comes from the generation-2 callback. It is part of elapsed time and has **not** been subtracted from the reported throughput. The breakdown shows when a loss coincides with a collection. It does not establish the cause of every slow trial.

|Implementation|Round|M key-ops/s ↑|Elapsed (s)|Generation 2 GC (s) ↓|Fraction of elapsed time ↓|
|---|---|---|---|---|---|
|x-step8 initial (line1)|1|9.5625|2.0044|0.0000|0.00%|
|x-step8 initial (line1)|2|9.6910|2.0038|0.0000|0.00%|
|x-step8 initial (line1)|3|9.6773|2.0042|0.0000|0.00%|
|x-step8 hash reuse (line1)|1|10.1744|2.0036|0.0000|0.00%|
|x-step8 hash reuse (line1)|2|8.5856|2.0036|0.3161|15.78%|
|x-step8 hash reuse (line1)|3|8.5181|2.0036|0.3106|15.50%|
|x-step8 hash reuse (line1)|4|8.6541|2.0033|0.3168|15.81%|
|x-step8 hash reuse (line1)|5|9.9761|2.0037|0.0000|0.00%|
|x-step8 hash reuse (line1)|6|10.1857|2.0037|0.0000|0.00%|
|x-step8 hash reuse (line1)|7|9.9380|2.0038|0.0000|0.00%|
|x-step8 dense layout (line1)|1|9.9437|2.0036|0.0000|0.00%|
|x-step8 dense layout (line1)|2|9.9579|2.0037|0.0000|0.00%|
|x-step8 dense layout (line1)|3|9.9021|2.0038|0.0000|0.00%|
|x-step8 dense layout (line1)|8|9.9635|2.0038|0.0000|0.00%|
|x-step8 dense layout (line1)|9|10.0455|2.0036|0.0000|0.00%|
|x-step8 dense layout (line1)|10|10.2030|2.0035|0.0000|0.00%|
|x-step8 dense layout (line1)|11|10.1547|2.0039|0.0000|0.00%|
|x-step8 (line1)|12|9.9265|2.0037|0.0000|0.00%|
|x-step8 (line1)|13|9.5725|2.0042|0.0000|0.00%|
|x-step8 (line1)|14|10.0619|2.0042|0.0000|0.00%|
|x-step8 (line1)|15|10.1185|2.0039|0.0000|0.00%|
|x-step8 (line1)|16|10.0308|2.0038|0.0000|0.00%|
|x-step8 (line1)|17|10.2230|2.0040|0.0000|0.00%|
|x-step8 (line1)|18|10.1245|2.0036|0.0000|0.00%|
|Previous Step 7 #42 (line1)|1|10.0634|2.0039|0.0000|0.00%|
|Previous Step 7 #42 (line1)|2|10.0264|2.0044|0.0000|0.00%|
|Previous Step 7 #42 (line1)|3|10.2542|2.0038|0.0000|0.00%|
|Previous Step 7 #42 (line1)|4|10.2853|2.0038|0.0000|0.00%|
|Previous Step 7 #42 (line1)|5|10.0129|2.0038|0.0000|0.00%|
|Previous Step 7 #42 (line1)|6|10.0228|2.0033|0.0000|0.00%|
|Previous Step 7 #42 (line1)|7|9.7718|2.0035|0.0000|0.00%|
|Previous Step 7 #42 (line1)|8|9.9764|2.0033|0.0000|0.00%|
|Previous Step 7 #42 (line1)|9|9.9132|2.0040|0.0000|0.00%|
|Previous Step 7 #42 (line1)|10|9.8115|2.0040|0.0000|0.00%|
|Previous Step 7 #42 (line1)|11|10.0433|2.0037|0.0000|0.00%|
|Previous Step 7 #42 (line1)|12|10.0219|2.0035|0.0000|0.00%|
|Previous Step 7 #42 (line1)|13|10.0564|2.0035|0.0000|0.00%|
|Previous Step 7 #42 (line1)|14|10.0622|2.0032|0.0000|0.00%|
|Previous Step 7 #42 (line1)|15|10.0059|2.0040|0.0000|0.00%|
|Previous Step 7 #42 (line1)|16|10.0890|2.0033|0.0000|0.00%|
|Previous Step 7 #42 (line1)|17|9.9711|2.0038|0.0000|0.00%|
|Previous Step 7 #42 (line1)|18|9.9664|2.0035|0.0000|0.00%|
|Previous Step 7 #42 (line1)|20|10.2219|2.0033|0.0000|0.00%|
