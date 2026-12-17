"""Check the schedule and independently recompute summary and paired-round CSVs."""

import csv
import gzip
import json
import math
from collections import defaultdict
from pathlib import Path
from statistics import median

arms = ("python", "base", "e")
modes = {"L": "lmcache_driven", "E": "engine_driven"}


def check(group):
    path = Path("raw") / group
    servers = list(csv.DictReader((path / "servers.csv").open()))
    seq = []
    for rnd in range(4):
        order = ("EL" if rnd % 2 == 0 else "LE") if group == "gate" else "L"
        for arm in arms if rnd % 2 == 0 else arms[::-1]:
            for key in order:
                seq.append((rnd, arm, modes[key], order))
    assert [
        (int(s["round"]), s["variant"], s["protocol"], s["order"]) for s in servers
    ] == seq
    samples = defaultdict(dict)
    count = 0
    with gzip.open(path / "requests.jsonl.gz", "rt") as stream:
        for rec in map(json.loads, stream):
            assert rec["verified"]
            assert rec["phase"] == ("token" if group == "gate" else "hash")
            key = (rec["protocol"], rec["workers"], rec["chunks"] * 256, rec["variant"])
            r = rec["round"]
            assert r not in samples[key]
            samples[key][r] = [times for lane in rec["samples"] for times in lane]
            count += len(samples[key][r])
    assert count == 68 * len(servers)

    def compute(row, arm):
        w, tok = int(row["callers"]), int(row["tokens"])
        runs = samples[row["protocol"], w, tok, arm]
        assert sorted(runs) == [0, 1, 2, 3]
        measured = [runs[int(row["round"])]] if "round" in row else list(runs.values())
        metric = row["metric"]
        if metric in ("Throughput", "Payload rate"):
            rates = [
                1e9 * len(run) / (max(q[3] for q in run) - min(q[0] for q in run))
                for run in measured
            ]
            return median(rates) * (
                1 if metric == "Throughput" else 36 * tok / (256 * 1024)
            )
        name, stat = metric.rsplit(" ", 1)
        i, j = {
            "Lookup": (0, 1),
            "Retrieve + sync": (1, 2),
            "GPU ready": (0, 2),
            "Complete": (0, 3),
        }[name]
        durations = [[x[j] - x[i] for x in run] for run in measured]
        if stat == "p50":
            return median(median(run) for run in durations) / 1e6
        values = sorted(x for run in durations for x in run)
        rank = {"p95": 95, "p99": 99, "max": 100}[stat]
        return values[(len(values) * rank - 1) // 100] / 1e6

    for kind in ("metrics", "rounds"):
        rows = list(csv.DictReader(open(f"{group}-{kind}.csv")))
        keys = {
            (r["protocol"], r["callers"], r["tokens"], r["metric"], r.get("round"))
            for r in rows
        }
        assert (
            len(keys)
            == len(rows)
            == len(servers) // 12 * 108 * (4 if kind == "rounds" else 1)
        )
        for row in rows:
            for arm in arms:
                assert math.isclose(compute(row, arm), float(row[arm]), rel_tol=1e-10)
            for b in arms[:2]:
                pct = (float(row["e"]) / float(row[b]) - 1) * 100
                if row["unit"].endswith("↓"):
                    pct = -pct
                assert math.isclose(pct, float(row[f"e_vs_{b}_pct"]), abs_tol=1e-8)
        print(group, kind, len(rows), "rows verified")
    print(group, len(servers), "servers", count, "reads")


if __name__ == "__main__":
    assert __debug__
    for group in ("gate", "hashes"):
        check(group)
