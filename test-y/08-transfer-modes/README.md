# Transfer modes · #75 (line1) on one Ali H200 host

[Tracking issue](https://github.com/maobaolong/LMCache/issues/77) · [Complete results](tables.md) · [Paired wins](summary.md) · [Method and replay](METHOD.md) · [Raw data](raw/)

**E = `engine_driven`** returns inline tensors. **L = `lmcache_driven`** writes into a paged CPU shared-memory cache. Both ran on CPUs 44–51 with identical payloads. The two modes ran back to back on fresh Servers. We reversed their order each round.

At 512 chunks, #75 Full (line1) had L/E read p50 ratios of **3.08× and 2.63×** for token IDs and client hashes respectively. With four callers those ratios were **4.12× and 3.40×**. The longer single-caller run measured **3.01× and 2.61×**. E ends after decoding, commit and session closure. L includes paged placement. This CPU measurement does not predict CUDA IPC or model latency.

**E won all 56 paired read p50 comparisons at 128 and 512 chunks for #75 Full (line1).** At four chunks, L won with client hashes for one caller but lost with four. At 512 chunks with four callers and client hashes, switching from E to L cut lookup p50 from 10.81 to 1.12 ms. The interval after lookup grew from 32.99 to 153.18 ms and throughput fell 53.90%. This interval includes RPC, scheduling and session closure as well as the transfer.

Against Python in the same mode, single-caller #75 Full (line1) at 512 chunks reduced token read p50 by 35.13% in E and increased it by 3.06% in L. With client hashes, p50 fell by 35.08% and 14.73% respectively. Separate probes confirmed that L used lists for tokens and native Rust transfer batches for client hashes. E used inline retrieval in both groups.

Read p50 ↓ measures a complete warm hit through END_SESSION. Tokens use the default logging and event settings. Client hashes are prepared before timing, with logging subscribers and the KV event log disabled for both modes and all backends. Compare columns within each row.

## Single caller

|Input|Chunks|#75 Full (line1) E, ms ↓|#75 Full (line1) L, ms ↓|#75 Full (line1) E vs Python E|#75 Full (line1) L vs Python L|#75 Full (line1) L vs #75 Full (line1) E|
|---|---|---|---|---|---|---|
|token|4|2.533|2.673|🔴 1.02× (-1.90%)|🔴 1.07× (-7.29%)|🔴 1.06× (-5.52%)|
|token|128|5.468|13.839|🟢 1.40× (+28.40%)|🔴 1.01× (-0.92%)|🔴 2.53× (-153.09%)|
|token|512|15.508|47.820|🟢 1.54× (+35.13%)|🔴 1.03× (-3.06%)|🔴 3.08× (-208.36%)|
|hash|4|2.486|2.265|🔴 1.004× (-0.38%)|🟢 1.10× (+8.93%)|🟢 1.10× (+8.88%)|
|hash|128|5.383|11.284|🟢 1.37× (+26.99%)|🟢 1.18× (+15.54%)|🔴 2.10× (-109.60%)|
|hash|512|14.896|39.197|🟢 1.54× (+35.08%)|🟢 1.17× (+14.73%)|🔴 2.63× (-163.15%)|

## Four callers

|Input|Chunks|#75 Full (line1) E, ms ↓|#75 Full (line1) L, ms ↓|#75 Full (line1) E vs Python E|#75 Full (line1) L vs Python L|#75 Full (line1) L vs #75 Full (line1) E|
|---|---|---|---|---|---|---|
|token|4|6.552|9.053|🔴 1.03× (-3.25%)|🔴 1.06× (-6.40%)|🔴 1.38× (-38.17%)|
|token|128|15.952|54.418|🟢 1.46× (+31.53%)|🔴 1.01× (-0.88%)|🔴 3.41× (-241.15%)|
|token|512|46.265|190.418|🟢 1.62× (+38.19%)|🔴 1.02× (-1.69%)|🔴 4.12× (-311.58%)|
|hash|4|6.566|6.929|🔴 1.04× (-3.91%)|🟢 1.20× (+16.53%)|🔴 1.06× (-5.53%)|
|hash|128|15.835|43.098|🟢 1.42× (+29.43%)|🟢 1.23× (+18.72%)|🔴 2.72× (-172.17%)|
|hash|512|45.329|154.259|🟢 1.59× (+37.25%)|🟢 1.19× (+16.16%)|🔴 3.40× (-240.31%)|

## Longer single-caller confirmation

|Input|Chunks|#75 Full (line1) E, ms ↓|#75 Full (line1) L, ms ↓|#75 Full (line1) E vs Python E|#75 Full (line1) L vs Python L|#75 Full (line1) L vs #75 Full (line1) E|
|---|---|---|---|---|---|---|
|token|4|2.405|2.681|🟢 1.05× (+4.41%)|🔴 1.05× (-4.97%)|🔴 1.11× (-11.49%)|
|token|128|5.547|13.838|🟢 1.38× (+27.35%)|🔴 1.005× (-0.45%)|🔴 2.49× (-149.47%)|
|token|512|15.853|47.737|🟢 1.51× (+33.60%)|🔴 1.03× (-2.61%)|🔴 3.01× (-201.12%)|
|hash|4|2.429|2.030|🔴 1.01× (-1.17%)|🟢 1.20× (+16.87%)|🟢 1.20× (+16.42%)|
|hash|128|5.298|11.199|🟢 1.38× (+27.64%)|🟢 1.19× (+16.10%)|🔴 2.11× (-111.36%)|
|hash|512|15.057|39.305|🟢 1.54× (+35.01%)|🟢 1.16× (+13.88%)|🔴 2.61× (-161.04%)|

[All 216 metric rows](tables.md) include complete read and lookup p50, p95, p99 and maximum latency, plus throughput. [Time after lookup](breakdown.md) · [Unrounded CSV](metrics.csv) · [Matched rounds](pairs.csv) · [Server checks](raw/servers.csv) · [Separate path counters](raw/coverage.json).
