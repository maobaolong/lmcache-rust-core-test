# Checks by collection block

Use the [complete results](README.md) for acceptance. Each row below describes one block without earlier samples. Thresholds are −3% for the four geometric means and −10% for individual measurements. A supplementary block may regress on a different metric. [Exact values](blocks.csv) include every gated measurement in each block.

## Initial y-step7 (line1) vs x-step8 (line1)

|Suite|Trials|Lowest change|Below threshold in this block|
|---|---|---|---|
|ObjectKey|101–107|write overlapping 16T keys_per_s -13.14%|write overlapping 8T keys_per_s -11.26%, write overlapping 8T committed/s -11.15%, write overlapping 16T keys_per_s -13.14%, write overlapping 16T committed/s -12.62%|
|Geometric means|101–107|Write -2.91%|None|
|ObjectKey|108–114|write overlapping 8T committed/s -13.57%|write overlapping 8T keys_per_s -13.49%, write overlapping 8T committed/s -13.57%, write overlapping 16T keys_per_s -12.32%, write overlapping 16T committed/s -11.25%|
|Geometric means|108–114|Write -3.18%|Write -3.18%, Successful writes -3.08%|
|ObjectKey|115–121|write overlapping 16T keys_per_s -13.07%|write overlapping 16T keys_per_s -13.07%, write overlapping 16T committed/s -12.46%|
|Geometric means|115–121|Write -1.65%|None|
|ObjectKey|122–128|finish_write p99_ms -2.67%|None|
|Geometric means|122–128|Successful writes -0.18%|None|
|StorageManager|101–107|overlapping finish p90_ms -1.49%|None|
|Inline CPU copy|101–103|overlapping clone and finish p99_ms +0.23%|None|
|Packed key cycle|101–107|overlapping views p99_ms -10.05%|overlapping views p99_ms -10.05%|
|Packed key cycle|108–114|random read p99_ms -4.67%|None|

## y-step7 (line1) vs x-step8 (line1)

|Suite|Trials|Lowest change|Below threshold in this block|
|---|---|---|---|
|ObjectKey|201–207|write disjoint 16T keys_per_s -2.27%|None|
|Geometric means|201–207|Batch latency +0.61%|None|
|StorageManager|201–207|overlapping finish p99_ms -6.37%|None|
|Inline CPU copy|201–203|random clone and finish p99_ms -3.50%|None|
|Packed key cycle|201–207|overlapping views p99_ms -52.54%|overlapping decode p99_ms -12.38%, overlapping read p99_ms -20.26%, overlapping views mean_ms -12.37%, overlapping views p99_ms -52.54%, overlapping cycle p99_ms -42.26%|
|Packed key cycle|208–214|overlapping views mean_ms -14.63%|overlapping views mean_ms -14.63%, overlapping cycle mean_ms -11.83%|
|Packed key cycle|215–221|overlapping views p99_ms -14.26%|overlapping views p99_ms -14.26%, overlapping cycle p99_ms -12.67%|

## y-step8 (line1) vs x-step8 (line1)

|Suite|Trials|Lowest change|Below threshold in this block|
|---|---|---|---|
|ObjectKey|301–307|write disjoint 16T committed/s -3.41%|None|
|Geometric means|301–307|Read -0.70%|None|
|StorageManager|301–307|overlapping finish mean_ms -2.85%|None|
|Inline CPU copy|301–303|random clone and finish mean_ms -5.14%|None|
|Packed key cycle|301–307|overlapping views mean_ms -6.52%|None|
