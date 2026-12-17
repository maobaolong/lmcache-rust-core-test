# Native token reads without GPU block coalescing

[#79 (line1)](https://github.com/maobaolong/LMCache/pull/79) at [`12eb53d3a`](https://github.com/maobaolong/LMCache/commit/12eb53d3ac94309a5579c4b6f71b6871da6a3201) retains A, B, D and E. C was reverted. Python, [#75 (line1)](https://github.com/maobaolong/LMCache/pull/75) and #79 (line1) all used the original GPU copy plan. Python used #75's default Python storage stack. Both Rust arms enabled native request keys. All three were remeasured.

**Default token IDs · `lmcache_driven`** — #79 (line1) won **96/108** vs Python and **96/108** vs #75 (line1).

GPU-ready p50 fell 0.96–20.39% vs Python and 2.70–29.28% vs #75 (line1). Throughput rose 3.20–15.36% and 5.60–22.32%, respectively. With four callers and 4,096 tokens, lookup p50 fell 40.39% vs Python, but retrieve plus sync still took 49.641 ms and GPU-ready p50 improved only 0.96%.

**All 12 losses against each baseline on this path were single-caller tails.** At 256 tokens, lookup p99 was 6.421 ms vs 3.354 ms on Python and 2.824 ms on #75 (line1), up 91.43% and 127.32%. GPU-ready p99 rose 49.09% and 62.70%. At 4,096 tokens, retrieve plus sync p95, p99 and max rose 2.77% and 0.70%.

The inline control had mixed results. At four callers and 256 tokens, inline lookup p50 was 46.698 ms on #79 (line1), 14.281 ms on Python and 55.625 ms on #75 (line1). All three inline variants logged extra synchronization for temporary host pinning.

[All 324 metrics](tables.md) · [Token IDs](gate.md) · [Client hashes](hashes.md) · [Reproduce](METHOD.md) · [Validation](VALIDATION.md) · [Tracking issue](https://github.com/maobaolong/LMCache/issues/77)

## Default token IDs · GPU-ready p50 [ms ↓]

A is #79 (line1). B is the named baseline. 🟢 A wins, 🔴 B wins, ⚪ tie. Factor = max(A, B) / min(A, B) from unrounded values. Positive favors A. Latency ↓ uses (B − A) / B and rates ↑ use (A − B) / B. Percentages are relative to B. Wins in the p50 table compare individual rounds.

|Callers|Tokens|Python|#75 (line1)|#79 (line1)|#79 (line1) vs Python|#79 (line1) vs #75 (line1)|Wins vs Python|
|---|---|---|---|---|---|---|---|
|1|256|3.541|3.815|3.112|🟢 1.14× (+12.13%)|🟢 1.23× (+18.43%)|4/4|
|1|1024|6.005|6.202|5.525|🟢 1.09× (+8.00%)|🟢 1.12× (+10.92%)|4/4|
|1|4096|16.082|16.262|15.274|🟢 1.05× (+5.03%)|🟢 1.06× (+6.07%)|4/4|
|4|256|7.076|7.966|5.633|🟢 1.26× (+20.39%)|🟢 1.41× (+29.28%)|4/4|
|4|1024|15.312|16.005|14.366|🟢 1.07× (+6.18%)|🟢 1.11× (+10.25%)|4/4|
|4|4096|51.304|52.222|50.812|🟢 1.01× (+0.96%)|🟢 1.03× (+2.70%)|4/4|

## Three-way results

|Input and mode|A vs B|Wins / losses / ties|GPU-ready p50 wins and range|Throughput wins and range|
|---|---|---:|---|---|
|Token IDs · `lmcache_driven`|#79 (line1) vs Python|96 / 12 / 0|6/6 (+0.96% to +20.39%)|6/6 (+3.20% to +15.36%)|
|Token IDs · `lmcache_driven`|#79 (line1) vs #75 (line1)|96 / 12 / 0|6/6 (+2.70% to +29.28%)|6/6 (+5.60% to +22.32%)|
|Token IDs · `engine_driven`|#79 (line1) vs Python|74 / 34 / 0|4/6 (-12.18% to +4.32%)|5/6 (-3.15% to +3.51%)|
|Token IDs · `engine_driven`|#79 (line1) vs #75 (line1)|60 / 48 / 0|5/6 (-2.90% to +3.11%)|5/6 (-0.29% to +2.90%)|
|Client hashes · `lmcache_driven`|#79 (line1) vs Python|102 / 6 / 0|6/6 (+1.08% to +25.74%)|6/6 (+3.10% to +16.13%)|
|Client hashes · `lmcache_driven`|#79 (line1) vs #75 (line1)|73 / 35 / 0|4/6 (-0.94% to +7.15%)|4/6 (-0.50% to +4.08%)|

## Largest regressions

|Input and mode|A vs B|Callers|Tokens|Largest regression|Change|
|---|---|---:|---:|---|---:|
|Token IDs · `lmcache_driven`|#79 (line1) vs Python|1|256|Lookup p99 [ms ↓]|-91.43%|
|Token IDs · `lmcache_driven`|#79 (line1) vs #75 (line1)|1|256|Lookup p99 [ms ↓]|-127.32%|
|Token IDs · `engine_driven`|#79 (line1) vs Python|4|256|Lookup p50 [ms ↓]|-226.98%|
|Token IDs · `engine_driven`|#79 (line1) vs #75 (line1)|4|1024|Lookup p99 [ms ↓]|-13.50%|
|Client hashes · `lmcache_driven`|#79 (line1) vs Python|1|256|Retrieve + sync p95 [ms ↓]|-9.60%|
|Client hashes · `lmcache_driven`|#79 (line1) vs #75 (line1)|4|256|Retrieve + sync p99 [ms ↓]|-4.42%|

One Ali H200, GPU 1 on ali-h200-24, CPUs 44–51. All arms ran in the same container. Four paired rounds alternated order with fresh servers. Loopback gRPC, TP 1, Qwen3-8B-shaped synthetic BF16 KV, warm full hits. GPU-ready spans lookup through synchronized GPU writes. Complete also includes END_SESSION. Throughput includes intervening resets and checks. P50 and rates use the median of four round scores. P95, p99 and max pool all timed samples per cell. P99 equals max with these sample sizes. Payload rate scales throughput, so the 108 rows per path are correlated. These measurements do not cover inference, misses or fragmented-page performance.

A reserves full hits as native batches. B reuses the matching lookup batch and rolling prefix on retrieve. D delays key materialization for observers. E reuses the consumed prefix for the session-end LRU touch. Inline delivery and client hashes are controls. For the old head with coalescing, see [the original run](../10-native-token/) and [the matched copy experiment](../11-gpu-block-coalescing/).
