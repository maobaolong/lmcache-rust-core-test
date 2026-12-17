"""Keep every production trial, including rejected runs and clock observations."""
import csv
from pathlib import Path
from statistics import median
import sys

from score import LABELS, HERE, check, compare, load, table
from report import display, val


def run(root):
    first = load(root / "raw")
    repeat = load(root / "extra-production", counts={"production": 14}, first=308)
    balanced = load(root / "balanced" / "evidence", counts={"production": 24}, first=322)
    rows = []
    data = {}
    for lane in LABELS:
        series = first[lane]["production"] | repeat[lane]["production"] | balanced[lane]["production"]
        assert len(series) == 45
        data[lane] = series
        for i, stats in sorted(series.items()):
            info = {"trial": i, "build": lane}
            if i >= 322:
                file = root / "balanced" / "clocks" / f"{i}-{lane}.csv"
                with file.open() as stream:
                    probes = list(csv.DictReader(stream))
                assert len(probes) > 10
                # The last second is approximate and includes process teardown.
                cpus = [int(m["cpu"]) for m in probes]
                mhz = [int(m["scaling_khz"]) / 1000 for m in probes]
                assert set(cpus) <= set(range(8,40))
                info.update(
                    samples=len(cpus),
                    changes=sum(a != b for a, b in zip(cpus, cpus[1:])),
                    last_cpu=cpus[-1],
                    mhz=median(mhz),
                    last_40_mhz=median(mhz[-40:]),
                )
            rows.append(info | stats)
    with (root / "placement.csv").open("w") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[-1]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    notes = [
        "# StorageManager · schedule sensitivity",
        "[All trials and CPU samples](placement.csv) · [Observer records](balanced/clocks/) · [Fixed CPU 44](pinned.md) · [Protocol](METHOD.md)",
        "The initial and expanded gates use the same per-process statistics. Each comparison below uses medians over all trials in its stated range. Overlapping sets are alternative summaries. No clock adjustment is applied. The first 21 trials did not record placement. The final 24 used the same CPU mask and an external observer. An observed change of CPU requires a different last CPU at two polls. It may miss intervening migrations.",
    ]
    summary = []
    for lane, name in LABELS.items():
        records = [r for r in rows if r["build"] == lane and "mhz" in r]
        summary.append([name, str(len(records)), str(sum(r["changes"] > 0 for r in records)),
                        val(median(r["changes"] for r in records)),
                        val(median(r["mhz"] for r in records)),
                        val(median(r["last_40_mhz"] for r in records))])
    notes.append(table(["Build", "Runs", "Changed CPU", "Median changes", "Median MHz", "Median MHz in last 40 samples"], summary))
    for title, lo, hi in [
        ("Original 7",301,307), ("Additional 14",308,321),
        ("First 21",301,321), ("Balanced 24",322,345), ("All 45",301,345)
    ]:
        comparisons = []
        for key in check.schema["production"]:
            vals = [median(series[i][key] for i in range(lo, hi+1)) for series in data.values()]
            comparisons.append([display("production",key), *map(val,vals),
                                compare(vals[1],vals[0],"↓"),compare(vals[2],vals[0],"↓"),
                                compare(vals[2],vals[1],"↓")])
        y,b,n = LABELS.values()
        notes += ["## " + title, table(["Metric",y,b,n,f"{b} vs {y}",f"{n} vs {y}",f"{n} vs {b}"],comparisons)]
    (root / "placement.md").write_text("\n\n".join(notes).rstrip()+"\n")


if __name__ == "__main__":
    run(Path(sys.argv[1]) if len(sys.argv)>1 else HERE)
