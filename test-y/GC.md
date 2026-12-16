# Generation-2 GC in the scaling tests

The official rates include GC. A nonzero observation means the process recorded a generation-2 collection inside the measurement window. Counts and conditional medians below are diagnostic. Different rates can themselves change collection frequency. The association alone cannot establish causality. [Every interval](gc_windows.csv) includes elapsed time, collection time and operations per second.

## Round 1a · Initial y-step7 (line1) vs x-step8 (line1)

|Workload|Variant|Windows with GC|GC time in affected windows (ms)|With GC (M key-ops/s)|Without gen-2 GC (M key-ops/s)|
|---|---|---|---|---|---|
|read disjoint 1T|Initial y-step7 (line1)|0/28|—|—|2.331|
|read disjoint 1T|x-step8 (line1)|0/28|—|—|2.333|
|read disjoint 2T|Initial y-step7 (line1)|0/28|—|—|2.369|
|read disjoint 2T|x-step8 (line1)|0/28|—|—|2.350|
|read disjoint 4T|Initial y-step7 (line1)|0/28|—|—|2.309|
|read disjoint 4T|x-step8 (line1)|0/28|—|—|2.317|
|read disjoint 8T|Initial y-step7 (line1)|0/28|—|—|2.286|
|read disjoint 8T|x-step8 (line1)|0/28|—|—|2.293|
|read disjoint 16T|Initial y-step7 (line1)|0/28|—|—|2.245|
|read disjoint 16T|x-step8 (line1)|0/28|—|—|2.250|
|read overlapping 1T|Initial y-step7 (line1)|0/28|—|—|13.010|
|read overlapping 1T|x-step8 (line1)|0/28|—|—|12.942|
|read overlapping 2T|Initial y-step7 (line1)|0/28|—|—|11.480|
|read overlapping 2T|x-step8 (line1)|0/28|—|—|11.532|
|read overlapping 4T|Initial y-step7 (line1)|0/28|—|—|11.372|
|read overlapping 4T|x-step8 (line1)|0/28|—|—|11.366|
|read overlapping 8T|Initial y-step7 (line1)|0/28|—|—|11.084|
|read overlapping 8T|x-step8 (line1)|0/28|—|—|11.028|
|read overlapping 16T|Initial y-step7 (line1)|0/28|—|—|10.046|
|read overlapping 16T|x-step8 (line1)|0/28|—|—|9.996|
|write disjoint 1T|Initial y-step7 (line1)|0/28|—|—|1.436|
|write disjoint 1T|x-step8 (line1)|0/28|—|—|1.438|
|write disjoint 2T|Initial y-step7 (line1)|0/28|—|—|1.193|
|write disjoint 2T|x-step8 (line1)|0/28|—|—|1.181|
|write disjoint 4T|Initial y-step7 (line1)|0/28|—|—|1.060|
|write disjoint 4T|x-step8 (line1)|0/28|—|—|1.055|
|write disjoint 8T|Initial y-step7 (line1)|0/28|—|—|0.884|
|write disjoint 8T|x-step8 (line1)|0/28|—|—|0.888|
|write disjoint 16T|Initial y-step7 (line1)|3/28|286.97|0.744|0.839|
|write disjoint 16T|x-step8 (line1)|4/28|261.13|0.750|0.844|
|write overlapping 1T|Initial y-step7 (line1)|0/28|—|—|1.415|
|write overlapping 1T|x-step8 (line1)|0/28|—|—|1.421|
|write overlapping 2T|Initial y-step7 (line1)|0/28|—|—|1.551|
|write overlapping 2T|x-step8 (line1)|0/28|—|—|1.555|
|write overlapping 4T|Initial y-step7 (line1)|24/28|288.49|1.604|1.875|
|write overlapping 4T|x-step8 (line1)|26/28|288.63|1.616|1.905|
|write overlapping 8T|Initial y-step7 (line1)|19/28|288.20|2.004|2.368|
|write overlapping 8T|x-step8 (line1)|15/28|288.20|2.028|2.370|
|write overlapping 16T|Initial y-step7 (line1)|17/28|283.40|2.384|2.782|
|write overlapping 16T|x-step8 (line1)|8/28|290.72|2.361|2.774|

## Round 1b · y-step7 (line1) vs x-step8 (line1)

