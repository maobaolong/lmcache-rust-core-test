"""Regenerate #54 tables using the existing protocol parser and direction rules."""

import csv
import json
import math
import sys
from collections import defaultdict
from pathlib import Path
from statistics import median

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent))
import analyze as a
from report import compare, table, val

lanes = ["base", "select", "scan", "locks", "index", "tuned"]
labels = ["#78", "Select", "Scans", "Locks", "Index", "#80", "Python"]
all_lanes = lanes + ["python"]
a.names.update(zip(all_lanes, labels))
raw = ROOT / "raw"


def save(file, lines):
    (ROOT / file).write_text("\n\n".join(x.strip() for x in lines) + "\n")


def grid(names, rows, with_python=False):
    versions = all_lanes if with_python else lanes
    pairs = [(v, u) for u, v in zip(lanes, lanes[1:])] + [("tuned", "base")]
    if with_python:
        pairs.append(("tuned", "python"))
    title = (
        names
        + [a.names[k] for k in versions]
        + [a.names[k] + " vs " + a.names[j] for k, j in pairs]
    )
    return table(
        title,
        [
            fields
            + [val(d[k]) for k in versions]
            + [compare(d[k], d[j], direction) for k, j in pairs]
            for fields, d, direction in rows
        ],
    )


def manager():
    data = a.collect(raw.glob("[0-9]*/*/*.json"))
    summary = []
    paired = [
        "# Matched final blocks",
        "[Method](METHOD.md). Only the extra alternating #78 and #80 pairs appear here. All original and repeat data remain in the [combined report](combined-tuned.md). The public timings ran in separate processes and are not part of these paired blocks.",
    ]
    for suite in ("production", "inline", "packed"):
        latest = {}
        for v in ("base", "tuned"):
            subset = {i: t for i, t in data[v][suite].items() if i >= 11}
            assert len(subset) == {"production": 6, "inline": 4, "packed": 8}[suite]
            latest[v] = a.summarize({suite: subset})
        changes = a.scores(latest, "tuned", "base", suite)
        paired.extend(
            [
                "## " + a.groups[suite],
                f"{sum(x > 0 for x in changes.values())}/{len(changes)} wins. {sum(x < -10 for x in changes.values())} losses over 10%.",
                a.comparison(latest, "tuned", ["base"], suite),
            ]
        )
    save("matched.md", paired)
    for cohort in ["first", "combined"]:
        stats = {}
        for v in lanes:
            record = data[v]
            for g in a.sections:
                n = {
                    "public": 3 if v in ("base", "index", "tuned") else 1,
                    "production": 7,
                    "inline": 5,
                    "packed": 5,
                    "workers": 1,
                }[g]
                runs = set(range(1, n + 1))
                if g in ("production", "inline", "packed"):
                    if v == "tuned":
                        runs = {1}
                    if v in ("tuned", "base"):
                        runs.update(
                            range(11, {"production": 17, "inline": 15, "packed": 19}[g])
                        )
                assert set(record[g]) == runs, (v, g, len(record[g]), n)
            stats[v] = a.summarize(
                {g: {1: x[1]} for g, x in record.items()}
                if cohort == "first"
                else record
            )
        for i, v in enumerate(lanes[1:]):
            refs = list(dict.fromkeys([lanes[i], "base"]))
            doc = [
                f"# {a.names[v]} · {cohort}",
                "[Method](METHOD.md) · [Overview](README.md)",
                a.RULES.split("Each x-step")[0],
            ]
            for g in ["summary", *a.sections]:
                doc.extend(["## " + a.groups[g], a.comparison(stats, v, refs, g)])
            name = f"{cohort}-{v}.md"
            save(name, doc)
            scores = {
                (g, k): p
                for g in a.GATED
                for k, p in a.scores(stats, v, "base", g).items()
            }
            assert len(scores) == 162
            bad = sorted((p, g, k) for (g, k), p in scores.items() if p < -10)
            gm = a.scores(stats, v, "base", "summary")
            print(cohort, v, len(bad), [round(gm[k], 2) for k in a.GMS], bad[:4])
            summary.append(
                [
                    f"[{a.names[v]} · {cohort}]({name})",
                    "FAIL" if bad or min(gm[k] for k in a.GMS) < -3 else "PASS",
                    str(sum(p > 0 for p in scores.values())),
                    str(sum(p < 0 for p in scores.values())),
                    str(len(bad)),
                    f"{min(scores.values()):+.2f}%",
                ]
                + [
                    compare(
                        stats[v]["summary"][k],
                        stats["base"]["summary"][k],
                        a.schema["summary"][k][1],
                    )
                    for k in a.GMS
                ]
            )
            if cohort == "combined" and v == "tuned":
                save(
                    "losses.md",
                    [
                        "# All losses greater than 10% against #78",
                        table(
                            ["Suite", "Metric", "#80", "#78", "Change"],
                            [
                                [
                                    g,
                                    a.display(g, k),
                                    val(stats[v][g][k]),
                                    val(stats["base"][g][k]),
                                    compare(
                                        stats[v][g][k],
                                        stats["base"][g][k],
                                        a.schema[g][k][1],
                                    ),
                                ]
                                for p, g, k in bad
                            ],
                        ),
                    ],
                )
    save(
        "gates.md",
        [
            "# L1 vs #78",
            "[Breakdown of final regressions](losses.md) · [Method](METHOD.md). Pass requires no loss over 10% on 162 metrics and no loss over 3% on the four geometric means. First uses the initial sweep alone. Combined includes every repeat. Intermediate public rows have one run, see the method for counts.",
            table(
                ["Stage", "Gate", "Wins", "Losses", "Losses >10%", "Worst", *a.GMS],
                summary,
            ),
        ],
    )


