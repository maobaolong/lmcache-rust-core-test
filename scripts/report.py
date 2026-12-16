"""Validate individual files and build full, direction-aware comparisons."""

import csv
import sys
from pathlib import Path
from statistics import median

from metrics import agg, factor, iscore, parse, pct, rates, schema, sections

names = dict(
    dense="x-step8 dense layout (line1)",
    intermediate="x-step8 hash reuse (line1)",
    history="Archived Step 7 #42 (line1)",
    python="Python",
    line2="#59 (line2)",
    line1="#63 (line1)",
    pr62="#62 (line1)",
    matched="Paired Step 7 #42 (line1)",
    step7="Previous Step 7 #42 (line1)",
    initial="x-step8 initial (line1)",
)
names.update({f"x{n}": f"x-step{n} (line1)" for n in range(3, 9)})
controls = ["python", "line2", "line1", "pr62", "step7"]
order = ["x8", "x3", "x4", "x5", "x6", "x7"]
groups = {
    "public": "ObjectKey",
    "production": "StorageManager",
    "inline": "Inline CPU copy",
    "workers": "Worker diagnostics",
    "packed": "Packed key cycle",
    "summary": "Geometric means",
}
purpose = {
    "x3": "Independent leases, staging and an explicit Python LRU listener",
    "x4": "Opt-in factory and native LRU",
    "x5": "Store and prefetch state",
    "x6": "Placement, owner mapping and ordered views",
    "x7": "Multiprocess packed requests and transfer ownership",
    "x8": "Acceptance against the previous Step 7",
}
summary = {
    k: (
        ("ms", "↓")
        if k == "Batch latency"
        else (
            "M keys/s" if "commit" in k or k == "Successful writes" else "M key-ops/s",
            "↑",
        )
    )
    for k in rates
}
schema["summary"] = summary


def val(x):
    return "—" if x is None else f"{x:.6g}"


def compare(a, b, d):
    if a is None or b is None or d == "·":
        return "—"
    if a == b:
        return "⚪ 1.00× (0.00%)"
    if not a or not b:
        change = pct(a, b, d)
        return "—" if change is None else f"— ({change:+.2f}%)"
    ratio = factor(a, b, d).replace("🟢 ", "🟢 +").replace("🔴 ", "🔴 −")
    value = pct(a, b, d)
    if value is None:
        return ratio + " (n/a)"
    return (
        ratio + f" ({value:+.2f}%)"
        if abs(value) >= 0.005
        else ratio + f" ({value:+.3g}%)"
    )


def table(header, rows):
    return (
        "\n".join(
            [
                "|" + "|".join(header) + "|",
                "|" + "|".join(["---"] * len(header)) + "|",
                *["|" + "|".join(row) + "|" for row in rows],
            ]
        )
        + "\n"
    )


def summarize(trials):
    out = {}
    for g, items in trials.items():
        out[g] = {
            k: median(r[k] for r in items.values()) for k in next(iter(items.values()))
        }
    if "public" in out:
        out["summary"] = agg(out["public"])
    return out


def collect(paths):
    data = {}
    for path in sorted(paths):
        lane, run, section = path.parent.name, int(path.parent.parent.name), path.stem
        if lane not in names or section not in sections or not run:
            continue
        rows = data.setdefault(lane, {}).setdefault(section, {})
        if run in rows:
            raise ValueError(path)
        rows[run] = parse(path, lane, section)
    return data


def display(g, m):
    unit, direction = schema[g][m]
    return f"{m} [{unit}] {direction}"


