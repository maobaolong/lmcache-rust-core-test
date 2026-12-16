# Exploratory overlap probe

A short ABBA run on CPUs 56–71 with local memory, 64,000 objects, 1.5 seconds per point. [Output](results.txt) lists variant, pattern, threads, M key-ops/s, committed keys/s and gen-2 GC seconds. This only motivated a full test. It does not contribute to any gate or rate in the reports.

The [candidate patch](candidate.patch) tested caching the distinct write order on the initial y-step7 (line1). The final implementation uses named fields on the batch cache entry and records the order during the existing writer snapshot check. To repeat after preparing the replay work directory, install GNU patch and copy the three files into that directory from this folder.

```bash
cp test-y/diagnostic/{candidate.patch,probe.py,run.sh} ../y-replay/
(cd ../y-replay && bash run.sh)
```

## Packed view investigation

The separate diagnostics used CPUs 44–51 with local memory. [views.sh](views.sh) compares the experimental tuple cache with the updated y-step7 and x-step8, using 300 samples of the same packed driver. Each file named `*-views*.json` contains one run. [gc_probe.py](gc_probe.py) adds timestamps for the six boundaries of each packed cycle and callbacks for the three GC generations. Recording events itself affects GC and timing. [explain.py](explain.py) reads the two JSONL traces. A callback does not explain every slow sample.

To replay from the repository root after the short probe above, run

```bash
cp test-y/diagnostic/{views.sh,gc_probe.py,trace.sh,explain.py} ../y-replay/
(cd ../y-replay && bash views.sh && bash trace.sh && cd evidence && ../venv/bin/python ../explain.py)
```

To analyze the saved traces, run `(cd test-y/diagnostic && python3.12 explain.py)`.
