"""Score shared, interleaved manager blocks using the original 162-metric rules."""

from pathlib import Path
import sys
import csv
import contextlib
import io

HERE = Path(__file__).resolve().parent
ORIGINAL = HERE.parent / "04-recheck"
sys.path.insert(0, str(ORIGINAL))
import check
from report import compare, table

LABELS = {
    "y8": "y-step8 (line1)",
    "decode": "Batch decode (line1)",
    "keys": "Lookup reuse (line1)",
    "frames": "Batch export (line1)",
}
check.names.update(LABELS)
COUNT = {"public": 7, "production": 7, "inline": 17, "packed": 7, "workers": 14}


def load(source, partial=False, counts=COUNT, first=301, lanes=LABELS):
    expected = {
        (str(i + first), k, s)
        for s, n in counts.items()
        for i in range(n)
        for k in lanes
    }
    started, finished = set(), set()
    for row in (source / "timeline").read_text().splitlines():
        stamp, ix, lane, suite, op, *loadavg = row.split()
        point = ix, lane, suite
        assert point in expected and len(loadavg) == 3
        if op == "start":
            assert point not in started
            started.add(point)
        else:
            assert op == "done" and point in started and point not in finished
            finished.add(point)
    if not partial:
        assert finished == started == expected, expected - finished
        assert {
            p.relative_to(source).with_suffix("").parts
            for p in source.glob("*/*/*.json")
        } == expected
    return check.collect(source / i / l / (s + ".json") for i, l, s in finished)


def inspect(data):
    for lane in list(LABELS)[1:]:
        for suite in COUNT:
            ids = (
                data.get(lane, {}).get(suite, {}).keys()
                & data["y8"].get(suite, {}).keys()
            )
            if not ids:
                continue
            s = {
                k: check.summarize({suite: {i: data[k][suite][i] for i in ids}})
                for k in (lane, "y8")
            }
            v = check.scores(s, lane, "y8", suite)
            print(lane, suite, len(ids), min(v, key=v.get), round(min(v.values()), 2))
            if suite == "public":
                summary = check.scores(s, lane, "y8", "summary")
                print("GMs", *[round(summary[k], 2) for k in check.GMS])


def score(folder, extra=False):
    raw = folder / "raw"
    d = load(raw)
    if extra:
        more = load(folder / "extra-packed", counts={"packed": 14}, first=308)
        for l in LABELS:
            d[l]["packed"].update(more[l]["packed"])
        folder = folder / "extended"
        folder.mkdir(exist_ok=True)
        (folder / "README.md").write_text(
            "# Follow-up · all 21 packed trials\n\n[Decision](gates.md) · [Original seven](../gates.md) · [Protocol](../README.md) · [Additional raw data](../extra-packed/)\n\nFourteen more balanced rounds were specified after one of the intermediate packed medians crossed the limit. The 114 other checks retain the original samples.\n"
        )
    controls = check.collect(
        p
        for p in (ORIGINAL / "raw").glob("*/*/*.json")
        if p.parent.name in {"python", "line2"}
    )
    for c in ("python", "line2"):
        for g in COUNT:
            assert len(controls[c][g]) == (7 if g == "workers" else 3)
    refs = ["old", "python", "line2"]
    check.names.update(old=LABELS["y8"])
    rows = []
    for lane in list(LABELS)[1:]:
        sub = folder / lane
        sub.mkdir(parents=True, exist_ok=True)
        check.names["new"] = LABELS[lane]
        check.REFS[:] = refs
        inputs = {"new": d[lane], "old": d["y8"], **controls}
        if len(refs) > 3:
            inputs[refs[1]] = d[refs[1]]
        passed = True
        with contextlib.redirect_stdout(io.StringIO()):
            try:
                check.results(inputs, sub)
            except SystemExit as err:
                if err.code != 1:
                    raise
                passed = False
        note = sub / "tables.md"
        s = (
            note.read_text()
            .replace("# y-step8 (line1)", "# " + LABELS[lane], 1)
            .replace("pre-refactor y-step8 (line1)", "y-step8 (line1) at bac1199e7")
            .replace("Suite vs before (line1)", "Suite vs y-step8 (line1)")
            .replace(
                "[Method](README.md) · [Raw data](raw/)",
                "[Method](../README.md) · [Raw data](../raw/) · [Earlier Python and line2 controls](../../04-recheck/raw/)",
            )
            .replace("[Timeline](timeline.csv)", "[Timeline](../raw/timeline)")
        )
        if extra:
            s = (
                s.replace(
                    "(../raw/)",
                    "(../../raw/) · [14 additional packed rounds](../../extra-packed/)",
                )
                .replace("(../../04-recheck/", "(../../../04-recheck/")
                .replace(
                    "(../raw/timeline)",
                    "(../../raw/timeline) · [Added timeline](../../extra-packed/timeline)",
                )
            )
            s = s.replace(
                "# " + LABELS[lane], "# " + LABELS[lane] + " · 21 packed rounds", 1
            )
        note.write_text(s)
        with (sub / "comparisons.csv").open() as f:
            metrics = list(csv.DictReader(f))
        gates = [r for r in metrics if int(r["gated"])]
        assert len(gates) == 162
        agg = {r["metric"]: r for r in metrics if r["suite"] == "summary"}
        pcts = [float(r["vs_old_pct"]) for r in gates]
        python = [float(r["vs_python_pct"]) for r in gates if r["vs_python_pct"]]
        assert len(python) == 154
        assert passed == (
            min(pcts) >= -10
            and min(float(agg[k]["vs_old_pct"]) for k in check.GMS) >= -3
            and all(
                float(r["vs_python_pct"]) > 0 for r in gates if r["suite"] == "public"
            )
        )
        rows.append(
            [
                f"[{LABELS[lane]}]({lane}/tables.md)",
                "PASS" if passed else "FAIL",
                str(sum(v > 0 for v in pcts)),
                str(sum(v < 0 for v in pcts)),
                str(sum(v < -10 for v in pcts)),
                f"{min(pcts):+.2f}%",
                *(
                    compare(
                        float(agg[k]["new"]), float(agg[k]["old"]), agg[k]["direction"]
                    )
                    for k in check.GMS
                ),
                str(sum(v > 0 for v in python)) + "/154",
                str(sum(float(r["vs_line2_pct"]) > 0 for r in gates)) + "/162",
            ]
        )
        refs = ["old", lane, "python", "line2"]
    summary = table(
        [
            "A vs y-step8 (line1)",
            "Gate",
            "Wins",
            "Losses",
            "Below −10%",
            "Worst",
            "Read ↑",
            "Write ↑",
            "Successful writes ↑",
            "Batch latency ↓",
            "Wins vs earlier Python",
            "Wins vs earlier #59 (line2)",
        ],
        rows,
    )
    (folder / "gates.md").write_text(
        "# L1 acceptance\n\n[Method and sources](README.md)\n\n" + summary
    )
    print(summary)
    return rows[-1][1] == "PASS"


if __name__ == "__main__":
    folder = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE
    if "--partial" in sys.argv:
        inspect(load(folder, True))
    else:
        ok = score(folder)
        final = score(folder, True)
        if not ok or not final:
            raise SystemExit(1)
