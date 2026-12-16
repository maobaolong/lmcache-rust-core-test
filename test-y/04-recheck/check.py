"""Score every run with the original gates, including every tail statistic."""

import csv
import sys
from pathlib import Path
import shutil

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from analyze import (
    GATED,
    GMS,
    groups,
    collect,
    summarize,
    scores,
    overview,
    comparison,
    names,
    sections,
    schema,
    iscore,
    table,
    pct,
)

names.update(new="y-step8 after (line1)", old="y-step8 before (line1)")
REFS = ["old", "python", "line2"]


def jobs(source, out, partial):
    plan = HERE.joinpath("plan.tsv").read_text().splitlines()
    expected = {
        (run, lane, kind) for _, _, run, lane, kind in (r.split() for r in plan)
    }
    assert len(expected) == len(plan)
    complete = set()
    started = set()
    rows = []
    for line in (source / "timeline").read_text().splitlines():
        stamp, run, lane, kind, op, *load = line.split()
        assert len(load) == 3
        k = run, lane, kind
        if k not in expected:
            continue
        if op == "start":
            assert k not in started, k
            started.add(k)
        else:
            assert op == "done" and k in started and k not in complete, line
            complete.add(k)
        rows.append([stamp, *k, op, *load])
    if not partial:
        assert complete == expected, expected - complete
        assert {
            tuple(p.with_suffix("").relative_to(source).parts)
            for p in source.glob("*/*/*.json")
        } == expected
        out.mkdir(exist_ok=True, parents=True)
        with (out / "timeline.csv").open("w") as f:
            writer = csv.writer(f, lineterminator="\n")
            writer.writerow("UTC run lane suite event load1 load5 load15".split())
            writer.writerows(rows)
        for run, lane, suite in complete:
            target = out / "raw" / run / lane
            target.mkdir(exist_ok=True, parents=True)
            for file in (suite + ".json", "SHA256SUMS"):
                shutil.copyfile(source / run / lane / file, target / file)
        for file in ("machine.txt", "installed.txt"):
            shutil.copyfile(source / file, out / file)
    return collect(
        source / run / lane / (kind + ".json") for run, lane, kind in complete
    )


def results(d, out=None, partial=False):
    s = {lane: summarize(record) for lane, record in d.items()}
    if partial:
        print(
            {lane: {g: len(t) for g, t in record.items()} for lane, record in d.items()}
        )
        if not all(k in d for k in ["new", "old"]):
            return
        for g in GATED + ["workers"]:
            ids = d["new"].get(g, {}).keys() & d["old"].get(g, {}).keys()
            if not ids:
                continue
            for lane in ("new", "old"):
                s[lane].update(summarize({g: {k: d[lane][g][k] for k in sorted(ids)}}))
            v = scores(s, "new", "old", g)
            print(
                g,
                len(ids),
                "pairs",
                len(v),
                "metrics",
                sorted((round(x, 2), k) for k, x in v.items())[:4],
            )
        if "summary" in s["new"] and "summary" in s["old"]:
            print(
                {k: round(x, 2) for k, x in scores(s, "new", "old", "summary").items()}
            )
        return
    assert set(s) == {"new", *REFS}
    for lane in d:
        assert set(d[lane]) == set(sections)
        for g, trials in d[lane].items():
            if lane in {"new", "old"}:
                assert set(trials) == set(d["old"][g])
    wins = scores(s, "new", "python", "public")
    assert len(wins) == 58
    checks = [sum(x > 0 for x in wins.values()) == 58]
    summary = scores(s, "new", "old", "summary")
    checks.append(min(summary[g] for g in GMS) >= -3)
    facts = []
    for g, count in zip(GATED, [58, 40, 16, 48], strict=True):
        v = scores(s, "new", "old", g)
        assert len(v) == count
        checks.append(min(v.values()) >= -10)
        worst = min(v, key=v.get)
        facts.append(
            [
                groups[g],
                str(count),
                str(sum(x > 0 for x in v.values())),
                str(sum(x < 0 for x in v.values())),
                str(sum(x < -10 for x in v.values())),
                f"{worst} ({v[worst]:+.2f}%)",
            ]
        )
    report = [
        f"# y-step8 (line1) · {'PASS' if all(checks) else 'FAIL'}",
        f"{sum(x > 0 for x in wins.values())}/58 ObjectKey wins vs Python. Changes against pre-refactor y-step8 (line1) on the four aggregate gates follow.",
        ", ".join(f"{k} {summary[k]:+.2f}%" for k in GMS),
        table(
            [
                "Suite vs before (line1)",
                "Gated",
                "Wins",
                "Losses",
                "Below −10%",
                "Lowest change",
            ],
            facts,
        ),
        "[Method](README.md) · [Raw data](raw/) · [Full precision](comparisons.csv) · [Trial pairs](pairs.csv) · [Timeline](timeline.csv)",
        f"A is {names['new']}. For higher-is-better metrics 🟢 +A/B× or 🔴 −B/A×. For lower-is-better metrics 🟢 +B/A× or 🔴 −A/B×. Percent changes use B as denominator and positive favors A. A dash indicates no equivalent, no direction or an undefined ratio. The 162 gates cover 58 ObjectKey, 40 StorageManager, 16 inline and 48 packed metrics. Other counts, memory, GC and worker data are diagnostic.",
        "## All changes",
        overview(s, "new", REFS),
    ]
    with (out / "comparisons.csv").open("w") as f, (out / "pairs.csv").open("w") as p:
        writer = csv.writer(f, lineterminator="\n")
        pairs = csv.writer(p, lineterminator="\n")
        writer.writerow(
            [
                "suite",
                "metric",
                "unit",
                "direction",
                "gated",
                "new",
                *REFS,
                *[f"vs_{r}_pct" for r in REFS],
            ]
        )
        pairs.writerow(["trial", "suite", "metric", "new", "old", "pct"])
        for g in ["summary", *sections]:
            report += ["## " + groups[g], comparison(s, "new", REFS, g)]
            for k, (unit, dr) in schema[g].items():
                gated = (g == "public" and iscore(k)) or g in GATED[1:]
                v = s["new"][g][k]
                bs = [s[lane][g].get(k) for lane in REFS]
                writer.writerow(
                    [g, k, unit, dr, int(gated), v, *bs, *[pct(v, b, dr) for b in bs]]
                )
                if g == "summary":
                    continue
                for t in sorted(d["new"][g]):
                    x = d["new"][g][t][k]
                    y = d["old"][g][t][k]
                    pairs.writerow([t, g, k, x, y, pct(x, y, dr)])
    (out / "tables.md").write_text("\n\n".join(x.strip() for x in report) + "\n")
    print(*report[:4], sep="\n")
    if not all(checks):
        raise SystemExit(1)


if __name__ == "__main__":
    partial = "--partial" in sys.argv
    if len(sys.argv) == 1:
        results(collect((HERE / "raw").glob("*/*/*.json")), HERE)
    else:
        path = Path(sys.argv[2])
        results(jobs(Path(sys.argv[1]), path, partial), path, partial)
