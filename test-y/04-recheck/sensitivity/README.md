# Sensitivity checks · first pass

[Independent repeat](tables.md) · [Per-process worker data](worker-runs.csv) · [Handoff budgets](turns.md)

The first trials had inconsistent StorageManager tails and a slower 16-thread worker p99. These follow-ups never replace gate samples. The single-core control also includes the tuned build. The four manager API operations within each worker cycle are reserve, touch, unsafe read and finish.

## Independent repeat

After the original node 1 jobs completed, [repeat.sh](repeat.sh) ran 14 more worker pairs on the original node 1 CPUs in reverse lane order, interleaving 7 StorageManager pairs on the same CPUs. Unlike the original StorageManager suite on node 0, this second StorageManager suite used node 1. The repeat changed order and placement, so a difference cannot be attributed solely to either factor.

- In this repeat, every StorageManager metric stayed within the 10% limit. The largest loss was 2.94%. The ordered-read result and its clock are visible separately in both tables.
- The 16-thread worker p99 rose from 8.34 to 9.21 ms in the original and from 8.13 to 9.32 ms in the repeat. The p50 stayed near 4.7 ms in each. The distribution of per-process p99s clusters around 5 and 9 ms. A small shift in the number of calls waiting an extra turn can move the percentile between these clusters. We did not find a new lock or a change to the read-turn algorithm in the original refactor.
- [Sampling script](observe.py) records the CPU and reported frequency of the StorageManager process every 100 ms during original trials 303–307. Samples are coarse, not per-batch clock measurements. The CPU policy was performance with dynamic frequencies. This read-only side observation neither adjusts scores nor establishes causality.

## Single-core control

We ran [all 40 StorageManager metrics](single-cpu.md) again with CPU 56 and NUMA node 1 fixed. Each of the six permutations of before, first pass and tuned ran twice, with a new process per trial. [pinned.py](pinned.py) sampled the reported frequency before every tenth overlapping batch, outside the measured calls. The 36 [raw results and clock samples](pinned/) are independent of the 162 gates.

For overlapping storage, finish, cycle and ordered medians, first pass versus before was +0.84%, +0.73%, +1.11% and +0.71%. Tuned versus before was +0.42%, +0.53%, +0.67% and +0.02%. Those initial four losses did not reproduce. Placement, order and dynamic frequency remain plausible contributors. The measurements do not isolate a single cause.

## Isolating the depth-dependent allowance

The manager allows a bounded interval for short follow-up calls while another reader wakes. The interval is the smaller of 0.5 ms and a budget divided by queue length. With 16 waiters a 4.0 ms budget gives 250 µs and 4.4 ms gives 275 µs. Up to eight waiters use the original 0.5 ms cap. No correctness condition, per-operation manager lock or listener ordering is changed.

[turns.py](turns.py) compiles an in-memory copy of the private reader entry method and changes only the numerator in that expression. It reuses the warm manager, original data and two-second worker loop, records counts over 7 ms and rotates the order once per block. [Coarse](turns.data), [fine](fine.data) and [neighboring value](checkturn.data) sweeps each include 4.0 ms. The last also checks 8 threads where the cap is identical. The exploratory sweep is distinct from independent process measurements.

In the fine sweep, 4.4 ms reduced the median 16-thread p99 from 9.392 to 5.447 ms and median count of cycles longer than 7 ms from 115.5 to 26.5. Median p50 rose from 4.756 to 4.992 ms and completed cycles fell from 6,615 to 6,523. The 4.8 ms setting had a noticeably higher p50. The [candidate](../tuned/) uses 4.4 ms and is evaluated again using the unmodified drivers.

## Replay

After the [parent replay](../README.md), from its Linux build root run these commands. Set `study` to the absolute path to this sensitivity directory in the test repository.

```bash
cp "$study"/{repeat.sh,turns.py,turns.sh,run_turns.sh} .
bash repeat.sh
bash run_turns.sh
mkdir -p report/sensitivity/raw
cp -R repeat/evidence/[0-9]* report/sensitivity/raw/
python3 "$study/review.py" "$PWD/report/sensitivity"
python3 "$study/turn_report.py" "$PWD"
```

For optional clock sampling, start `taskset -c 43 python3 "$study/observe.py" > frequency.csv` in the build root from another shell during trial 303, after the evidence timeline exists. Frequency files require a Linux host with cpufreq support.

For the single-core check, run after the [paired build](../tuned/) in the original build root. CPU 56 must expose `scaling_cur_freq` in sysfs.

```bash
cp "$study"/{pinned.sh,pinned.py} .
bash pinned.sh
python3 "$study/pin_report.py" "$PWD"
```
