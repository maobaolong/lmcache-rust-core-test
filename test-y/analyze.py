"""Analyze both endpoints against independent builds of the same x-step8 commit."""

import argparse
import csv
import sys
from pathlib import Path
from statistics import median
from gather import BASE, FOLDERS, LANES, ROUNDS

sys.path.insert(0, str(BASE.parent / "scripts"))
from report import (
    collect,
    compare,
    display,
    groups,
    iscore,
    names,
    pct,
    schema,
    sections,
    summarize,
    table,
    val,
)

names.update(
    y7="Initial y-step7 (line1)",
    y7w="y-step7 (line1)",
    y8w="y-step8 (line1)",
    archive="Archived x-step8 (line1)",
)
GMS = ["Read", "Write", "Successful writes", "Batch latency"]
GATED = ["public", "production", "inline", "packed"]
CONTROLS = ["python", "line2", "line1"]
RULES = """A is the candidate and B is the named reference. For ↑, 🟢 +A/B and 🔴 −B/A.
For ↓, 🟢 +B/A and 🔴 −A/B. Positive percentages favor A and use B as the denominator.
⚪ marks equality, · a descriptive field and — a missing or undefined comparison.
The values are medians of run statistics. Geometric means use those medians.
Each x-step8 (line1) baseline is measured in the same pairs as its candidate.
The archived run and cross-round comparisons are context only."""


def load(root, stage, partial=False):
    c = LANES[stage]
    data = collect((root / FOLDERS[0]).glob("raw/*/*/*.json"))
    paired = collect((root / FOLDERS[stage]).glob("raw/*/*/*.json"))
    if not partial:
        assert set(data) == set(CONTROLS) and set(paired) == {c, "x8"}
        for lane, record in data.items():
            assert set(record) == set(sections)
            for g, trials in record.items():
                assert set(trials) == set(range(1, 8 if g == "workers" else 4))
    if c not in paired or "x8" not in paired:
        return {}, {}
    for g in sections:
        left, right = [set(paired[v].get(g, {})) for v in (c, "x8")]
        start = (stage) * 100 + 1
        if not partial:
            assert left == right == set(range(start, start + len(left))), (
                g,
                left,
                right,
            )
            assert len(left) >= {"workers": 14, "inline": 3}.get(g, 7)
        for v in (c, "x8"):
            if left & right:
                paired[v][g] = {i: paired[v][g][i] for i in sorted(left & right)}
            else:
                paired[v].pop(g, None)
    data.update(paired)
    if stage > 1:
        previous = LANES[stage - 1]
        data[previous] = collect(
            (root / FOLDERS[stage - 1]).glob(f"raw/*/{previous}/*.json")
        )[previous]
    data["archive"] = collect((BASE.parent / "01-x-step8").glob("raw/*/x8/*.json"))[
        "x8"
    ]
    return data, {v: summarize(record) for v, record in data.items()}


def scores(s, c, ref, g, core=True):
    out = {}
    for m, a in s[c].get(g, {}).items():
        if g == "public" and core and not iscore(m):
            continue
        d = schema[g][m][1]
        p = pct(a, s[ref].get(g, {}).get(m), d)
        if p is not None:
            out[m] = p
    return out


def result(s, c, partial=False):
    lines = []
    wins = scores(s, c, "python", "public")
    n = sum(x > 0 for x in wins.values())
    ok = n == 58
    lines.append(f"{n}/{len(wins)} core ObjectKey wins vs Python")
    vals = scores(s, c, "x8", "summary")
    for k in GMS:
        if k in vals:
            lines.append(f"{k} {vals[k]:+.2f}%")
    ok &= all(vals.get(k, -100) >= -3 for k in GMS)
    total = 0
    for g in GATED:
        rows = scores(s, c, "x8", g)
        total += len(rows)
        if rows:
            worst = min(rows, key=rows.get)
            loss = {k: round(v, 3) for k, v in rows.items() if v < -10}
            lines.append(
                f"{g} {len(loss)}/{len(rows)} below −10%, lowest {worst} {rows[worst]:+.2f}%"
            )
            ok &= not loss
            if loss:
                print(g, loss)
    if not partial:
        assert len(wins) == 58 and total == 162
    print(c, "provisional" if partial else "PASS" if ok else "FAIL", *lines, sep=" | ")
    return ok, lines


def comparison(s, c, refs, g):
    rows = []
    for m, (_, d) in schema[g].items():
        a = s[c][g][m]
        bs = [s[v][g].get(m) for v in refs]
        rows.append(
            [display(g, m), val(a), *map(val, bs), *[compare(a, b, d) for b in bs]]
        )
    return table(
        [
            "Metric",
            names[c] + " A",
            *[names[v] for v in refs],
            *[names[c] + " vs " + names[v] for v in refs],
        ],
        rows,
    )


