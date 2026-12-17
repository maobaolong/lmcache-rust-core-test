# Native token reads · [#79 (line1)](https://github.com/maobaolong/LMCache/pull/79) on [#75 (line1)](https://github.com/maobaolong/LMCache/pull/75)

> **Historical head `7ae8262e4`.** [The new #79 (line1) run](../14-native-token-abde/) uses `12eb53d3a` with C reverted and all three backends on the same #75 copy plan.

> **Updated comparison.** This experiment gave #79 (line1) contiguous block coalescing while Python used the original copy plan. With coalescing enabled for both backends, #79 won 94/108 against Python. See the [matched results](../11-gpu-block-coalescing/combined.md).

[Tracking issue](https://github.com/maobaolong/LMCache/issues/77) · [Final matched controls](gate.md) · [All stages](scorecard.md) · [Every metric](tables.md) · [Reproduce](METHOD.md) · [Functional validation](VALIDATION.md) · [Raw data](raw/) · [GPU Desk](raw/isolation.json)

**Default token IDs, `lmcache_driven` on one Ali H200.** The final interleaved comparison beat Python and #75 on 108/108 reported metrics each. GPU-ready p50 dropped 19.54–40.39% vs Python and 20.25–44.06% vs #75. Throughput rose 19.44–46.80% and 21.63–51.57% respectively. All 24 paired GPU-ready p50 comparisons against Python favored #79. This is the synchronized warm-hit path with actual GPU writes and model-shaped KV data. Inference and production traffic mixes remain unmeasured.

## GPU ready · p50 [ms ↓]

A vs B uses max(A,B)/min(A,B). Green means A wins. Latency savings use (B − A)/B, rate gains use (A − B)/B. Each row covers four paired rounds.

|Callers|Tokens|Python|#75 (line1)|#79 (line1)|#79 (line1) vs Python|#79 (line1) vs #75 (line1)|Wins vs Python|
|---|---|---|---|---|---|---|---|
|1|256|3.506|3.637|2.402|🟢 1.46× (+31.48%)|🟢 1.51× (+33.97%)|4/4|
|1|1024|6.034|6.236|4.592|🟢 1.31× (+23.89%)|🟢 1.36× (+26.35%)|4/4|
|1|4096|16.268|16.414|13.090|🟢 1.24× (+19.54%)|🟢 1.25× (+20.25%)|4/4|
|4|256|7.523|8.073|4.817|🟢 1.56× (+35.97%)|🟢 1.68× (+40.33%)|4/4|
|4|1024|15.262|16.264|9.097|🟢 1.68× (+40.39%)|🟢 1.79× (+44.06%)|4/4|
|4|4096|51.767|52.403|41.300|🟢 1.25× (+20.22%)|🟢 1.27× (+21.19%)|4/4|

## What changed

The #75 Server accepted token IDs but only captured native batches for eligible client hashes. Default subscribers also required read events. The ordinary path hashed on LOOKUP, built Python keys, ran the prefetch controller and resolved keys again on RETRIEVE. The transfer used per-object dispatch. Enabling a Rust DRAM pool alone left this work in place.

|Stage (line1)|Change|Incremental evidence|
|---|---|---|
|[A](first.md)|Atomically reserve full hits and retain a native batch. On misses, leave locks and observers untouched before fallback.|GPU-ready p50 improved 2.28–21.16% vs #75. The smallest win vs Python was just 0.07%.|
|[B](second.md)|Reuse matching server hashes and keys on RETRIEVE without changing the wire payload or marking tokens as client-hashed.|All 30 probe reads reused the batch. Five p50 wins vs A. Single caller, 1,024 tokens had 23.26% worse p99 vs Python.|
|[C](third.md)|**Largest gain.** For contiguous NHD pages, copy one span per chunk per layer and K/V plane, preserving the physical block and plane addresses.|3,360 block IDs became 210 spans in the probe. Retrieve + sync p50 fell 16.86–47.67% vs B. GPU-ready p50 fell 15.46–40.02%. Three lookup metrics still trailed Python.|
|[D](fourth.md)|Count-only loggers use batch counts. Materialize normal key lists for consumers that inspect them.|Lookup p50 improved 1.69–19.64% vs C. First run with 108/108 vs Python. GPU-ready p50 lost up to 5.30% vs C.|
|[E](repeat.md)|Touch the original batch at session end only if the consumed prefix is unchanged and observers allow it.|5/6 Complete p50 wins vs D. Four-caller GPU-ready p50 was 0.27–1.63% slower than D. The touch runs after GPU ready. [Initial run](fifth.md) was disturbed and is excluded from acceptance.|

The stage comparisons use different windows and fresh controls. The percentages cannot be added. The independent [acceptance run](gate.md) uses the final commit and #75 together. Of the 16.414 → 13.090 ms change for 4,096 tokens with one caller, the measured retrieve + sync medians moved from 14.804 to 11.897 ms and lookup from 1.615 to 1.199 ms. These include software costs. The aligned copy gain is specific to tightly packed consecutive pages. Fragmented layouts, padding or a skipped prefix retain the existing copy plan. The native capture is guarded for aligned, single-owner full hits with supported layout, policy and observers. Partial hits and multi-tier requests use the existing planner.

## Controls and limitations

- **Inline `engine_driven`** stays outside native request selection. 61/108 wins vs Python. GPU-ready p50 ranged from −9.64% to +6.82%, and throughput from −8.71% to +5.23%. At four callers and 4,096 tokens its lookup p95 rose from 302.62 to 672.56 ms (+122.25% latency). No inline speedup claim.
- **Client hashes** won 101/108 vs Python and 85/108 vs #75. All six GPU-ready p50 cells improved 19.87–41.21% vs Python, but four callers at 256 tokens saw 15.00% higher GPU-ready p99 and 43.28% higher retrieve + sync p99. Four callers at 1,024 tokens saw 3.55% higher lookup p50. The client-hash controls change observer settings and cannot isolate the cost of hashing. [Client hash rows](hashes.md)
- Four rounds have small tails. P99 equals max, and payload rate scales throughput. These 108 metrics are correlated. Revalidate fragmented destinations, misses, larger concurrency and model TTFT before extrapolating.
- 108 Server instances, 7,344 timed verified reads including all controls and the disturbed group. GPU Desk flagged a short `amperf-detector` process during the initial E stage. The repeat and final token windows were clean. Full windows, coverage and verdicts are in [isolation.json](raw/isolation.json).
