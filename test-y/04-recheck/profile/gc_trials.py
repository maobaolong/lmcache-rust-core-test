"""Match each GC pause to the client's measured intervals on the same host."""

from pathlib import Path
import json
import os
from contextlib import redirect_stdout
import io
import sys
import time
import gc
import torch

src = Path("rpc.py").read_text()


def edit(a, b):
    global src
    assert src.count(a) == 1
    src = src.replace(a, b)


edit('"-m",\n        "lmcache.cli.main",', '"gc_server.py",')
edit(
    "rows.append([(lookup - ts) / 1e6, (end - ts) / 1e6])",
    "rows.append([ts,lookup,end])",
)
edit("medians=list(map(statistics.median, zip(*rows))),", "")
ns = {"__name__": "gc_driver"}
exec(compile(src, "gc_driver.py", "exec"), ns)
modes = ["stock", "collect", "freeze", "threshold"]
orders = [[0, 1, 3, 2], [1, 2, 0, 3], [2, 3, 1, 0], [3, 0, 2, 1]]
pauses = []


def callback(phase, info):
    if phase == "start":
        callback.ts = time.perf_counter_ns()
    elif getattr(callback, "ts", 0):
        end = time.perf_counter_ns()
        if info["generation"] == 2 or end - callback.ts >= 10000000:
            pauses.append(dict(start=callback.ts, end=end, **info))
        callback.ts = 0


def run(smoke):
    assert torch.version.cuda is None
    gc.callbacks.append(callback)
    for block, order in enumerate(orders[:1] if smoke else orders):
        for i, k in enumerate(order):
            index = block * 4 + i
            os.environ["GC_MODE"] = modes[k]
            os.environ["GC_TRACE"] = f"server-{index}.jsonl"
            pauses.clear()
            f = io.StringIO()
            with redirect_stdout(f):
                ns["bench"]("full", 3 if smoke else 300, [512], index)
            data = json.loads(f.getvalue())
            server = list(
                map(json.loads, Path(os.environ["GC_TRACE"]).read_text().splitlines())
            )
            assert [r["event"] for r in server if r["event"] != "collection"] == [
                "before",
                "active",
                "shutdown",
            ]
            print(
                json.dumps(
                    dict(
                        **data, mode=modes[k], block=block, server=server, client=pauses
                    )
                ),
                flush=True,
            )


if __name__ == "__main__":
    run("--smoke" in sys.argv)
