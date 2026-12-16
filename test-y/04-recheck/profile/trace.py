"""Keep the driver identical except for clocks and diagnostic hooks."""

from pathlib import Path

base = Path(__file__).resolve().parent
src = (base / "rpc.py").read_text()


def edit(a, b):
    global src
    assert src.count(a) == 1, a
    src = src.replace(a, b)


edit(
    '"-m",\n        "lmcache.cli.main",',
    'str(Path(__file__).resolve().with_name("hooks.py")),',
)
edit(
    'with open(name + ".log"',
    '''os.environ["SERVER_SPANS"] = name+".server"
    with open(name + ".log"''',
)
edit(
    "import torch",
    """import torch
from pathlib import Path
import hooks
import lmcache.v1.transport.tensor_wire as wire
hooks.start_trace("timeline.client")
hooks.wrap(wire,"_decode_frames","decode_frames")""",
)
for line, label in [
    ("hits = c.wait_prefetch_status", "after_lookup"),
    ("assert page.success", "after_prepare"),
    ("assert c.commit_retrieve", "after_decode"),
]:
    edit(line, f"{label} = time.perf_counter_ns()\n                {line}")
edit(
    "c.end_session(k.request_id).result(10)\n                end =",
    "after_commit = time.perf_counter_ns()\n                c.end_session(k.request_id).result(10)\n                end =",
)
edit(
    "rows.append([(lookup - ts) / 1e6, (end - ts) / 1e6])",
    "rows.append([ts,after_lookup,lookup,after_prepare,after_decode,after_commit,end])",
)
edit("medians=list(map(statistics.median, zip(*rows))),", "")
exec(compile(src, "instrumented_rpc.py", "exec"))
