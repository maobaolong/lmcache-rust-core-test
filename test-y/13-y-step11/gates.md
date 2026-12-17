# L1 vs #78

[Breakdown of final regressions](losses.md) · [Method](METHOD.md). Pass requires no loss over 10% on 162 metrics and no loss over 3% on the four geometric means. First uses the initial sweep alone. Combined includes every repeat. Intermediate public rows have one run, see the method for counts.

|Stage|Gate|Wins|Losses|Losses >10%|Worst|Read|Write|Successful writes|Batch latency|
|---|---|---|---|---|---|---|---|---|---|
|[Select · first](first-select.md)|FAIL|62|100|21|-78.36%|🟢 +1.01× (+0.98%)|🟢 +1.04× (+3.59%)|🟢 +1.04× (+3.67%)|🔴 −1.001× (-0.15%)|
|[Scans · first](first-scan.md)|FAIL|79|83|3|-35.37%|🔴 −1.01× (-0.52%)|🟢 +1.03× (+3.25%)|🟢 +1.03× (+3.30%)|🔴 −1.01× (-0.70%)|
|[Locks · first](first-locks.md)|FAIL|40|122|22|-95.79%|🔴 −1.02× (-1.56%)|🟢 +1.02× (+2.08%)|🟢 +1.02× (+2.13%)|🔴 −1.05× (-5.17%)|
|[Index · first](first-index.md)|FAIL|52|110|8|-37.38%|🔴 −1.05× (-4.55%)|🟢 +1.02× (+2.13%)|🟢 +1.02× (+2.11%)|🔴 −1.01× (-0.63%)|
|[#80 · first](first-tuned.md)|FAIL|72|90|15|-63.38%|🔴 −1.002× (-0.23%)|🟢 +1.04× (+3.70%)|🟢 +1.04× (+3.68%)|🟢 +1.01× (+0.64%)|
|[Select · combined](combined-select.md)|FAIL|85|77|4|-64.11%|🟢 +1.02× (+2.17%)|🟢 +1.02× (+2.13%)|🟢 +1.02× (+2.18%)|🟢 +1.01× (+0.52%)|
|[Scans · combined](combined-scan.md)|FAIL|62|100|6|-29.55%|🟢 +1.01× (+0.65%)|🟢 +1.02× (+1.80%)|🟢 +1.02× (+1.81%)|🔴 −1.0003× (-0.03%)|
|[Locks · combined](combined-locks.md)|FAIL|39|123|11|-53.98%|🔴 −1.004× (-0.40%)|🟢 +1.01× (+0.64%)|🟢 +1.01× (+0.66%)|🔴 −1.04× (-4.47%)|
|[Index · combined](combined-index.md)|FAIL|43|119|3|-17.56%|🔴 −1.04× (-3.66%)|🟢 +1.01× (+0.96%)|🟢 +1.01× (+0.88%)|🔴 −1.01× (-0.67%)|
|[#80 · combined](combined-tuned.md)|FAIL|64|98|2|-13.54%|🔴 −1.002× (-0.19%)|🟢 +1.02× (+2.48%)|🟢 +1.02× (+2.46%)|🔴 −1.001× (-0.13%)|
