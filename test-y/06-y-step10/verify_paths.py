"""Ensure automatic activation, correct cleanup and identical differential responses."""

from pathlib import Path
import json
import sys

root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent
reference = None
for lane in ("y9", "batch", "native"):
    trace = json.loads((root / "probe" / lane / "coverage.json").read_text())
    assert trace["lookup"] == 30
    assert trace["resolve_obj_keys"] == (66 if lane == "y9" else 6)
    assert trace.get("compute_packed_chunk_hashes", 0) == (
        0 if lane == "native" else 30
    )
    assert trace.get("lookup_tokens", 0) == (30 if lane == "native" else 0)
    for method in (
        "lookup_native_prefix",
        "prepare_native",
        "read_native_batch",
        "_finish_inline",
        "touch_native_batch",
    ):
        assert trace.get(method, 0) == (0 if lane == "y9" else 30)
    flows = [
        json.loads(line)
        for line in (root / "flows" / lane / "out.jsonl").read_text().splitlines()
    ]
    assert len(flows) == 12 and len({r["case"] for r in flows}) == 12
    assert all(r["remaining"] == [0, 0, 0] for r in flows[:-1])
    assert flows[-1] == {"case": "past-hits-response", "success": False, "locks": 0}
    if reference is None:
        reference = flows
    assert flows == reference
    print(lane, "30 diagnostic reads and 12 lifecycle scenarios passed")
