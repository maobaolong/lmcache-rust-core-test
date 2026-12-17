# Worker diagnostics

[Driver](../../scripts/driver/fairness.py) · [Second schedule](worker_check.sh) · [Additional samples](extra-workers/) · [Acceptance](gates.md)

The initial 14 rounds rotated three builds. After observing large early four-thread p50 differences we ran 16 more pairs alternating the order of the base and final build. The two sets are reported separately. Each value is the median of per-process statistics. Max measures the single longest worker cycle within a process. Switch counts measure voluntary context switches summed across worker threads during the sampled cycles. The test does not invoke the Server. None of these rows affect the 162 acceptance checks.

## Three builds · 14 rounds

|Metric|Rust Session (line1)|y-step9 (line1)|Rust Session (line1) vs y-step9 (line1)|Pairs favoring Rust Session (line1) vs y-step9 (line1)|
|---|---|---|---|---|
|1T switches [count] ↓|2|2|⚪ 1.00× (0.00%)|2|
|1T p50_ms [ms] ↓|0.233898|0.233573|🔴 −1.001× (-0.14%)|5|
|1T p99_ms [ms] ↓|0.260885|0.262265|🟢 +1.01× (+0.53%)|8|
|1T max_ms [ms] ↓|0.366795|0.387232|🟢 +1.06× (+5.28%)|7|
|1T min_cycles [count] ·|8848|8751|—|—|
|1T max_cycles [count] ·|8848|8751|—|—|
|1T total_cycles [count] ·|8848|8751|—|—|
|2T switches [count] ↓|7345.5|7330|🔴 −1.002× (-0.21%)|7|
|2T p50_ms [ms] ↓|0.295877|0.299304|🟢 +1.01× (+1.14%)|7|
|2T p99_ms [ms] ↓|0.928503|0.93126|🟢 +1.003× (+0.30%)|8|
|2T max_ms [ms] ↓|5.49171|5.49942|🟢 +1.001× (+0.14%)|8|
|2T min_cycles [count] ·|3819|3803.5|—|—|
|2T max_cycles [count] ·|3868.5|3861|—|—|
|2T total_cycles [count] ·|7710.5|7664.5|—|—|
|4T switches [count] ↓|7364|7377|🟢 +1.002× (+0.18%)|10|
|4T p50_ms [ms] ↓|0.303978|0.307388|🟢 +1.01× (+1.11%)|8|
|4T p99_ms [ms] ↓|2.039|2.03659|🔴 −1.001× (-0.12%)|7|
|4T max_ms [ms] ↓|7.23236|7.17794|🔴 −1.01× (-0.76%)|4|
|4T min_cycles [count] ·|1864.5|1861.5|—|—|
|4T max_cycles [count] ·|1922|1898.5|—|—|
|4T total_cycles [count] ·|7571.5|7532|—|—|
|8T switches [count] ↓|7347.5|7341|🔴 −1.001× (-0.09%)|7|
|8T p50_ms [ms] ↓|3.03894|3.9133|🟢 +1.29× (+22.34%)|7|
|8T p99_ms [ms] ↓|4.32824|4.30838|🔴 −1.005× (-0.46%)|7|
|8T max_ms [ms] ↓|9.61127|9.48574|🔴 −1.01× (-1.32%)|5|
|8T min_cycles [count] ·|897|904|—|—|
|8T max_cycles [count] ·|938|930.5|—|—|
|8T total_cycles [count] ·|7338.5|7316|—|—|
|16T switches [count] ↓|12731|12696|🔴 −1.003× (-0.28%)|5|
|16T p50_ms [ms] ↓|4.99603|5.01021|🟢 +1.003× (+0.28%)|9|
|16T p99_ms [ms] ↓|5.3889|5.3832|🔴 −1.001× (-0.11%)|7|
|16T max_ms [ms] ↓|15.6963|15.6983|🟢 +1.0001× (+0.01%)|6|
|16T min_cycles [count] ·|398|398.5|—|—|
|16T max_cycles [count] ·|429|430|—|—|
|16T total_cycles [count] ·|6543.5|6552|—|—|

## Two builds · 16 rounds

|Metric|Rust Session (line1)|y-step9 (line1)|Rust Session (line1) vs y-step9 (line1)|Pairs favoring Rust Session (line1) vs y-step9 (line1)|
|---|---|---|---|---|
|1T switches [count] ↓|2|2|⚪ 1.00× (0.00%)|2|
|1T p50_ms [ms] ↓|0.23481|0.234769|🔴 −1.0002× (-0.02%)|8|
|1T p99_ms [ms] ↓|0.265513|0.263439|🔴 −1.01× (-0.79%)|7|
|1T max_ms [ms] ↓|0.398365|0.505547|🟢 +1.27× (+21.20%)|8|
|1T min_cycles [count] ·|8623.5|8661.5|—|—|
|1T max_cycles [count] ·|8623.5|8661.5|—|—|
|1T total_cycles [count] ·|8623.5|8661.5|—|—|
|2T switches [count] ↓|7359|7332.5|🔴 −1.004× (-0.36%)|5|
|2T p50_ms [ms] ↓|0.304134|0.315576|🟢 +1.04× (+3.63%)|11|
|2T p99_ms [ms] ↓|0.934561|0.935798|🟢 +1.001× (+0.13%)|9|
|2T max_ms [ms] ↓|5.4876|5.5147|🟢 +1.005× (+0.49%)|10|
|2T min_cycles [count] ·|3788.5|3759.5|—|—|
|2T max_cycles [count] ·|3835|3794|—|—|
|2T total_cycles [count] ·|7605.5|7540.5|—|—|
|4T switches [count] ↓|7362.5|7353|🔴 −1.001× (-0.13%)|5|
|4T p50_ms [ms] ↓|0.312907|0.319372|🟢 +1.02× (+2.02%)|10|
|4T p99_ms [ms] ↓|2.04|2.04477|🟢 +1.002× (+0.23%)|9|
|4T max_ms [ms] ↓|7.2049|7.25132|🟢 +1.01× (+0.64%)|7|
|4T min_cycles [count] ·|1852|1850.5|—|—|
|4T max_cycles [count] ·|1899|1877|—|—|
|4T total_cycles [count] ·|7483.5|7449.5|—|—|
|8T switches [count] ↓|7336|7313|🔴 −1.003× (-0.31%)|6|
|8T p50_ms [ms] ↓|3.92674|3.92503|🔴 −1.0004× (-0.04%)|9|
|8T p99_ms [ms] ↓|4.34175|4.34304|🟢 +1.0003× (+0.03%)|9|
|8T max_ms [ms] ↓|9.58653|9.60187|🟢 +1.002× (+0.16%)|9|
|8T min_cycles [count] ·|898.5|898|—|—|
|8T max_cycles [count] ·|927|926.5|—|—|
|8T total_cycles [count] ·|7291.5|7264.5|—|—|
|16T switches [count] ↓|12660.5|12656|🔴 −1.0004× (-0.04%)|9|
|16T p50_ms [ms] ↓|5.02897|5.02448|🔴 −1.001× (-0.09%)|7|
|16T p99_ms [ms] ↓|5.4627|5.42722|🔴 −1.01× (-0.65%)|6|
|16T max_ms [ms] ↓|15.6285|15.5756|🔴 −1.003× (-0.34%)|8|
|16T min_cycles [count] ·|395.5|396|—|—|
|16T max_cycles [count] ·|423.5|426|—|—|
|16T total_cycles [count] ·|6466.5|6500.5|—|—|