|Workload|Variant|Windows with GC|GC time in affected windows (ms)|With GC (M key-ops/s)|Without gen-2 GC (M key-ops/s)|
|---|---|---|---|---|---|
|read disjoint 1T|y-step7 (line1)|0/7|—|—|2.292|
|read disjoint 1T|x-step8 (line1)|0/7|—|—|2.255|
|read disjoint 2T|y-step7 (line1)|0/7|—|—|2.353|
|read disjoint 2T|x-step8 (line1)|0/7|—|—|2.338|
|read disjoint 4T|y-step7 (line1)|0/7|—|—|2.320|
|read disjoint 4T|x-step8 (line1)|0/7|—|—|2.307|
|read disjoint 8T|y-step7 (line1)|0/7|—|—|2.249|
|read disjoint 8T|x-step8 (line1)|0/7|—|—|2.265|
|read disjoint 16T|y-step7 (line1)|0/7|—|—|2.231|
|read disjoint 16T|x-step8 (line1)|0/7|—|—|2.229|
|read overlapping 1T|y-step7 (line1)|0/7|—|—|12.971|
|read overlapping 1T|x-step8 (line1)|0/7|—|—|12.727|
|read overlapping 2T|y-step7 (line1)|0/7|—|—|11.385|
|read overlapping 2T|x-step8 (line1)|0/7|—|—|11.293|
|read overlapping 4T|y-step7 (line1)|0/7|—|—|11.391|
|read overlapping 4T|x-step8 (line1)|0/7|—|—|11.233|
|read overlapping 8T|y-step7 (line1)|0/7|—|—|11.091|
|read overlapping 8T|x-step8 (line1)|0/7|—|—|11.005|
|read overlapping 16T|y-step7 (line1)|0/7|—|—|9.986|
|read overlapping 16T|x-step8 (line1)|0/7|—|—|9.990|
|write disjoint 1T|y-step7 (line1)|0/7|—|—|1.448|
|write disjoint 1T|x-step8 (line1)|0/7|—|—|1.450|
|write disjoint 2T|y-step7 (line1)|0/7|—|—|1.180|
|write disjoint 2T|x-step8 (line1)|0/7|—|—|1.184|
|write disjoint 4T|y-step7 (line1)|0/7|—|—|1.039|
|write disjoint 4T|x-step8 (line1)|0/7|—|—|1.051|
|write disjoint 8T|y-step7 (line1)|0/7|—|—|0.876|
|write disjoint 8T|x-step8 (line1)|0/7|—|—|0.884|
|write disjoint 16T|y-step7 (line1)|0/7|—|—|0.825|
|write disjoint 16T|x-step8 (line1)|1/7|302.28|0.693|0.848|
|write overlapping 1T|y-step7 (line1)|0/7|—|—|1.409|
|write overlapping 1T|x-step8 (line1)|0/7|—|—|1.425|
|write overlapping 2T|y-step7 (line1)|0/7|—|—|1.576|
|write overlapping 2T|x-step8 (line1)|0/7|—|—|1.503|
|write overlapping 4T|y-step7 (line1)|6/7|280.96|1.677|2.004|
|write overlapping 4T|x-step8 (line1)|6/7|287.23|1.599|1.848|
|write overlapping 8T|y-step7 (line1)|5/7|284.49|2.221|2.564|
|write overlapping 8T|x-step8 (line1)|5/7|291.14|1.980|2.372|
|write overlapping 16T|y-step7 (line1)|1/7|275.53|2.692|3.132|
|write overlapping 16T|x-step8 (line1)|4/7|291.61|2.314|2.807|

## Round 2 · y-step8 (line1) vs x-step8 (line1)

|Workload|Variant|Windows with GC|GC time in affected windows (ms)|With GC (M key-ops/s)|Without gen-2 GC (M key-ops/s)|
|---|---|---|---|---|---|
|read disjoint 1T|y-step8 (line1)|0/7|—|—|2.323|
|read disjoint 1T|x-step8 (line1)|0/7|—|—|2.293|
|read disjoint 2T|y-step8 (line1)|0/7|—|—|2.300|
|read disjoint 2T|x-step8 (line1)|0/7|—|—|2.307|
|read disjoint 4T|y-step8 (line1)|0/7|—|—|2.283|
|read disjoint 4T|x-step8 (line1)|0/7|—|—|2.314|
|read disjoint 8T|y-step8 (line1)|0/7|—|—|2.258|
|read disjoint 8T|x-step8 (line1)|0/7|—|—|2.320|
|read disjoint 16T|y-step8 (line1)|0/7|—|—|2.203|
|read disjoint 16T|x-step8 (line1)|0/7|—|—|2.229|
|read overlapping 1T|y-step8 (line1)|0/7|—|—|12.870|
|read overlapping 1T|x-step8 (line1)|0/7|—|—|12.848|
|read overlapping 2T|y-step8 (line1)|0/7|—|—|11.374|
|read overlapping 2T|x-step8 (line1)|0/7|—|—|11.481|
|read overlapping 4T|y-step8 (line1)|0/7|—|—|11.241|
|read overlapping 4T|x-step8 (line1)|0/7|—|—|11.451|
|read overlapping 8T|y-step8 (line1)|0/7|—|—|11.038|
|read overlapping 8T|x-step8 (line1)|0/7|—|—|11.031|
|read overlapping 16T|y-step8 (line1)|0/7|—|—|9.991|
|read overlapping 16T|x-step8 (line1)|0/7|—|—|10.014|
|write disjoint 1T|y-step8 (line1)|0/7|—|—|1.421|
|write disjoint 1T|x-step8 (line1)|0/7|—|—|1.438|
|write disjoint 2T|y-step8 (line1)|0/7|—|—|1.193|
|write disjoint 2T|x-step8 (line1)|0/7|—|—|1.182|
|write disjoint 4T|y-step8 (line1)|0/7|—|—|1.054|
|write disjoint 4T|x-step8 (line1)|0/7|—|—|1.061|
|write disjoint 8T|y-step8 (line1)|0/7|—|—|0.871|
|write disjoint 8T|x-step8 (line1)|0/7|—|—|0.877|
|write disjoint 16T|y-step8 (line1)|3/7|285.66|0.701|0.845|
|write disjoint 16T|x-step8 (line1)|1/7|281.31|0.692|0.841|
|write overlapping 1T|y-step8 (line1)|0/7|—|—|1.388|
|write overlapping 1T|x-step8 (line1)|0/7|—|—|1.421|
|write overlapping 2T|y-step8 (line1)|0/7|—|—|1.547|
|write overlapping 2T|x-step8 (line1)|0/7|—|—|1.554|
|write overlapping 4T|y-step8 (line1)|7/7|282.54|1.651|—|
|write overlapping 4T|x-step8 (line1)|5/7|285.71|1.605|1.902|
|write overlapping 8T|y-step8 (line1)|3/7|286.24|2.137|2.540|
|write overlapping 8T|x-step8 (line1)|6/7|284.11|2.007|2.380|
|write overlapping 16T|y-step8 (line1)|4/7|280.51|2.669|3.078|
|write overlapping 16T|x-step8 (line1)|2/7|284.71|2.399|2.750|
