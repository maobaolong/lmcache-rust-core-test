"""Find CPUCacheContext transfer intervals nested within real client reads."""
import json
from pathlib import Path
import sys
from statistics import mean
from score import HERE, LABELS, compare, table


def run(root):
    d = root / "shm-trace"
    text = [
        "# LMCache-driven · CPU transfer cost",
        "[CLI schedule](lm_trace.sh) · [Hook](../07-lmcache-driven/probe.py) · [All records](shm-trace/)",
        "Independent instrumented runs. Each row uses 55 reads after eight warmups. Entries are mean time and share of that build’s complete read. Transfer measures the CPUCacheContext transfer_object_group call including its Python work. The platform’s H2D direction names the copy into the registered cache. All buffers are on CPU. Residual includes RPC, remaining handlers and scheduling. Percent changes compare elapsed times. Do not add these means to uninstrumented medians.",
    ]
    for mode in ("token","hash"):
        summary = {}
        for lane in LABELS:
            path = d / mode / lane
            recorded = json.loads((path/"path.json").read_text())
            counts = recorded["counts"]
            if mode == "token":
                assert counts["prefix_reuse"] == 189
            else:
                for key in ("lookup_native_prefix", "_read_transfer_batch","finish_native_read"):
                    assert counts[key] == 189
            for row in map(json.loads, (path/"raw.jsonl").read_text().splitlines()):
                n = row["chunks"]
                assert len(row["samples"]) == 55
                values = []
                for a,b,c in row["samples"]:
                    hit = [s for s in recorded["spans"] if b <= s[0] <= s[1] <= c]
                    assert len(hit)==1 and hit[0][2].endswith("H2D") and hit[0][3]==n
                    cost = hit[0][1]-hit[0][0]
                    values.append([b-a, cost, c-b-cost, c-a])
                summary[n,lane] = [mean(x)/1e6 for x in zip(*values)]
        rows = []
        for n in (4,128,512):
            for i,title in enumerate(("Lookup and wait","Transfer","Other","Complete")):
                values = [summary[n,k][i] for k in LABELS]
                cells = [f"{v:.4f} ({100*v/summary[n,k][-1]:.2f}%)" for k,v in zip(LABELS,values)]
                rows.append([str(n),title,*cells,compare(values[1],values[0],"↓"),
                           compare(values[2],values[0],"↓"),compare(values[2],values[1],"↓")])
        y,b,l = LABELS.values()
        text.extend(["## Input · "+mode,table(["Chunks","Mean (ms) ↓",y,b,l,f"{b} vs {y}",f"{l} vs {y}",f"{l} vs {b}"],rows)])
    (root/"shm-costs.md").write_text("\n\n".join(text).rstrip()+"\n")


if __name__=="__main__":
    run(Path(sys.argv[1]) if len(sys.argv)>1 else HERE)
