from pathlib import Path
import json

counts = {}
for inp in ["token", "hash"]:
    for mode in ["engine_driven", "lmcache_driven"]:
        source = Path("probe") / inp / (mode + ".json")
        obj = json.loads(source.read_text())
        counts[inp + "-" + mode] = obj
        is_l = mode == "lmcache_driven"
        native = is_l and inp == "hash"
        assert obj.get("prepare_retrieve", 0) == (0 if is_l else 69)
        assert obj.get("list", 0) == (69 if is_l and not native else 0)
        assert obj.get("RustTransferBatch", 0) == (69 if native else 0)
        for fn in (
            "lookup_native_prefix",
            "_read_transfer_batch",
            "finish_native_read",
        ):
            assert obj.get(fn, 0) == (69 if native else 0)
Path("raw/coverage.json").write_text(json.dumps(counts, indent=2) + "\n")
