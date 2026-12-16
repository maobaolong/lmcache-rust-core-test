# y-step8 (line1) · bounded reader handoff

[All 162 checks with the inline repeat](confirmation/tables.md) · [Initial 3 inline pairs](tables.md) · [Before tuning](../) · [CPU Server](server.md) · [Where the time goes](profile/tables.md)

## Decision

**PASS with 17 inline pairs.** Against pre-refactor y-step8 (line1), 74 improved and 88 regressed. All 162 remained within 10%. Against Python 154/154 comparable gates improved. Against #59 (line2) 161/162 improved. The initial three-pair inline sample failed. [Full gate](confirmation/tables.md) · [Inline distributions](confirmation/inline.md).

The comparison against the first integrated run is less favorable than the paired comparison. There were 97 wins and 65 losses including six beyond 10%. Random clone-and-finish p99 lost 36.82% against that run. The first pass has only three inline pairs, and the change to the queue does not execute on this serial caller. We cannot attribute this cross-run difference to the patch.

## What changed

[Draft #75](https://github.com/maobaolong/LMCache/pull/75) at [bac1199e7](https://github.com/maobaolong/LMCache/commit/bac1199e7b969ba7e966398c68b2906c000c2d10) adjusts the allowance for short follow-up calls from 4.0 ms to 4.4 ms divided by the waiting reader count. The cap remains 0.5 ms. Only queues deeper than eight see a different budget. This changes neither the public L1 interface nor the per-operation lock, lease ownership, policy callbacks or CLI defaults. [Patch](handoff.patch) · [Budget sweep](../sensitivity/turns.md) · [Linux CPU tests and skips](test8.txt).

In the 14 matched worker pairs, 16-thread p99 fell from 9.143 to 5.382 ms against pre-refactor y-step8 (line1). The cost was a 5.28% slower p50 and 1.04% fewer completed cycles per two-second sample. The worker suite is diagnostic. The shorter tail cannot explain changes in single-threaded StorageManager or Server results.

## Design

The [first sweep](../README.md) defines workload, host, pinned versions, limits and ratios. **Before (line1)** is a new paired measurement of pre-refactor 25548267a. **First pass (line1)** is the previous measurement of 658793669, before the handoff patch. This latter comparison is across runs. Python and #59 (line2) use all the controls from the first sweep on this host. They are shared, so their sample count is unchanged. Python has no matching statistic for the eight ordered-view rows. Server comparisons use the Python pool in the same checkout as the tested Server. The older manager controls do not implement the same standard Server configuration.

The [initial schedule](../plan.tsv) completed seven pairs for public, StorageManager and packed, three for inline and fourteen for workers. The [confirmation](confirmation/) adds fourteen complete inline pairs. It preserves all three original pairs. Both decisions use the same script and limits. Only the number of inline pairs changes.

## Regressions to track

- Read, write, successful write throughput and batch latency improved 0.45%, 0.91%, 0.87% and 0.07% against pre-refactor. Compared with the first pass they changed −0.80%, −1.17%, −1.16% and +0.68%. The budget only affects deep read queues.
- [16-thread disjoint writes](diagnostics.md) were 8.93% slower against pre-refactor and 12.59% slower against the first pass. In four of seven tuned two-second windows the driver recorded 271–284 ms of generation-2 GC. All four were slower than the other three. The paired pre-refactor lane recorded a collection in one of seven windows. The median of total measured GC per public job was 0.811 s against 0.581 s, a 39.45% loss. These are associations. GC was never disabled and no time was subtracted.
- [Eight-thread worker p50](diagnostics.md) rose from 0.315 ms in the first pass to 3.011 ms after tuning (−857.22%). Pre-refactor also moved from 0.319 to 2.757 ms. Fast turns near 0.3 ms and queued turns near 4 ms can exchange places at the median. The paired loss is 9.21%. The eight-thread allowance is unchanged. Eight-thread p99 was 4.318 ms against the paired 4.323 ms. At 16 threads voluntary switches still numbered 12,698 versus Python's 2,474 in the same fixed-duration test. Total cycles were 6,600.5 versus 509, so switch counts per second alone do not measure work per switch.
- #59 (line2) still wins the single-thread overlapping read rate by 2.55%. All measured gains are workload-specific.

## Standard Server

The matched [uninstrumented CPU loopback run](server.md) used 2,970 full-hit reads. With all tested options on, p50 improved by 4.99%, 24.76% and 32.65% against Python at 4, 128 and 512 chunks. Complete read p99 improved 4.79%, 21.64% and 12.42%. At four chunks lookup p99 regressed 1.23%, while choosing just Rust L1 (line1) regressed 15.35% on lookup and 10.31% on the complete read. The first run also lost on the four-chunk complete read. Small-request gains are inconsistent. At 512 chunks lookup p99 regressed 15.85% compared with the earlier integrated run, and complete p99 remained 97.34 ms. The [previous Server results](../../03-server/) remain available.

[Another 2,970 reads](profile/) recorded disjoint elapsed time. For four chunks, client, RPC and dispatch outside handlers occupied 69.72% of mean time. Actual L1 calls cost 79.4 µs versus 66.0 µs in Python. For 512 chunks the same calls fell from 2.861 to 0.628 ms, or 4.55× faster. They account for 2.98% of the tuned 21.077 ms mean. GC overlap took 27.62%, client and dispatch outside handlers 23.19%, client decode 15.97% and hashing, session and keys 11.96%. At 128 chunks GC overlap was higher for Full (line1) than for Rust L1 (line1), and the traced mean was 22.44% worse despite a better uninstrumented p50. Never add the GC or stage averages to the p50.

At 512 chunks, 21 of 330 reads overlapped more than 10 ms of GC, 18 on the Server. The median within those 21 was 97.37 ms against 15.82 ms for the rest. Reducing temporary objects, batching frame decoding and saving round trips on immediate hits have more headroom here than another L1-only optimization. The [separate probes](../profile/) describe measured trade-offs. No global GC change was applied.

## Replay

Run from this directory with Python 3.12 to re-score the archived data. A failed gate returns 1 after writing the tables. Run each command separately and inspect any nonzero result.

```bash
python3 rescore.py
python3 confirmation/confirm.py
python3 confirmation/detail.py
python3 diagnostics.py
python3 server.py
python3 ../profile/report_server.py profile balanced.jsonl
```

For new measurements, first follow the [primary build](../README.md) and [Server replay](../profile/README.md) using the same fresh directory. The following commands start from this directory in the test repository. Keep the build directory outside any Git checkout. The paired script applies the sole Python change to a copy of the integrated build. The Rust binaries are unchanged. Compare the generated tables after each score, including any failure. Run the confirmation after the primary pairs.

```bash
study="$PWD"
cd "$HOME/lmcache-y-recheck"
cp "$study"/{paired.sh,verify.sh,handoff.patch,trace.sh} .
cp "$study"/confirmation/{more.sh,batches.py,batches.sh} .
cp "$study"/../../03-server/stage.sh .
bash paired.sh
python3 "$study/rescore.py" evidence tuned/evidence report/tuned
python3 "$study/diagnostics.py" report/tuned
bash more.sh
python3 "$study/confirmation/confirm.py" report/tuned/confirmation more/evidence
bash batches.sh
python3 "$study/confirmation/detail.py" "$PWD"
bash verify.sh
bash trace.sh
mkdir -p report/profile
cp measurements/balanced.jsonl report/profile/
cp tuned/baseline/balanced.jsonl report/tuned/
python3 "$study/server.py" report/tuned
python3 "$study/../profile/report_server.py" tuned/profile tuned/baseline/balanced.jsonl
```

The original execution overlapped work on different CPU sets. The replay above runs studies sequentially so each can be examined independently. Timestamps in the evidence files show the measured order.
