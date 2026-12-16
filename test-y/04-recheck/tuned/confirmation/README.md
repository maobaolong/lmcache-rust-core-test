# Inline CPU copy · confirmation

[All 162 metrics](tables.md) · [Original, additional and combined inline comparisons](inline.md) · [Every pair](pairs.csv) · [Raw batch probes](batches/) · [Batch analysis](batches.md)

**PASS.** Overlapping clone-and-finish p99 improved 0.35% and cycle p99 improved 3.79% with all 17 pairs. Random clone-and-finish and cycle p99 regressed 1.61% and 2.17%. The other 14 inline comparisons were positive. The first three pairs alone failed.

## Why extend this test?

The tuned build's first three CPU-copy pairs failed on overlapping clone-and-finish p99 (−11.73%) and full inline cycle p99 (−12.67%). That loop runs on a single caller. The queue budget is unchanged at that depth. The [three measurements](../pairs.csv) pointed in both directions. For example, the old cycle p99 ranged from 5.28 to 7.57 ms. The two p99s include much of the same work.

After inspecting those three pairs and before the extension, the plan was to add exactly 14 pairs for all 16 inline statistics. [more.sh](more.sh) continues on CPUs 8–39 and NUMA node 0 with the original one-million-key workload, validation, GC and copy operation. Runs 304–317 alternate order, beginning with the old build. Pre-refactor and tuned receive the same number of additional runs. Controls are unchanged. No process or tail is discarded. Both the [initial decision](../tables.md) and the extended decision are reported. The extended test is a follow-up informed by the initial result.

[confirm.py](confirm.py) verifies the schedule, original checksums and result schema. It uses [gather.py](../../../gather.py) to regenerate the [merged manifest](runs.tsv) and [timeline](timeline.csv). It calculates a median of 17 per-process statistics for each inline metric. Only the 16 inline metrics change. The 146 others and all geometric-mean gates retain their original samples. See [replay instructions](../README.md).

## Slow batches

A separate six-pair probe ran the same code with clock and GC hooks on CPUs 56–71 and NUMA node 1. See [driver](batches.py), [launch script](batches.sh), [7,200 observations](batches.csv) and [per-process tails](batches.md). Linux must expose scaling_cur_freq. Each row records pattern, batch number, CPU at both ends, MHz sampled before timing, cycle and clone duration, thread CPU time, voluntary and involuntary switches, minor faults and milliseconds in GC by generation. The thread timer brackets the wall timer. Clocks, callbacks and recording change the workload. This data is diagnostic only.

With 300 batches, the original percentile function selects the fourth slowest. In the overlapping pattern those six batches per build averaged 5.319 ms before and 5.357 ms tuned. None included a context switch or a generation-2 collection. Among the three slower batches in each process, four of 18 before and three of 18 tuned included generation-2 GC. Most time was on CPU. Large GC pauses explain some extremes. They did not set the p99 in this probe. The original uninstrumented runs saved summary statistics, so the exact cause of an individual earlier outlier cannot be reconstructed.
