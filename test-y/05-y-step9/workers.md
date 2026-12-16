# Worker diagnostics

[Driver](../../scripts/driver/fairness.py) · [Second schedule](worker_check.sh) · [Additional samples](extra-workers/) · [Acceptance](gates.md)

The initial 14 rounds rotated four builds. After observing larger maxima we ran 16 more pairs alternating the order of the base and final build. The two sets are reported separately. Each value is the median of per-process statistics. Max measures the single longest worker cycle within a process. Switch counts measure voluntary context switches per process during the sampled cycles. The test does not invoke the Server. None of these rows affect the 162 acceptance checks.

## Four builds · 14 rounds

|Metric|Batch export (line1)|y-step8 (line1)|Batch export (line1) vs y-step8 (line1)|Pairs favoring Batch export (line1) vs y-step8 (line1)|
|---|---|---|---|---|
|1T switches [count] ↓|2|2|⚪ 1.00× (0.00%)|0|
|1T p50_ms [ms] ↓|0.251187|0.245215|🔴 −1.02× (-2.44%)|5|
|1T p99_ms [ms] ↓|0.274369|0.275174|🟢 +1.003× (+0.29%)|6|
|1T max_ms [ms] ↓|0.382927|0.409133|🟢 +1.07× (+6.41%)|7|
|1T min_cycles [count] ·|7960|8142|—|—|
|1T max_cycles [count] ·|7960|8142|—|—|
|1T total_cycles [count] ·|7960|8142|—|—|
|2T switches [count] ↓|7240|7263|🟢 +1.003× (+0.32%)|8|
|2T p50_ms [ms] ↓|0.789543|0.781389|🔴 −1.01× (-1.04%)|5|
|2T p99_ms [ms] ↓|0.950413|0.940146|🔴 −1.01× (-1.09%)|6|
|2T max_ms [ms] ↓|5.53381|5.49211|🔴 −1.01× (-0.76%)|7|
|2T min_cycles [count] ·|3454|3567|—|—|
|2T max_cycles [count] ·|3544.5|3584.5|—|—|
|2T total_cycles [count] ·|6988|7150.5|—|—|
|4T switches [count] ↓|7167.5|7295|🟢 +1.02× (+1.75%)|7|
|4T p50_ms [ms] ↓|1.88172|1.82865|🔴 −1.03× (-2.90%)|8|
|4T p99_ms [ms] ↓|2.09813|2.07329|🔴 −1.01× (-1.20%)|8|
|4T max_ms [ms] ↓|11.6861|7.23911|🔴 −1.61× (-61.43%)|7|
|4T min_cycles [count] ·|1722|1777|—|—|
|4T max_cycles [count] ·|1758.5|1803.5|—|—|
|4T total_cycles [count] ·|6958|7157.5|—|—|
|8T switches [count] ↓|7108|7143.5|🟢 +1.005× (+0.50%)|7|
|8T p50_ms [ms] ↓|4.08803|4.05803|🔴 −1.01× (-0.74%)|8|
|8T p99_ms [ms] ↓|4.41192|4.39118|🔴 −1.005× (-0.47%)|6|
|8T max_ms [ms] ↓|14.114|9.60598|🔴 −1.47× (-46.93%)|5|
|8T min_cycles [count] ·|833.5|851.5|—|—|
|8T max_cycles [count] ·|877.5|882|—|—|
|8T total_cycles [count] ·|6817|6917|—|—|
|16T switches [count] ↓|12410|12399|🔴 −1.001× (-0.09%)|5|
|16T p50_ms [ms] ↓|5.14694|5.14641|🔴 −1.0001× (-0.01%)|7|
|16T p99_ms [ms] ↓|6.41175|10.0066|🟢 +1.56× (+35.93%)|9|
|16T max_ms [ms] ↓|15.511|18.4405|🟢 +1.19× (+15.89%)|9|
|16T min_cycles [count] ·|381|380|—|—|
|16T max_cycles [count] ·|403.5|404|—|—|
|16T total_cycles [count] ·|6191|6179|—|—|

## Two builds · 16 rounds

|Metric|Batch export (line1)|y-step8 (line1)|Batch export (line1) vs y-step8 (line1)|Pairs favoring Batch export (line1) vs y-step8 (line1)|
|---|---|---|---|---|
|1T switches [count] ↓|2|2|⚪ 1.00× (0.00%)|2|
|1T p50_ms [ms] ↓|0.254952|0.251774|🔴 −1.01× (-1.26%)|6|
|1T p99_ms [ms] ↓|0.275548|0.272445|🔴 −1.01× (-1.14%)|6|
|1T max_ms [ms] ↓|0.551935|0.431317|🔴 −1.28× (-27.97%)|5|
|1T min_cycles [count] ·|7820.5|7895|—|—|
|1T max_cycles [count] ·|7820.5|7895|—|—|
|1T total_cycles [count] ·|7820.5|7895|—|—|
|2T switches [count] ↓|7191.5|7223.5|🟢 +1.004× (+0.44%)|12|
|2T p50_ms [ms] ↓|0.797387|0.796307|🔴 −1.001× (-0.14%)|7|
|2T p99_ms [ms] ↓|0.952862|0.953984|🟢 +1.001× (+0.12%)|10|
|2T max_ms [ms] ↓|5.49629|5.49314|🔴 −1.001× (-0.06%)|9|
|2T min_cycles [count] ·|3475|3490|—|—|
|2T max_cycles [count] ·|3502|3517.5|—|—|
|2T total_cycles [count] ·|6969.5|7007.5|—|—|
|4T switches [count] ↓|7174|7161|🔴 −1.002× (-0.18%)|9|
|4T p50_ms [ms] ↓|1.88435|1.88089|🔴 −1.002× (-0.18%)|8|
|4T p99_ms [ms] ↓|2.10666|2.09382|🔴 −1.01× (-0.61%)|9|
|4T max_ms [ms] ↓|7.24667|7.2255|🔴 −1.003× (-0.29%)|6|
|4T min_cycles [count] ·|1702.5|1711.5|—|—|
|4T max_cycles [count] ·|1752.5|1756.5|—|—|
|4T total_cycles [count] ·|6909.5|6921.5|—|—|
|8T switches [count] ↓|7125.5|7121.5|🔴 −1.001× (-0.06%)|9|
|8T p50_ms [ms] ↓|4.10684|4.10131|🔴 −1.001× (-0.13%)|7|
|8T p99_ms [ms] ↓|4.42265|4.41496|🔴 −1.002× (-0.17%)|8|
|8T max_ms [ms] ↓|12.249|9.58013|🔴 −1.28× (-27.86%)|8|
|8T min_cycles [count] ·|826|833.5|—|—|
|8T max_cycles [count] ·|871.5|866.5|—|—|
|8T total_cycles [count] ·|6791.5|6805.5|—|—|
|16T switches [count] ↓|12361.5|12351.5|🔴 −1.001× (-0.08%)|9|
|16T p50_ms [ms] ↓|5.16345|5.16024|🔴 −1.001× (-0.06%)|6|
|16T p99_ms [ms] ↓|9.99765|10.095|🟢 +1.01× (+0.96%)|9|
|16T max_ms [ms] ↓|15.8646|17.3949|🟢 +1.10× (+8.80%)|9|
|16T min_cycles [count] ·|366.5|374.5|—|—|
|16T max_cycles [count] ·|403|403.5|—|—|
|16T total_cycles [count] ·|6131.5|6153.5|—|—|
