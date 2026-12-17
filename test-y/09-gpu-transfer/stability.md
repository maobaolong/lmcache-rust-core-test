# GPU-ready p50 ↓ by round

[Overall results](README.md) · [Per-round values](pairs.csv)

Compare #75 Full (line1) with Python on the same transfer path. E = inline, L = CUDA IPC. A win means lower p50 in the same round. The range shows the lowest and highest percentage reduction across the four rounds. It is descriptive, without a significance test. The colored comparison uses the median of each arm's round medians. 🟢 favors #75 Full (line1), 🔴 favors Python.

|Callers|Input|Tokens|#75 Full (line1) E vs Python E|E wins|E range|#75 Full (line1) L vs Python L|L wins|L range|
|---|---|---|---|---|---|---|---|---|
|1|token|256|🔴 1.003× (-0.31%)|3/4|-9.15% to +4.53%|🔴 1.05× (-4.63%)|0/4|-7.16% to -1.83%|
|1|token|1024|🔴 1.01× (-1.32%)|3/4|-4.07% to +6.64%|🔴 1.01× (-0.94%)|1/4|-2.87% to +6.98%|
|1|token|4096|🔴 1.02× (-1.76%)|1/4|-4.99% to +2.30%|🔴 1.02× (-1.62%)|0/4|-2.43% to -0.34%|
|1|hash|256|🔴 1.02× (-1.84%)|1/4|-2.66% to +1.72%|🟢 1.10× (+9.49%)|4/4|+6.27% to +18.86%|
|1|hash|1024|🔴 1.04× (-4.26%)|0/4|-10.80% to -0.22%|🟢 1.07× (+6.37%)|4/4|+6.22% to +11.43%|
|1|hash|4096|🔴 1.01× (-0.85%)|1/4|-4.86% to +0.34%|🟢 1.07× (+6.58%)|4/4|+4.49% to +6.99%|
|4|token|256|🔴 1.06× (-5.67%)|1/4|-9.73% to +3.87%|🔴 1.07× (-6.55%)|0/4|-16.20% to -3.55%|
|4|token|1024|🔴 1.11× (-10.52%)|1/4|-36.84% to +3.64%|🔴 1.04× (-3.70%)|1/4|-4.78% to +6.59%|
|4|token|4096|🔴 1.06× (-5.78%)|2/4|-15.06% to +4.92%|🔴 1.02× (-1.89%)|0/4|-2.91% to -0.87%|
|4|hash|256|🟢 1.003× (+0.32%)|2/4|-16.87% to +13.18%|🟢 1.34× (+25.49%)|4/4|+16.51% to +31.49%|
|4|hash|1024|🔴 1.03× (-3.30%)|1/4|-11.92% to +3.34%|🟢 1.09× (+8.12%)|4/4|+4.50% to +11.33%|
|4|hash|4096|🔴 1.07× (-6.67%)|1/4|-8.22% to +4.37%|🟢 1.03× (+2.98%)|4/4|+1.19% to +4.23%|