def write_group(folder, c, trials):
    folder.mkdir(exist_ok=True, parents=True)
    if c == "x8":
        matched = {
            g: {r: runs[r] for r in trials[c].get(g, {}) if r in runs}
            for g, runs in trials["step7"].items()
        }
        trials = {**trials, "matched": {g: r for g, r in matched.items() if r}}
    data = {l: summarize(t) for l, t in trials.items()}
    bases = controls.copy()
    if c == "x8":
        bases.append("matched")
        if "history" in trials:
            bases.append("history")
        if "initial" in trials:
            bases.append("initial")
        if "intermediate" in trials:
            bases.append("intermediate")
        if "x7" in trials:
            bases.append("x7")
        if "dense" in trials:
            bases.append("dense")
    else:
        bases.append("x8")
        if c != "x3":
            bases.append(f"x{int(c[1]) - 1}")
    bases = [l for l in bases if l in data]
    labels = [names[c] + " A"] + [names[l] for l in bases]
    comparisons = [f"{names[c]} vs {names[l]}" for l in bases]
    caption = [
        f"# {names[c]}\n",
        purpose[c] + ".\n",
        "[Method and environment](../METHOD.md) · [All measurements](measurements.csv) · [Comparison CSV](results.csv) · [Raw JSON](raw/) · [Linux CPU tests and skips](tests.txt)\n",
        "Each reported value is the median across runs, with geometric means calculated from those medians. [Shared controls](../01-x-step8/raw/) are stored once. 🟢 favors the candidate, 🔴 favors the baseline. The factor shows the larger performance divided by the smaller. Percentages are positive for improvements. A dash marks unsupported comparisons, non-directional counts or undefined ratios. See [the reference archive](../01-x-step8/archive/) for the old Step 7 runs.\n",
    ]

    def count(b, g):
        values = [
            pct(a, data[b][g].get(m), schema[g][m][1])
            for m, a in data[c][g].items()
            if g != "public" or iscore(m)
        ]
        return [x for x in values if x is not None]

    def win(b):
        result = count(b, "public")
        return f"{sum(x > 0 for x in result)}/{len(result)}"

    caption.insert(
        2,
        f"This build won {win('python')} core comparisons against Python, {win('line2')} against #59 (line2) and {win('line1')} against #63 (line1). The largest core loss against the full fresh Step 7 #42 (line1) control was {max(0, -min(count('step7', 'public'))):.2f}%.\n",
    )
    if c == "x8":
        timing = [x for g in sections if g != "workers" for x in count("matched", g)]
        caption.insert(
            3,
            f"Against the paired Step 7 #42 (line1) control, {sum(x < -10 for x in timing)} of {len(timing)} core and production timings regressed by more than 10%. The older archive and the worker diagnostic are separate comparisons below.\n",
        )
        caption.append(
            "[Alternating runs and per-pair changes](PAIRED.md) · [Why the first attempts fell short](ANALYSIS.md)\n"
        )
    lost = []
    for m, a in data[c]["public"].items():
        if not iscore(m):
            continue
        b = data["python"]["public"][m]
        d = schema["public"][m][1]
        if pct(a, b, d) < 0:
            lost.append([display("public", m), val(a), val(b), compare(a, b, d)])
    if lost:
        caption.append(
            "## Core metrics below Python\n\n"
            + table(
                ["Metric", names[c] + " A", "Python", names[c] + " vs Python"], lost
            )
        )
    all_text = []
    with (folder / "results.csv").open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(
            ["Section", "Metric", "Unit", "Direction"]
            + labels
            + sum(([k + " (×)", k + " (%)"] for k in comparisons), [])
        )
        for g in ["summary"] + sections:
            if g not in data[c]:
                all_text.append(f"## {groups[g]}\n\nNot available at this step.\n")
                continue
            rows = []
            for m, (unit, d) in schema[g].items():
                a = data[c][g].get(m)
                bs = [data[l].get(g, {}).get(m) for l in bases]
                vals = [a] + bs
                rows.append(
                    [display(g, m)]
                    + list(map(val, vals))
                    + [compare(a, b, d) for b in bs]
                )
                w.writerow(
                    [g, m, unit, d]
                    + vals
                    + sum(
                        ([compare(a, b, d).split(" (")[0], pct(a, b, d)] for b in bs),
                        [],
                    )
                )
            block = table(
                [groups[g]] + labels + [h + " (×, %)" for h in comparisons], rows
            )
            if g == "summary":
                caption.append("## Overall performance\n\n" + block)
            else:
                all_text.append(f"## {groups[g]}\n\n" + block)
    with (folder / "measurements.csv").open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(
            ["Implementation", "Run", "Section", "Metric", "Unit", "Direction", "Value"]
        )
        for l in bases + [c]:
            if l == "matched":  # These runs are already in the previous Step 7 series.
                continue
            for g, rr in sorted(trials[l].items()):
                for r, mm in sorted(rr.items()):
                    for m, v in mm.items():
                        w.writerow([names[l], r, g, m, *schema[g][m], v])
    breakdown = []
    for l in bases:
        for g in sections:
            if g not in data[c] or g not in data[l]:
                continue
            pp = {
                m: pct(a, data[l][g].get(m), schema[g][m][1])
                for m, a in data[c][g].items()
                if g != "public" or iscore(m)
            }
            pp = {m: v for m, v in pp.items() if v is not None}
            if not pp:
                continue
            worst = min(pp, key=pp.get)
            breakdown.append(
                [
                    f"{names[c]} vs {names[l]}",
                    "58 core ObjectKey" if g == "public" else groups[g],
                    str(len(pp)),
                    str(sum(v > 0 for v in pp.values())),
                    str(sum(v < 0 for v in pp.values())),
                    str(sum(v < -10 for v in pp.values())),
                    f"{worst} ({pp[worst]:+.2f}%)",
                ]
            )
    caption.append(
        "## Regressions and coverage\n\n"
        + table(
            [
                "A vs B",
                "Scope",
                "Comparable",
                "Faster",
                "Slower",
                "Loss >10%",
                "Lowest change",
            ],
            breakdown,
        )
    )
    caption.append(
        "## Run counts\n\n"
        + table(
            ["Implementation", *map(groups.get, sections)],
            [
                [names[l], *[str(len(trials[l].get(g, {}))) for g in sections]]
                for l in bases + [c]
            ],
        )
    )
    (folder / "README.md").write_text("\n".join(caption + all_text))


def main(raw, out):
    paths = (
        raw.glob("0*-x-step*/raw/*/*/*.json")
        if (raw / "01-x-step8").is_dir()
        else raw.glob("*/*/*.json")
    )
    data = collect(paths)
    archive = raw / "01-x-step8" / "archive"
    if not archive.is_dir():
        archive = Path(__file__).resolve().parents[1] / "01-x-step8" / "archive"
    if archive.is_dir():
        data.update(collect(archive.glob("*/*/*.json")))
    expected = {}
    for row in Path(__file__).with_name("runs.tsv").read_text().splitlines():
        phase, node, run, lane, suite = row.split()
        key = (lane, suite, int(run))
        assert key not in expected, key
        expected[key] = True
    got = {
        (lane, g, r)
        for lane, groups in data.items()
        if lane != "history"
        for g, runs in groups.items()
        for r in runs
    }
    assert got == expected.keys(), got ^ expected.keys()
    for i, c in enumerate(order, 1):
        if c in data and "public" in data[c]:
            write_group(out / f"{i:02d}-x-step{c[1]}", c, data)


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