def overview(s, c, refs):
    rows = []
    for ref in refs:
        for g in [*GATED, "workers", "diagnostics"]:
            src = "public" if g == "diagnostics" else g
            changes = scores(s, c, ref, src, core=g != "diagnostics")
            if g == "diagnostics":
                changes = {k: x for k, x in changes.items() if not iscore(k)}
            worst = min(changes, key=changes.get)
            values = list(changes.values())
            rows.append(
                [
                    names[ref],
                    groups.get(g, "Other ObjectKey"),
                    str(len(values)),
                    str(sum(x > 0 for x in values)),
                    str(values.count(0)),
                    str(sum(x < 0 for x in values)),
                    str(sum(x < -10 for x in values)),
                    f"{worst} ({changes[worst]:+.2f}%)",
                ]
            )
    return table(
        [
            "B",
            "Suite",
            "Compared",
            "A wins",
            "Equal",
            "A losses",
            "Below −10%",
            "Lowest change",
        ],
        rows,
    )


def write(root, stage):
    data, s = load(root, stage)
    c = LANES[stage]
    ok, lines = result(s, c)
    refs = ["x8", *([LANES[stage - 1]] if stage > 1 else []), *CONTROLS, "archive"]
    path = root / FOLDERS[stage]
    content = [
        f"# Round {ROUNDS[stage]} · {names[c]}\n",
        "**"
        + ("PASS" if ok else "FAIL")
        + "** for paired x-step8 (line1) and Python acceptance.\n",
        "\n".join("- " + k for k in lines) + "\n",
        "[Protocol](../METHOD.md) · [Exact values](comparisons.csv) · [Run statistics](runs.csv) · [Paired changes](pairs.csv) · [Raw data](raw/) · [Shared controls](../controls/raw/)\n",
        RULES + "\n",
        "## All changes by reference\n",
        overview(s, c, refs),
        "## Measurements\n",
        table(
            ["Lane", *[groups[g] for g in sections]],
            [
                [names[lane], *[str(len(data[lane][g])) for g in sections]]
                for lane in [c, *refs]
            ],
        ),
    ]
    with (
        (path / "runs.csv").open("w") as f,
        (path / "comparisons.csv").open("w") as h,
        (path / "pairs.csv").open("w") as k,
    ):
        raw, comp, pair = [csv.writer(z, lineterminator="\n") for z in (f, h, k)]
        raw.writerow(["lane", "run", "suite", "metric", "unit", "direction", "value"])
        comp.writerow(
            [
                "A",
                "B",
                "suite",
                "metric",
                "unit",
                "direction",
                "A_value",
                "B_value",
                "signed_factor",
                "improvement_pct",
            ]
        )
        pair.writerow(
            [
                "A",
                "B",
                "suite",
                "metric",
                "run",
                "A_value",
                "B_value",
                "improvement_pct",
                "median_pair_pct",
            ]
        )
        for lane in [c, *refs]:
            for g in sections:
                for r, t in sorted(data[lane][g].items()):
                    for m, (u, d) in schema[g].items():
                        if m in t:
                            raw.writerow([lane, r, g, m, u, d, t[m]])
        for g in ["summary", *sections]:
            content.extend([f"## {groups[g]}\n", comparison(s, c, refs, g)])
            for m, (u, d) in schema[g].items():
                a = s[c][g][m]
                for ref in refs:
                    b = s[ref][g].get(m)
                    p = pct(a, b, d)
                    factor = None
                    if p is not None and a:
                        factor = (
                            1
                            if a == b
                            else max(a, b) / min(a, b) * (1 if p > 0 else -1)
                        )
                    comp.writerow([c, ref, g, m, u, d, a, b, factor, p])
                if g == "summary" or d == "·":
                    continue
                samples = []
                for r, t in data[c][g].items():
                    b = data["x8"][g][r][m]
                    samples.append([c, "x8", g, m, r, t[m], b, pct(t[m], b, d)])
                vals = [row[-1] for row in samples if row[-1] is not None]
                for row in samples:
                    pair.writerow([*row, median(vals) if vals else None])
    (path / "README.md").write_text("\n".join(content))
    return ok


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("root", type=Path, nargs="?", default=BASE)
    parser.add_argument("--partial", action="store_true")
    parser.add_argument("--stage", type=int, choices=[1, 2, 3])
    args = parser.parse_args()
    if not __debug__:
        raise SystemExit("Enable Python assertions")
    passes = []
    for stage in [args.stage] if args.stage else [1, 2, 3]:
        if args.partial:
            data, s = load(args.root, stage, True)
            if s:
                print({g: len(r) for g, r in data[LANES[stage]].items()})
                result(s, LANES[stage], True)
        else:
            passed = write(args.root, stage)
            if stage != 1:
                passes.append(passed)
    if not all(passes):
        raise SystemExit(1)
