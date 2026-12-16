"""Build the short index without hiding negative comparisons."""

from pathlib import Path
import sys
from analyze import (
    BASE,
    FOLDERS,
    GATED,
    GMS,
    LANES,
    ROUNDS,
    load,
    names,
    result,
    scores,
    table,
)


def write_index(root):
    rows = []
    stats = []
    purposes = {
        1: "Reassign the original optimizations",
        2: "Reuse validated write order",
        3: "Share storage, controller and MP lifecycles",
    }
    for i, c in LANES.items():
        data, s = load(root, i)
        ok, _ = result(s, c)
        x = [item for g in GATED for item in scores(s, c, "x8", g).items()]
        py = [item for g in GATED for item in scores(s, c, "python", g).items()]
        assert len(x) == 162 and len(py) == 154
        metric, low = min(x, key=lambda t: t[1])
        rows.append(
            [
                f"[{ROUNDS[i]} · {names[c]}]({FOLDERS[i]}/)",
                purposes[i],
                "PASS" if ok else "FAIL",
                f"{sum(v > 0 for _, v in py)}/154",
                f"{sum(v > 0 for _, v in x)}/162",
                str(sum(v < -10 for _, v in x)),
                f"{metric} ({low:+.3f}%)",
            ]
        )
        for ref in ["x8", "python", "line2", "line1"]:
            delta = scores(s, c, ref, "summary")
            stats.append([names[c], names[ref], *[f"{delta[k]:+.2f}%" for k in GMS]])
    lines = [
        "# Y series · CPU acceptance on yotta-26\n",
        "[Findings and regressions](FINDINGS.md) · [Protocol, revisions and replay](METHOD.md) · [All blocks](BLOCKS.md) · [GC windows](GC.md) · [Controls](controls/raw/) · [Diagnostics](diagnostic/) · [Issue #54](https://github.com/maobaolong/LMCache/issues/54)\n",
        table(
            [
                "Report (A)",
                "Question",
                "Gate",
                "Wins vs Python",
                "Wins vs paired x-step8 (line1)",
                "Losses >10% vs paired x-step8 (line1)",
                "Lowest change vs paired x-step8 (line1)",
            ],
            rows,
        ),
        "Counts cover 58 core ObjectKey, 40 storage, 16 inline CPU copy and 48 packed metrics. Python lacks eight ordered-read timings. The gate permits small regressions. Reports also include memory, GC, worker fairness, outliers and all missing comparisons.\n",
        "## Geometric means · improvement of A against B\n",
        table(
            [
                "A",
                "B",
                "Read throughput",
                "Write throughput",
                "Successful writes/s",
                "Batch latency",
            ],
            stats,
        ),
        "Each measurement phase uses its own alternating x-step8 control. The same host can produce different GC timing and tail behavior even for identical code. Additional blocks were triggered by threshold misses. The observed medians do not establish an equivalence bound.\n",
    ]
    (root / "README.md").write_text("\n".join(lines))


if __name__ == "__main__":
    write_index(Path(sys.argv[1]) if len(sys.argv) > 1 else BASE)