def audit():
    docs = [
        "# GIL timing and concurrent calls",
        "[Measurement boundaries and scope](AUDIT.md)",
    ]
    rows = defaultdict(dict)
    for v in lanes:
        for d in map(
            json.loads, (raw / f"{v}-external.jsonl").read_text().splitlines()
        ):
            for key, values in zip(
                ["Wall ns ↓", "Outside ns", "Attached estimate ns ↓", "Detach calls"],
                zip(*d["samples"]),
            ):
                rows[d["n"], d["name"], key][v] = median(values)
    assert len(rows) == 4 * 11 * 4
    for size in (16, 256, 512, 4096):
        docs.extend(
            [
                f"## {size} keys",
                grid(
                    ["Operation", "Metric"],
                    [
                        ([op, m], ds, "↓" if "↓" in m else "·")
                        for (n, op, m), ds in rows.items()
                        if n == size
                    ],
                ),
            ]
        )
    groups = defaultdict(lambda: defaultdict(list))
    for file in sorted((raw / "threads").glob("*.jsonl")):
        for d in map(json.loads, file.read_text().splitlines()):
            start, end = zip(*d["times"])
            result = d["calls"] * d["clients"] * 1e9 / (max(end) - min(start))
            groups[d["op"], d["size"], d["clients"]][file.stem.split("-")[0]].append(
                result
            )
    assert len(groups) == 40 and all(
        len(ds) == 6 and all(len(x) == 3 for x in ds.values()) for ds in groups.values()
    )
    docs += [
        "## Throughput on independent registries",
        grid(
            ["Calls/s ↑", "Keys", "Threads"],
            [
                ([op, str(n), str(c)], {k: median(x) for k, x in ds.items()}, "↑")
                for (op, n, c), ds in sorted(groups.items())
            ],
        ),
    ]
    save("timing.md", docs)


def stats(runs, mib, op):
    scores = {}
    write = op == "write"
    for label, start, end in [
        ("GPU ready", 0, 2),
        ("Submit" if write else "Lookup", 0, 1),
        ("Completion + sync" if write else "Retrieve + sync", 1, 2),
        ("Complete", 0, 3),
    ]:
        samples = [
            [(t[end] - t[start]) / 1e6 for sender in run for t in sender]
            for run in runs
        ]
        flat = sorted(x for trial in samples for x in trial)
        scores[label + " p50"] = median(map(median, samples))
        for q in (95, 99):
            scores[f"{label} p{q}"] = flat[math.ceil(len(flat) * q / 100) - 1]
        scores[label + " max"] = max(flat)

    def rate(run):
        def span(rows):
            return max(x[3] for x in rows) - min(x[0] for x in rows)

        total = (
            sum(span(w) for w in zip(*run, strict=True))
            if write
            else span(sum(run, []))
        )
        return 1e9 * len(run) * len(run[0]) / total

    scores["Throughput"] = median(map(rate, runs))
    scores["Payload rate"] = scores["Throughput"] * mib / 1024
    return scores


