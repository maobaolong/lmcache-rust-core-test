"""Read the independent LMCache-driven CLI runs using the same statistics."""
from pathlib import Path
import sys
import json
from score import HERE, LABELS
import server_report
import contention


def run(base, packed=False):
    folder = base / "lm-driven"
    for lane in LABELS:
        path = folder / "probe" / lane / "coverage.json"
        counts = json.loads(path.read_text())
        if packed:
            for method in ("lookup", "lookup_native_prefix", "_read_transfer_batch", "finish_native_read", "touch_native_batch"):
                assert counts[method] == 30
            assert not counts.get("compute_packed_chunk_hashes")
        else:
            assert counts["lookup"] == counts["compute_packed_chunk_hashes"] == 30
            assert counts["resolve_obj_keys"] == 33 and not counts.get("prepare_native")
        assert not counts.get("lookup_tokens")
    for f in [*folder.glob("*/balanced.jsonl"), *folder.glob("confirmation/*/raw.jsonl")]:
        for line in f.read_text().splitlines():
            row = json.loads(line)
            assert row["drain_ms"] >= 0 and not row["staging"]
    server_report.run(folder, shm=True)
    contention.report(folder)
    p = folder / "concurrent.md"
    s = p.read_text().replace("(concurrent_reads.py)", "(../lm_parallel.py)")
    s = s.replace("Shared client with four callers", "LMCache-driven CPU SHM · four callers")
    s = s.replace("correctness checks between", "destination clears and correctness checks between")
    if packed:
        s = s.replace("(../lm_parallel.py)", "(../../lm_parallel.py)")
    p.write_text(s)
    if not packed:
        run(base / "hash-study", packed=True)


if __name__ == "__main__":
    run(Path(sys.argv[1]) if len(sys.argv)>1 else HERE)
