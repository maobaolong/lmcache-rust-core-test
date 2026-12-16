# Standard Server · CPU read breakdown after handoff tuning

[All stages and latency tables](tables.md) · [Instrumented samples](trace.jsonl) · [Uninstrumented samples](../balanced.jsonl) · [Detailed method](../../profile/) · [Replay](../)

The [tuned build](../) repeats the two main Server runs with identical payload checks, six configuration orders, warmups, CPU affinity and asyncio hooks. Each includes 2,970 full-hit reads on CPU loopback. The client and Server share the host monotonic clock. The seven timestamps per request in the traced run delimit lookup, wait, prepare, decode, commit and end session. Each functional table partitions the mean elapsed time. The RPC table partitions the same time by client operation. Do not add the two.

The [client and GC experiments](../../profile/tables.md) are independent probes on the first integrated revision. No alternative GC policy, blocking client or experimental decoder was enabled for the tuned build. One request is in flight, so these reads cannot isolate the effect of a queue with more than eight readers.
