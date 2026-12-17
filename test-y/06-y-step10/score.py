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
    "y9": "y-step9 (line1)",
    "batch": "Native batches (line1)",
    "native": "Rust Session (line1)",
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
                & data["y9"].get(suite, {}).keys()
            )
            if not ids:
                continue
            s = {
                k: check.summarize({suite: {i: data[k][suite][i] for i in ids}})
                for k in (lane, "y9")
            }
            v = check.scores(s, lane, "y9", suite)
            print(lane, suite, len(ids), min(v, key=v.get), round(min(v.values()), 2))
            if suite == "public":
                summary = check.scores(s, lane, "y9", "summary")
                print("GMs", *[round(summary[k], 2) for k in check.GMS])


def score(folder, extra=False, balanced_only=False, matched=False):
    raw = folder / "raw"
    d = load(raw)
    if extra:
        more = load(folder / "extra-packed", counts={"packed": 14}, first=308)
        for l in LABELS:
            d[l]["packed"].update(more[l]["packed"])
        prod = load(folder / "extra-production", counts={"production": 14}, first=308)
        for l in LABELS:
            d[l]["production"].update(prod[l]["production"])
        rotated = load(folder / "balanced" / "evidence", counts={"production": 24}, first=322)
        for l in LABELS:
            d[l]["production"].update(rotated[l]["production"])
        repeated = load(folder / "extra-inline", counts={"inline": 17}, first=318)
        for l in LABELS:
            d[l]["inline"].update(repeated[l]["inline"])
        if balanced_only:
            for l in LABELS:
                d[l]["production"] = rotated[l]["production"]
        if matched:
            paired = load(folder / "paired" / "evidence", counts={"production": 32}, first=508)
            for l in LABELS:
                d[l]["production"] = paired[l]["production"]
        folder = folder / ("matched" if matched else "order-control" if balanced_only else "extended")
        folder.mkdir(exist_ok=True)
        (folder / "README.md").write_text(
            "# Follow-up · all 21 packed, 45 StorageManager trials and 34 inline trials\n\n[Decision](gates.md) · [Original seven](../gates.md) · [Protocol](../README.md) · [Additional raw data](../extra-packed/)\n\nThe additional fourteen balanced rounds repeat the packed confirmation from y-step9 (line1). See [StorageManager confirmation](../extra-production/) for the 14 additional production rounds. The [24 further trials](../balanced/) are included too. The [inline confirmation](../extra-inline/) adds 17 inline rounds. The 58 ObjectKey checks retain all original samples.\n"
        )
        if balanced_only:
            (folder / "README.md").write_text(
                "# Sensitivity to production order\n\n[All 45](../extended/gates.md) · [Original](../gates.md) · [Balanced 24](gates.md) · [Protocol](../METHOD.md)\n\n"
                "Only the 40 StorageManager rows change from the pooled comparison. Each of the six execution orders occurs four times. The earlier observations remain in the pooled report. This is a diagnostic.\n"
            )
        if matched:
            (folder / "README.md").write_text(
                "# Same-core trials across all 32 CPUs\n\n[Gate](gates.md) · [Original](../gates.md) · [All unrestricted samples](../extended/gates.md) · [Protocol](../METHOD.md) · [Schedule](../paired.sh) · [Raw data](../paired/evidence/)\n\n"
                "On trial 500 + c, all three builds use CPU c within the original 8–39 mask. Each CPU is tested once per build. Only the 40 StorageManager metrics use this controlled placement. The other 122 rows are identical to the expanded report. These observations are not pooled with unrestricted samples.\n"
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
    check.names.update(old=LABELS["y9"])
    rows = []
    for lane in list(LABELS)[1:]:
        sub = folder / lane
        sub.mkdir(parents=True, exist_ok=True)
        check.names["new"] = LABELS[lane]
        check.REFS[:] = refs
        inputs = {"new": d[lane], "old": d["y9"], **controls}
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
            .replace("pre-refactor y-step8 (line1)", "y-step9 (line1) at 4323e4a2e")
            .replace("Suite vs before (line1)", "Suite vs y-step9 (line1)")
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
                    "(../../raw/) · [14 additional packed rounds](../../extra-packed/) · [14 additional StorageManager rounds](../../extra-production/) · [24 balanced trials](../../balanced/) · [17 additional inline rounds](../../extra-inline/)",
                )
                .replace("(../../04-recheck/", "(../../../04-recheck/")
                .replace(
                    "(../raw/timeline)",
                    "(../../raw/timeline) · [Packed](../../extra-packed/timeline) · [StorageManager](../../extra-production/timeline) · [Balanced](../../balanced/evidence/timeline) · [Inline](../../extra-inline/timeline)",
                )
            )
            s = s.replace(
                "# " + LABELS[lane], "# " + LABELS[lane] + " · 21 packed, 45 StorageManager and 34 inline rounds", 1
            )
        if balanced_only:
            s = s.replace("45 StorageManager", "24 balanced StorageManager")
            s = s.replace(" · [14 additional StorageManager rounds](../../extra-production/)", "")
            s = s.replace(" · [StorageManager](../../extra-production/timeline)", "")
        if matched:
            s = s.replace("45 StorageManager", "32 same-core StorageManager")
            s = s.replace(" · [14 additional StorageManager rounds](../../extra-production/) · [24 balanced trials](../../balanced/)", " · [32 matched trials](../../paired/evidence/)")
            s = s.replace(" · [StorageManager](../../extra-production/timeline) · [Balanced](../../balanced/evidence/timeline)", " · [Matched](../../paired/evidence/timeline)")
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
            "A vs y-step9 (line1)",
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
        score(folder, True, balanced_only=True)
        paired = score(folder, True, matched=True)
        if not ok or not final or not paired:
            raise SystemExit(1)
