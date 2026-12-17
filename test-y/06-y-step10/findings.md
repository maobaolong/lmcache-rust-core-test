# Warm Server reads on yotta-26

[Method and builds](METHOD.md) · [All Server comparisons](server.md) · [Four callers](concurrent.md) · [Time breakdown](costs.md) · [Rejected candidates](discovery/README.md)

**Native batches made the largest difference.** For 512 chunks the median full read saved 5.055 ms against #76. Carrying the batch through lookup, read, release and touch accounted for 4.530 ms of that sequential change. Rust session hashing saved another 0.525 ms. These increments depend on the order of the two changes. They include their effects on scheduling and allocations.

## What a caller sees

Full (line1) uses the existing Rust DRAM, LRU, controllers and storage settings in the [standard CLI workload](../03-server/rpc.py). Each cell compares the first named build with the second. 🟢 favors the first. For latency the percentage is the time saved divided by the second build's time.

|Chunks|Metric (ms) ↓|y-step9 (line1)|Native batches (line1)|Rust Session (line1)|Native batches (line1) vs y-step9 (line1)|Rust Session (line1) vs Native batches (line1)|Rust Session (line1) vs y-step9 (line1)|
|---|---|---|---|---|---|---|---|
|4|Complete read p50|2.6875|2.2748|2.2195|🟢 +1.18× (+15.35%)|🟢 +1.02× (+2.43%)|🟢 +1.21× (+17.41%)|
|4|Complete read p95|3.1999|2.5826|2.4727|🟢 +1.24× (+19.29%)|🟢 +1.04× (+4.26%)|🟢 +1.29× (+22.73%)|
|4|Complete read p99|3.5437|2.8059|2.7376|🟢 +1.26× (+20.82%)|🟢 +1.02× (+2.43%)|🟢 +1.29× (+22.75%)|
|128|Complete read p50|5.0022|3.6284|3.2818|🟢 +1.38× (+27.46%)|🟢 +1.11× (+9.55%)|🟢 +1.52× (+34.39%)|
|128|Complete read p95|5.4104|3.9607|3.7245|🟢 +1.37× (+26.79%)|🟢 +1.06× (+5.96%)|🟢 +1.45× (+31.16%)|
|128|Complete read p99|5.6373|4.3331|3.9223|🟢 +1.30× (+23.13%)|🟢 +1.10× (+9.48%)|🟢 +1.44× (+30.42%)|
|512|Complete read p50|13.0567|8.5269|8.0016|🟢 +1.53× (+34.69%)|🟢 +1.07× (+6.16%)|🟢 +1.63× (+38.72%)|
|512|Complete read p95|15.8533|9.8008|9.4111|🟢 +1.62× (+38.18%)|🟢 +1.04× (+3.98%)|🟢 +1.68× (+40.64%)|
|512|Complete read p99|96.7906|90.6882|89.7974|🟢 +1.07× (+6.30%)|🟢 +1.01× (+0.98%)|🟢 +1.08× (+7.23%)|

- In a second run with 1,800 reads per size and build, rotating all six orders, complete p50 improved 18.13%, 33.57% and 41.52% vs y-step9. Complete p99 improved 15.53%, 37.95% and 42.40%. With 512 chunks p99 was still 58.15 ms and max reached 104.75 ms. The shorter standard run had p99 of 89.80 ms, only a 7.23% gain. Keep both estimates.
- Against the Python Server on the final revision, Full improved p50 by 17.65%, 53.56% and 62.57%. Selecting the Rust L1 pool alone did not activate either optimization. That configuration lost 3.82%, 1.47% and 1.80% on p50 against its counterpart at #76. The Python control moved +1.56%, −1.07% and −1.10%. Standard tests run in sequence by revision, so small changes can reflect run order.
- With four concurrent callers sharing one registered client, Full throughput rose by 39.25%, 53.43% and 73.17% compared with #76. At 512 chunks that was 63.91 to 110.68 reads/s. Complete p99 improved from 166.55 to 92.01 ms. The batch-only intermediate build was excluded from this extra experiment.
- The second change did not win every comparison. Against native batches, the standard Full maximum worsened 1.40% at 4 chunks and 1.51% at 512. In the longer run the four-chunk p99 worsened 0.01%. [All percentiles, maxima and controls](server.md) include every regression.

## What changed inside the request

- In the separate [CLI path check](probe/native/coverage.json), all 30 reads traversed native lookup, inline prepare, read, release and touch without the extra native-request switch. Object-key resolution calls went from 66 to six across the whole run, leaving the seeding stores. Rust computed all 30 token lookups. The legacy Python batch-hash call count fell from 30 to zero.
- The [independent instrumented mean](costs.md) for 512 chunks fell from 16.804 ms to 10.165 ms. Hashing, session and key work dropped from 2.081 to 0.090 ms, storage coordination outside L1 from 1.320 to 0.018 ms, and L1 reserve, access and release from 0.624 to 0.388 ms. The batch path moves work between categories. An empty span means that particular function was bypassed.
- In the final mean, work outside Server dispatch including client scheduling and transport used 36.28%, GC overlap 21.42%, client decode 15.78%, views and encoding 9.61%, dispatch outside handlers 8.81%, L1 3.82%, other handlers 3.22%, keys and hashing 0.88%, and storage coordination 0.18%. The client boundary view attributes 56.37% to prepare_retrieve. Both views describe the same time.
- The [base trace](server/y9/profile/tables.md) saw 14 of 330 large reads overlapping more than 10 ms of GC. The [final trace](server/native/profile/tables.md) saw eight. Their median completed in 91.04 ms vs 8.18 ms for the rest. Six overlapped long Server collections. This association cannot assign the cause of an individual pause in an uninstrumented trial.
- Next, separate gRPC scheduling from frame transport, then measure allocations during encode and client reconstruction. A faster L1 alone has limited leverage at this point. Retain the existing byte checks, lifetime rules and GC behavior when testing any replacement.

This is CPU loopback with warm DRAM hits. It measures neither the GPU transfer path nor model inference. [Correctness probes](verify_paths.py) cover partial retrieval and cleanup separately. Those calls do not supply performance numbers.
