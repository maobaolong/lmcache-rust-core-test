# LMCache-driven CPU SHM · Token IDs

[All single-caller results](server.md) · [Four callers](concurrent.md) · [Wire path](probe/native/coverage.json) · [Transfer timing](../shm-costs.md) · [Reproduction](../METHOD.md) · [Engine-driven results](../findings.md)

The standard Full (line1) configuration uses token IDs and normal logging. The [y-step9 (line1) counters](probe/y9/coverage.json) and the final counters both show 30 Python hash calls and 33 object-key resolutions including three stores. Zero calls entered the new inline prepare or Rust session lookup. The engine-driven gains do not transfer automatically to this path. [Client hashes](../hash-study/lm-driven/README.md) have a separate configuration and result.

The timed request includes lookup, wait, retrieve into the registered CPU blocks and end_session. The median uses the per-process medians. P95, p99 and max pool all samples within each size. A positive percentage is a saving for the first named build. All copies were checked against the source values.

## Complete reads · 330 reads per size

|Chunks|Latency (ms) ↓|y-step9 (line1)|Native batches (line1)|Rust Session (line1)|Native batches (line1) vs y-step9 (line1)|Rust Session (line1) vs y-step9 (line1)|Rust Session (line1) vs Native batches (line1)|
|---|---|---|---|---|---|---|---|
|4|Complete read p50|2.6684|2.8842|2.8633|🔴 −1.08× (-8.08%)|🔴 −1.07× (-7.30%)|🟢 +1.01× (+0.72%)|
|4|Complete read p95|3.1802|3.4203|3.2775|🔴 −1.08× (-7.55%)|🔴 −1.03× (-3.06%)|🟢 +1.04× (+4.17%)|
|4|Complete read p99|3.6392|3.8432|3.8979|🔴 −1.06× (-5.61%)|🔴 −1.07× (-7.11%)|🔴 −1.01× (-1.42%)|
|4|Complete read max|3.8744|4.9096|4.2967|🔴 −1.27× (-26.72%)|🔴 −1.11× (-10.90%)|🟢 +1.14× (+12.48%)|
|128|Complete read p50|13.1330|13.2874|13.4382|🔴 −1.01× (-1.18%)|🔴 −1.02× (-2.32%)|🔴 −1.01× (-1.13%)|
|128|Complete read p95|14.7271|15.0795|14.7799|🔴 −1.02× (-2.39%)|🔴 −1.004× (-0.36%)|🟢 +1.02× (+1.99%)|
|128|Complete read p99|90.2268|92.1982|92.8349|🔴 −1.02× (-2.18%)|🔴 −1.03× (-2.89%)|🔴 −1.01× (-0.69%)|
|128|Complete read max|114.0267|108.8882|95.1275|🟢 +1.05× (+4.51%)|🟢 +1.20× (+16.57%)|🟢 +1.14× (+12.64%)|
|512|Complete read p50|43.2412|44.5546|44.0038|🔴 −1.03× (-3.04%)|🔴 −1.02× (-1.76%)|🟢 +1.01× (+1.24%)|
|512|Complete read p95|122.0075|123.7339|128.3665|🔴 −1.01× (-1.41%)|🔴 −1.05× (-5.21%)|🔴 −1.04× (-3.74%)|
|512|Complete read p99|131.7789|138.8270|138.9557|🔴 −1.05× (-5.35%)|🔴 −1.05× (-5.45%)|🔴 −1.001× (-0.09%)|
|512|Complete read max|147.6714|149.7157|140.1524|🔴 −1.01× (-1.38%)|🟢 +1.05× (+5.09%)|🟢 +1.07× (+6.39%)|

## Complete reads · 1,800 reads per size

|Chunks|Latency (ms) ↓|y-step9 (line1)|Native batches (line1)|Rust Session (line1)|Native batches (line1) vs y-step9 (line1)|Rust Session (line1) vs y-step9 (line1)|Rust Session (line1) vs Native batches (line1)|
|---|---|---|---|---|---|---|---|
|4|Complete read p50|2.7561|2.8764|2.8796|🔴 −1.04× (-4.37%)|🔴 −1.04× (-4.48%)|🔴 −1.001× (-0.11%)|
|4|Complete read p95|3.1324|3.2441|3.3230|🔴 −1.04× (-3.57%)|🔴 −1.06× (-6.08%)|🔴 −1.02× (-2.43%)|
|4|Complete read p99|3.3892|3.5571|3.7221|🔴 −1.05× (-4.95%)|🔴 −1.10× (-9.82%)|🔴 −1.05× (-4.64%)|
|4|Complete read max|7.0059|4.6405|8.2484|🟢 +1.51× (+33.76%)|🔴 −1.18× (-17.73%)|🔴 −1.78× (-77.75%)|
|128|Complete read p50|13.3260|13.5366|13.4625|🔴 −1.02× (-1.58%)|🔴 −1.01× (-1.02%)|🟢 +1.01× (+0.55%)|
|128|Complete read p95|14.8463|14.9092|14.8655|🔴 −1.004× (-0.42%)|🔴 −1.001× (-0.13%)|🟢 +1.003× (+0.29%)|
|128|Complete read p99|16.8282|17.1457|16.4484|🔴 −1.02× (-1.89%)|🟢 +1.02× (+2.26%)|🟢 +1.04× (+4.07%)|
|128|Complete read max|109.7516|108.9412|110.1629|🟢 +1.01× (+0.74%)|🔴 −1.004× (-0.37%)|🔴 −1.01× (-1.12%)|
|512|Complete read p50|44.3081|44.2190|44.3374|🟢 +1.002× (+0.20%)|🔴 −1.001× (-0.07%)|🔴 −1.003× (-0.27%)|
|512|Complete read p95|125.8628|125.7285|126.5040|🟢 +1.001× (+0.11%)|🔴 −1.01× (-0.51%)|🔴 −1.01× (-0.62%)|
|512|Complete read p99|138.8272|137.8851|140.2860|🟢 +1.01× (+0.68%)|🔴 −1.01× (-1.05%)|🔴 −1.02× (-1.74%)|
|512|Complete read max|146.3504|149.9982|155.8334|🔴 −1.02× (-2.49%)|🔴 −1.06× (-6.48%)|🔴 −1.04× (-3.89%)|

## Four callers · Full (line1)

|Chunks|Metric|Rust Session (line1)|y-step9 (line1)|Rust Session (line1) vs y-step9 (line1)|
|---|---|---|---|---|
|4|Throughput [reads/s] ↑|420.9283|425.6753|🔴 −1.01× (-1.12%)|
|128|Throughput [reads/s] ↑|69.9621|70.8177|🔴 −1.01× (-1.21%)|
|512|Throughput [reads/s] ↑|19.5855|19.5372|🟢 +1.002× (+0.25%)|
