"""Extra untimed process. Trace native stores and selects on all RPC threads."""

from lmcache.cli.main import main
import threading, sys, json
from collections import Counter
from pathlib import Path

counts = Counter()


def profile(frame, event, arg):
    if (
        event == "c_return"
        and getattr(arg, "__name__", None) == "select"
        and type(getattr(arg, "__self__", None)).__name__ == "ObjectKeyBatch"
    ):
        counts["select"] += 1
    elif event == "return" and frame.f_code.co_name in (
        "reserve_native_write",
        "finish_native_write",
        "_read_transfer_batch",
        "lookup_native_prefix",
    ):
        counts[frame.f_code.co_name] += 1


threading.setprofile_all_threads(profile)
try:
    main()
finally:
    threading.setprofile_all_threads(None)
    Path("counts.json").write_text(json.dumps(counts))
