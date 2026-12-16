"""Audit the generated tables and run timeline from the repository root."""

from pathlib import Path
import csv
import hashlib
import sys
import re
import math

from report import collect, order
from metrics import schema

B = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()
assert __debug__

trials = collect(B.glob("0*-x-step*/raw/*/*/*.json"))
trials.update(collect(B.glob("01-x-step8/archive/*/*/*.json")))
times = list(csv.DictReader((B / "timeline.csv").open()))
assert len(times) == len(list(B.glob("0*-x-step*/raw/*/*/*.json")))
for r in times:
    assert r["end_utc"] >= r["start_utc"]
    assert int(r["run"]) in trials[r["lane"]][r["suite"]]
plan = (B / "scripts/runs.tsv").read_text().splitlines()
assert len(plan) == len(times)
for node in ["0", "1"]:
    expected = [
        (run, lane, suite)
        for _, n, run, lane, suite in map(str.split, plan)
        if n == node
    ]
    actual = sorted(
        (r["start_utc"], r["run"], r["lane"], r["suite"])
        for r in times
        if int(node) == int(r["suite"] in ("workers", "packed"))
    )
    assert expected == [t[1:] for t in actual]

assert len({(r["run"], r["lane"], r["suite"]) for r in times}) == len(times)
if not any(r["lane"] in order[1:] for r in times):
    order = ["x8"]
else:
    assert max(r["end_utc"] for r in times if r["lane"] == "x8") <= min(
        r["start_utc"] for r in times if r["lane"] in order[1:]
    )


def val(v):
    return None if not v else float(v)


for i, c in enumerate(order, 1):
    group = B / f"{i:02d}-x-step{c[1]}"
    trial = trials[c]
    expected = {"public": 3, "workers": 7}
    if c in ["x5", "x6", "x7", "x8"]:
        expected.update(production=3, inline=3)
    if c in ["x7", "x8"]:
        expected.update(packed=3)
    assert set(trial) == set(expected), (c, trial.keys())
    if c == "x8":
        expected.update(public=7, production=7, workers=14, packed=7)
        for g, rs in trial.items():
            assert rs.keys() <= trials["step7"][g].keys()
    for g, n in expected.items():
        assert len(trial[g]) >= n, (c, g, n)
    rows = list(csv.reader((group / "results.csv").open()))
    assert len(rows) == 1 + 11 + sum(len(schema[g]) for g in trial), c
    k = (len(rows[0]) - 5) // 3
    for row in rows[1:]:
        assert len(row) == len(rows[0])
        a = val(row[4])
        d = row[3]
        for j in range(k):
            b = val(row[j + 5])
            ratio, pct = row[5 + k + 2 * j : 7 + k + 2 * j]
            if a is None or b is None or d == "·" or b == 0:
                assert not pct
                continue
            change = (a / b - 1) * 100 * (1 if d == "↑" else -1)
            assert math.isclose(change, float(pct), abs_tol=1e-8)
            if not a:
                continue
            assert ratio.startswith(
                "🟢 +" if change > 0 else "🔴 −" if change < 0 else "⚪"
            ), row
            assert (
                abs(
                    float(ratio.split()[-1].lstrip("+−").rstrip("×"))
                    - max(a / b, b / a)
                )
                <= 0.005001
            )
    for ln in (group / "README.md").read_text().splitlines():
        if ln.startswith("|"):
            assert ln.endswith("|")
    print(c, len(rows) - 1, "rows", k, "comparators")
for path in [*B.glob("*.md"), *B.glob("0*/*.md")]:
    for link in re.findall(r"\]\(([^)#]+)", path.read_text()):
        if "://" not in link:
            assert (path.parent / link).exists(), (path, link)
for path in B.rglob("SHA256SUMS"):
    for line in path.read_text().splitlines():
        sha, file = line.split()
        assert hashlib.sha256((path.parent / file).read_bytes()).hexdigest() == sha
print("all verified", len(times))
