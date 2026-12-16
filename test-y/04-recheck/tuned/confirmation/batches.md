# Diagnostic CPU time per inline batch

[Method](README.md) · [Every batch](batches.csv)

All times are means in ms. Events count batches with at least one occurrence. The slowest three batches are selected separately in each process and pattern. Thread CPU includes a few extra clock calls, so a small negative residual is possible. GC time overlaps thread CPU.

|Pattern|Revision|Group|Batches|Cycle|Clone and finish|Thread CPU|Wall minus CPU|GC|Gen 2 GC|Preempted|Voluntary switch|Gen 2|CPU changed|Median MHz|
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
|overlapping|Before (line1)|other 296|1776|4.6789|4.5467|4.6799|-0.0010|0.1081|0.0000|34|40|0|0|3100.0|
|overlapping|Before (line1)|p99|6|5.3190|4.9953|5.3226|-0.0035|0.1140|0.0000|0|0|0|0|3050.1|
|overlapping|Before (line1)|slowest 3|18|19.5607|19.2594|19.5591|0.0016|14.0966|14.0037|3|1|4|0|3056.9|
|overlapping|Tuned (line1)|other 296|1776|4.7180|4.5888|4.7192|-0.0012|0.1079|0.0000|29|37|0|0|3100.0|
|overlapping|Tuned (line1)|p99|6|5.3565|4.8554|5.3598|-0.0033|0.1933|0.0000|0|0|0|0|3089.0|
|overlapping|Tuned (line1)|slowest 3|18|16.1218|15.7087|16.1140|0.0078|10.7804|10.5335|1|4|3|0|3111.0|
|random|Before (line1)|other 296|1776|5.0854|4.5752|5.0871|-0.0017|0.1209|0.0000|38|44|0|0|3100.0|
|random|Before (line1)|p99|6|5.6630|5.1304|5.6666|-0.0037|0.1899|0.0000|0|0|0|0|3057.5|
|random|Before (line1)|slowest 3|18|8.4441|7.8801|8.4483|-0.0042|2.8761|2.6774|0|0|1|0|3047.8|
|random|Tuned (line1)|other 296|1776|5.0945|4.5857|5.0968|-0.0023|0.1219|0.0000|27|31|0|0|3105.8|
|random|Tuned (line1)|p99|6|5.7087|5.1681|5.7008|0.0079|0.1977|0.0000|1|0|0|0|3012.3|
|random|Tuned (line1)|slowest 3|18|9.2474|8.6126|9.2512|-0.0037|2.9921|2.8313|1|0|1|0|3072.4|


## Four slowest batches in each group (ms)

|Pair|Revision|Pattern|4th|3rd|2nd|Slowest|
|---|---|---|---|---|---|---|
|1|Tuned (line1)|overlapping|5.1345|5.1402|5.1470|66.9041|
|1|Tuned (line1)|random|5.6986|5.7531|5.8667|5.9533|
|1|Before (line1)|overlapping|5.3714|5.3765|5.4031|68.6849|
|1|Before (line1)|random|5.7069|5.7251|5.7913|53.3389|
|2|Tuned (line1)|overlapping|5.4170|5.6123|8.0554|69.5830|
|2|Tuned (line1)|random|5.7959|6.9694|9.6651|10.6607|
|2|Before (line1)|overlapping|5.7243|5.8363|7.1322|7.1327|
|2|Before (line1)|random|5.6822|5.7304|5.9686|6.1109|
|3|Tuned (line1)|overlapping|5.1812|5.5258|5.5571|5.6143|
|3|Tuned (line1)|random|5.7562|5.7660|5.7930|5.9289|
|3|Before (line1)|overlapping|5.1783|5.1808|5.2402|67.3701|
|3|Before (line1)|random|5.6308|5.6590|5.6764|6.0649|
|4|Tuned (line1)|overlapping|5.4796|5.5666|5.7904|6.1602|
|4|Tuned (line1)|random|5.6830|5.7213|5.7969|7.5408|
|4|Before (line1)|overlapping|5.2195|5.2763|5.4133|7.2277|
|4|Before (line1)|random|5.6710|5.6816|5.8341|5.9584|
|5|Tuned (line1)|overlapping|5.5658|5.6209|5.7055|5.7464|
|5|Tuned (line1)|random|5.8270|5.8715|6.0244|56.3119|
|5|Before (line1)|overlapping|5.1879|5.1894|5.3454|70.1017|
|5|Before (line1)|random|5.7038|5.7045|5.7312|6.0543|
|6|Tuned (line1)|overlapping|5.3608|5.5764|5.5864|67.3001|
|6|Tuned (line1)|random|5.4916|5.5489|5.5815|5.7007|
|6|Before (line1)|overlapping|5.2329|5.4908|5.5745|65.1160|
|6|Before (line1)|random|5.5831|5.6014|5.6700|5.6934|
