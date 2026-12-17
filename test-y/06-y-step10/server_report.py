"""Summarize standard CPU gRPC reads with separate longer controls and traces."""

import csv
import json
from math import ceil
from pathlib import Path
from statistics import median
import sys

from score import LABELS, HERE, ORIGINAL

sys.path.insert(0, str(ORIGINAL / "profile"))
import report_server as rpc
from report import table, compare

SIZES = (4, 128, 512)
POOL = {"python": "Python", "rust": "Rust L1 (line1)", "full": "Full (line1)"}
LANES = list(LABELS)


def longer(folder):
    out = {}
    for l in LANES:
        for i in range(1, 7):
            f = folder / "confirmation" / f"{l}-{i}" / "raw.jsonl"
            rows = [json.loads(x) for x in f.read_text().splitlines()]
            assert len(rows) == 3
            for size, r in zip(SIZES, rows, strict=True):
                assert (
                    r["chunks"] == size
                    and r["pool"] == "rust"
                    and r["backend"] == "full"
                )
                assert r["trial"] == 0 and len(r["samples"]) == 300
                assert r["medians"] == list(map(median, zip(*r["samples"])))
                assert not any(
                    r[x] for x in ("read_locks", "write_locks", "sessions", "jobs")
                )
                out.setdefault((l, size, "full"), []).append(r)
    return out


def value(group, index, p):
    if p == 50:
        return median(r["medians"][index] for r in group)
    values = sorted(s[index] for r in group for s in r["samples"])
    return values[ceil(len(values) * p / 100) - 1]


def comparisons(values, labels, backend, stage, fp):
    rows = []
    for n in SIZES:
        for i, op in enumerate(("Lookup", "Complete read")):
            for p in (50, 95, 99, 100):
                metric = f"{op} p{p}" if p != 100 else f"{op} max"
                v = [value(values[l, n, backend], i, p) for l in LANES]
                row = [n, metric, *(f"{t:.4f}" for t in v)]
                for j in range(1, len(v)):
                    row.append(compare(v[j], v[0], "↓"))
                    if j > 1:
                        row.append(compare(v[j], v[j - 1], "↓"))
                rows.append(list(map(str, row)))
                fp.writerow([stage, backend, n, metric, *v])
    head = ["Chunks", "Latency (ms) ↓", *labels]
    for j in range(1, len(labels)):
        head.append(f"{labels[j]} vs {labels[0]}")
        if j > 1:
            head.append(f"{labels[j]} vs {labels[j - 1]}")
    return table(head, rows)


def run(folder, partial=False, shm=False):
    data = {}
    for lane in LANES:
        path = folder / lane if shm else folder / "server" / lane
        groups = rpc.timing(path / "balanced.jsonl", 18)
        assert {k for k in groups} == {(n, l) for l in POOL for n in SIZES}
        for (n, l), group in groups.items():
            data[lane, n, l] = group
        if not (partial or shm):
            prof = path / "profile"
            rpc.write(prof, path / "balanced.jsonl")
            (prof / "README.md").write_text(
                "# "
                + LABELS[lane]
                + " · Server spans\n\n[All stages](tables.md) · [Protocol](../../../README.md) · [Samples](../balanced.jsonl) · [Traced reads](trace.jsonl)\n"
            )
    text = [
        "# Standard Server · CPU loopback reads",
        "[Revisions and replay](README.md) · [Full precision](server.csv) · [Raw trials](server/)",
        "All phases within a row use the same backend. A positive ratio means a lower latency for the first named revision. p50 is the median of per-trial medians. p95 and p99 are nearest ranks over all samples in that cell. Max is the single worst reading.",
    ]
    with (folder / "server.csv").open("w") as f:
        fp = csv.writer(f, lineterminator="\n")
        fp.writerow(["study", "backend", "chunks", "metric", *LANES])
        for l in ["full", "rust", "python"]:
            labels = [
                LABELS[k]
                if l != "python"
                else ("y-step9 Python" if k == "y9" else k.title() + " Python")
                for k in LANES
            ]
            text.extend(
                [
                    "## " + POOL[l] + " · 330 reads per size",
                    comparisons(data, labels, l, "standard", fp),
                ]
            )
        if not partial:
            extra = longer(folder)
            text.extend(
                [
                    "## Full (line1) · additional 1,800 reads per size",
                    "[Raw trials](confirmation/). Each block starts three fresh Servers. Each Server serves all three sizes in order with eight warmups and 300 measured requests per size.",
                    comparisons(extra, list(LABELS.values()), "full", "long", fp),
                ]
            )
    for l in LANES:
        text.extend(
            [
                "## " + LABELS[l] + " · backend comparisons within this revision",
                rpc.official({(n, b): data[l, n, b] for n in SIZES for b in POOL}),
            ]
        )
    if shm:
        text[0] = "# LMCache-driven Server · CPU SHM loopback"
        text[1] = text[1].replace("(server/)", "(./)")
    (folder / "server.md").write_text("\n\n".join(v.strip() for v in text) + "\n")
    if partial or shm:
        return
    per = {}
    links = []
    for k in LANES:
        prof = folder / "server" / k / "profile"
        links.append(f"[{LABELS[k]}](server/{k}/profile/tables.md)")
        per[k] = {
            (r["chunks"], r["group"], r["phase"]): (
                float(r["mean_ms"]),
                float(r["share_pct"]),
            )
            for r in csv.DictReader((prof / "costs.csv").open())
            if r["backend"] == "full"
        }
    out = [
        "# Standard Server · Full (line1) · exclusive mean elapsed",
        " · ".join(links),
        "These are separate traced runs. Each perspective partitions the same reads. Never add RPC durations to function totals. GC overlap has priority over the innermost measured span. Outside dispatch includes client scheduling and transfer. The percentages in the value columns are shares of the corresponding mean.",
    ]
    for group in ["By function", "Client boundaries", "By exclusive span"]:
        rows = []
        for key in per["y9"]:
            if key[1] != group:
                continue
            vals = [per[k][key] for k in LANES]
            rows.append(
                [
                    key[0],
                    key[2],
                    *[f"{t:.4f} ({q:.2f}%)" for t, q in vals],
                    compare(vals[1][0], vals[0][0], "↓"),
                    compare(vals[-1][0], vals[0][0], "↓"),
                    compare(vals[-1][0], vals[1][0], "↓"),
                ]
            )
        out.extend(
            [
                "## " + group,
                table(
                    [
                        "Chunks",
                        "Stage (ms) ↓",
                        *LABELS.values(),
                        LABELS["batch"] + " vs " + LABELS["y9"],
                        LABELS["native"] + " vs " + LABELS["y9"],
                        LABELS["native"] + " vs " + LABELS["batch"],
                    ],
                    rows,
                ),
            ]
        )
    (folder / "costs.md").write_text("\n\n".join(s.strip() for s in out) + "\n")


if __name__ == "__main__":
    run(Path(sys.argv[1]) if len(sys.argv) > 1 else HERE, "--partial" in sys.argv)
