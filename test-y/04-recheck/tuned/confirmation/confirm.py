"""Confirm the inline tails with all 17 pairs. Keep the original decision intact."""

from pathlib import Path
import csv
import shutil
import sys

here = Path(__file__).resolve().parent
sys.path.insert(0, str(here.parents[1]))
import check
import gather
from tempfile import TemporaryDirectory
from report import compare, display, val


def score(dest, source=None):
    primary = dest.parent
    files = dest / "raw"
    if source:
        files.mkdir(parents=True, exist_ok=True)
        for f in source.glob("*/*/*"):
            if f.name in {"inline.json", "SHA256SUMS"}:
                out = files / f.relative_to(source)
                out.parent.mkdir(exist_ok=True, parents=True)
                shutil.copyfile(f, out)
        shutil.copyfile(source / "timeline", dest / "timeline")
    schedule = [
        (str(r), lane, "inline", action)
        for r in range(304, 318)
        for lane in (("new", "old") if r % 2 else ("old", "new"))
        for action in ("start", "done")
    ]
    rows = [s.split() for s in (dest / "timeline").read_text().splitlines()]
    assert [tuple(s[1:5]) for s in rows] == schedule
    with TemporaryDirectory() as temp:
        merged = Path(temp) / "merged"
        shutil.copytree(primary / "raw", merged)
        for raw in files.glob("*/*/inline.json"):
            target = merged / raw.relative_to(files)
            assert not target.exists()
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(raw, target)
            with (target.parent / "SHA256SUMS").open("a") as manifest:
                manifest.write((raw.parent / "SHA256SUMS").read_text())
        with (primary / "timeline.csv").open() as f:
            base = list(csv.reader(f))[1:]
        (merged / "timeline").write_text(
            "".join(" ".join(row) + "\n" for row in base + rows)
        )
        output = Path(temp) / "report"
        gather.gather(merged, output)
        for name in ("timeline.csv", "runs.tsv"):
            shutil.copyfile(output / name, dest / name)
        combined = check.collect(output.glob("*/raw/*/*/*.json"))

    check.names.update(new="Tuned (line1)", before="First pass (line1)")
    check.REFS.insert(1, "before")
    data = check.collect((primary / "raw").glob("*/*/*.json"))
    data["before"] = check.collect((primary.parent / "raw").glob("*/*/*.json"))["new"]
    more = check.collect(files.glob("*/*/*.json"))
    assert set(more) == {"new", "old"}
    initial = {k: check.summarize(data[k])["inline"] for k in more}
    fresh = {}
    total = {}
    for k in more:
        assert set(more[k]) == {"inline"}
        assert sorted(more[k]["inline"]) == list(range(304, 318))
        assert sorted(data[k]["inline"]) == [301, 302, 303]
        fresh[k] = check.summarize(more[k])["inline"]
        data[k]["inline"].update(more[k]["inline"])
        total[k] = check.summarize(data[k])["inline"]
    assert combined == {k: v for k, v in data.items() if k != "before"}
    headers = ["Metric"]
    for stage in ("Original 3", "Additional 14", "All 17"):
        headers.extend(
            [
                f"{stage} tuned (line1)",
                f"{stage} before (line1)",
                f"{stage} tuned (line1) vs before (line1)",
            ]
        )
    changes = []
    for item in check.schema["inline"]:
        row = [display("inline", item)]
        for trial in (initial, fresh, total):
            a, b = trial["new"][item], trial["old"][item]
            row.extend([val(a), val(b), compare(a, b, "↓")])
        changes.append(row)
    (dest / "inline.md").write_text(
        "# Inline confirmation\n\n[Method](README.md) · [Original sweep](../tables.md) · [Extended sweep](tables.md)\n\n"
        + check.table(headers, changes)
    )
    try:
        check.results(data, dest)
    finally:
        table = dest / "tables.md"
        if table.exists():
            text = (
                table.read_text()
                .replace(
                    "[Raw data](raw/)",
                    "[Initial data](../raw/) · [Additional inline data](raw/)",
                )
                .replace(
                    "· [Timeline](timeline.csv)",
                    "· [Initial timeline](../timeline.csv) · [Merged timeline](timeline.csv) · [Manifest](runs.tsv)",
                )
            )
            table.write_text(
                text.replace(
                    "# y-step8 (line1) ·", "# y-step8 (line1) · 17 inline pairs ·"
                )
            )


if __name__ == "__main__":
    score(*(map(Path, sys.argv[1:]) if len(sys.argv) > 1 else [here]))
