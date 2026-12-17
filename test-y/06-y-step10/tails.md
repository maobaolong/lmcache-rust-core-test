# Wall and thread CPU times for slow calls

[Independent probe](tails.py) · [Schedule](tails.sh) · [All observations](tails/)

One CPU on node 0, six runs on each revision. Each record contains pattern, iteration, operation, elapsed ns, thread CPU ns, voluntary and involuntary switches, minor faults and GC callback count. Per operation and pattern take the four longest elapsed intervals from each run, including the nearest-rank p99. Report their pooled medians and the number of intervals with at least one observed event. Counters and Python timers add overhead. These times cannot replace the original gates. Thread CPU time includes stalls while scheduled.

|Pattern|Operation|Implementation|All wall (µs)|Slow wall (µs)|Slow CPU (µs)|Voluntary /24|Involuntary /24|Faults /24|GC /24|
|---|---|---|---|---|---|---|---|---|---|
|random|reserve|y-step9 (line1)|448.71|761.05|760.95|0|1|1|0|
|random|reserve|Native batches (line1)|447.17|791.86|790.33|0|2|2|0|
|random|reserve|Rust Session (line1)|445.47|762.26|762.15|0|1|4|0|
|random|storage|y-step9 (line1)|117.76|182.13|182.69|0|0|0|0|
|random|storage|Native batches (line1)|117.95|185.70|186.17|0|0|0|0|
|random|storage|Rust Session (line1)|118.03|183.72|183.36|0|1|0|0|
|random|finish|y-step9 (line1)|186.75|298.62|298.67|0|0|0|0|
|random|finish|Native batches (line1)|187.14|302.45|302.47|0|0|0|0|
|random|finish|Rust Session (line1)|186.61|299.42|299.47|0|1|0|0|
|random|ordered|y-step9 (line1)|70.44|110.08|110.10|0|1|6|6|
|random|ordered|Native batches (line1)|70.26|110.90|111.00|0|0|6|6|
|random|ordered|Rust Session (line1)|69.65|109.45|109.42|0|2|6|6|
|overlapping|reserve|y-step9 (line1)|83.68|468.62|469.03|0|0|0|0|
|overlapping|reserve|Native batches (line1)|81.37|472.86|472.79|0|0|0|0|
|overlapping|reserve|Rust Session (line1)|80.62|494.90|494.85|0|0|0|0|
|overlapping|storage|y-step9 (line1)|100.30|163.99|163.44|0|1|0|8|
|overlapping|storage|Native batches (line1)|100.07|162.65|162.59|0|0|0|8|
|overlapping|storage|Rust Session (line1)|100.39|167.50|167.43|0|0|0|6|
|overlapping|finish|y-step9 (line1)|175.91|284.10|284.08|0|0|0|0|
|overlapping|finish|Native batches (line1)|176.20|281.51|281.53|0|0|0|0|
|overlapping|finish|Rust Session (line1)|175.91|285.08|284.99|0|0|0|0|
|overlapping|ordered|y-step9 (line1)|67.93|105.86|105.58|0|2|0|0|
|overlapping|ordered|Native batches (line1)|68.05|106.02|105.95|0|0|0|0|
|overlapping|ordered|Rust Session (line1)|67.08|105.95|104.92|0|2|0|0|
