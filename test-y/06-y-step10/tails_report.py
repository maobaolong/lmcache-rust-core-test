"""Summarize per-operation diagnostics without substituting them for acceptance."""
from pathlib import Path
from statistics import median
import sys
from score import HERE, LABELS, table


def run(root):
    notes = [
        "# Wall and thread CPU times for slow calls",
        "[Independent probe](tails.py) · [Schedule](tails.sh) · [All observations](tails/)",
        "One CPU on node 0, six runs on each revision. Each record contains pattern, iteration, operation, elapsed ns, thread CPU ns, voluntary and involuntary switches, minor faults and GC callback count. Per operation and pattern take the four longest elapsed intervals from each run, including the nearest-rank p99. Report their pooled medians and the number of intervals with at least one observed event. Counters and Python timers add overhead. These times cannot replace the original gates. Thread CPU time includes stalls while scheduled.",
    ]
    out = []
    for mode in ("random","overlapping"):
        for op in ("reserve","storage","finish","ordered"):
            for lane in LABELS:
                slow = []
                all_calls = []
                for i in range(1,7):
                    path = root / "tails" / f"{i}-{lane}.txt"
                    values = [list(map(int,fields[3:])) for fields in map(str.split,path.read_text().splitlines())
                              if fields[0]==mode and fields[2]==op]
                    assert len(values) == 300
                    all_calls.extend(values)
                    slow.extend(sorted(values)[-4:])
                out.append([mode,op,LABELS[lane],f"{median(r[0] for r in all_calls)/1000:.2f}",
                            *[f"{median(r[i] for r in slow)/1000:.2f}" for i in (0,1)],
                            *[str(sum(r[i]>0 for r in slow)) for i in (2,3,4,5)]])
    notes.append(table(["Pattern","Operation","Implementation","All wall (µs)","Slow wall (µs)",
                        "Slow CPU (µs)","Voluntary /24","Involuntary /24","Faults /24","GC /24"],out))
    (root/"tails.md").write_text("\n\n".join(notes).rstrip()+"\n")


if __name__=="__main__":
    run(Path(sys.argv[1]) if len(sys.argv)>1 else HERE)