def server(group):
    measurements = defaultdict(dict)
    report = []
    paths = list((raw / group).glob("*/rows.jsonl"))
    if group == "main":
        paths.extend((raw / "extra").glob("*/rows.jsonl"))
    for path in sorted(paths):
        r, v, mode, transfer = path.parent.name.split("-")
        for d in map(json.loads, path.read_text().splitlines()):
            assert d["round"] == int(r) and d["verified"] and d["phase"] == mode
            assert (
                d["protocol"] == {"L": "lmcache_driven", "E": "engine_driven"}[transfer]
            )
            assert d["backend"] == ("python" if v == "python" else "full")
            n, w, op = d["chunks"], d["workers"], d.get("op", "read")
            token = n * (16 if group == "wide" else 256)
            assert d["bytes"] == token * 147456 and len(d["samples"]) == w
            assert all(
                row == sorted(row) and len(row) == 4
                for block in d["samples"]
                for row in block
            )
            b = measurements[mode, op, token, w, v]
            assert r not in b
            b[r] = d["samples"]
    rows = defaultdict(dict)
    for (mode, op, t, w, v), d in measurements.items():
        assert set(d) == {"1", "2"}, (mode, op, t, w, v)
        for name, x in stats(list(d.values()), t * 147456 / (1 << 20), op).items():
            rows[mode, op, t, w, name][v] = x
    assert rows
    summary = []
    for mode, op in sorted({k[:2] for k in rows}):
        blocks = []
        for (m, o, t, w, name), ds in sorted(rows.items()):
            if (m, o) != (mode, op) or name != "GPU ready p50":
                continue
            blocks.append(
                [
                    str(t),
                    str(w),
                    val(ds["python"]),
                    val(ds["base"]),
                    val(ds["tuned"]),
                    compare(ds["tuned"], ds["base"], "↓"),
                    compare(ds["tuned"], ds["python"], "↓"),
                ]
            )
        summary.extend(
            [
                f"## {mode} · {op}",
                table(
                    [
                        "Tokens",
                        "Callers",
                        "Python ms ↓",
                        "#78 ms ↓",
                        "#80 ms ↓",
                        "#80 vs #78",
                        "#80 vs Python",
                    ],
                    blocks,
                ),
            ]
        )
    with (ROOT / f"{group}.csv").open("w") as out:
        csvout = csv.writer(out, lineterminator="\n")
        csvout.writerow(
            ["input", "operation", "tokens", "workers", "metric", *all_lanes]
        )
        for k, x in sorted(rows.items()):
            csvout.writerow([*k, *[x[v] for v in all_lanes]])
    for mode, op in sorted({k[:2] for k in rows}):
        doc = [
            f"# {group} · {mode} · {op}",
            "[Method](METHOD.md) · [Overview](README.md)",
        ]
        values = []
        for (m, o, t, w, name), ds in rows.items():
            if (m, o) != (mode, op):
                continue
            unit = {"Throughput": "requests/s ↑", "Payload rate": "GiB/s ↑"}.get(
                name, "ms ↓"
            )
            values.append(([str(t), str(w), f"{name} [{unit}]"], ds, unit[-1]))
        assert len(values) == 18 * (4 if group == "wide" else 6)
        page = f"{group}-{mode}-{op}.md"
        doc.append(grid(["Tokens", "Callers", "Metric"], values, True))
        save(page, doc)
        for ref in ("base", "python"):
            delta = [
                a.pct(d["tuned"], d[ref], "↓")
                for f, d, _ in values
                if f[2].startswith("GPU ready p50")
            ]
            total = [a.pct(d["tuned"], d[ref], direction) for f, d, direction in values]
            print(group, mode, op, ref, [round(x, 1) for x in delta])
            report.append(
                [
                    f"[{mode} · {op}]({page})",
                    a.names[ref],
                    str(sum(x > 0 for x in total)),
                    str(sum(x < 0 for x in total)),
                    str(sum(x < -10 for x in total)),
                    f"{min(total):+.2f}%",
                    str(sum(x > 0 for x in delta)) + "/" + str(len(delta)),
                    f"{min(delta):+.2f}%",
                    f"{max(delta):+.2f}%",
                ]
            )
    save(
        group + ".md",
        [
            f"# {group} · #80 vs each reference",
            "[Method](METHOD.md) · [Overview](README.md)",
            table(
                [
                    "Workload",
                    "Reference",
                    "Wins",
                    "Losses",
                    "Losses >10%",
                    "Worst",
                    "GPU ready p50 wins",
                    "Min p50 gain",
                    "Max p50 gain",
                ],
                report,
            ),
            *summary,
        ],
    )


if __name__ == "__main__":
    for job in sys.argv[1:] or ["manager", "audit", "main", "wide"]:
        if job == "manager":
            manager()
        elif job == "audit":
            audit()
        else:
            server(job)
