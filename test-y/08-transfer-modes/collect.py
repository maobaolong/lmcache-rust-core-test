"""Validate the traces and CLI evidence, then keep only reproducible data."""

import csv
import gzip
import json
import re
from pathlib import Path

assert __debug__
raw = Path("raw")
raw.mkdir(exist_ok=True)
root = Path("results")
timeline = Path("timeline").read_text().splitlines()
assert len(timeline) == 29 and timeline[-1].startswith("PASS")
metadata = []
records = []
last_end = 0
for line in timeline[:-1]:
    date, folder, order, *rest = line.split()
    path = Path(folder)
    phase, mode, trial = path.name.split("-")
    assert order == ("EL" if int(trial) % 2 == 0 else "LE")
    assert (path / "done").exists()
    stderr = (path / "err").read_text()
    assert "Traceback" not in stderr
    times = re.findall(r"^(\d+) (\w+) (\w+) (start|end)$", stderr, re.M)
    rows = [json.loads(t) for t in (path / "out.jsonl").read_text().splitlines()]
    assert len(times) == (12 if phase == "single" else 8) and len(rows) * 2 == 3 * len(
        times
    )
    for j in range(0, len(times), 2):
        t, backend, protocol, action = times[j]
        end, b2, p2, action2 = times[j + 1]
        assert (
            action == "start" and action2 == "end" and (backend, protocol) == (b2, p2)
        )
        assert int(end) > int(t) >= last_end
        last_end = int(end)
        name = f"{backend}-{j // 4}-{protocol}"
        data = json.loads((path / (name + ".status")).read_text())
        sm = data["storage_manager"]
        l1 = sm["l1_managers"]["test"]
        assert (
            data["is_healthy"]
            and data["hash_algorithm"] == "blake3"
            and data["chunk_size"] == 8
        )
        assert l1["is_healthy"] and l1["backend"] == "dram"
        assert l1.get("implementation", "python") == (
            "python" if backend == "python" else "rust"
        )
        implementation = "rust" if backend == "full" else "python"
        for component in (sm, sm["store_controller"], sm["prefetch_controller"]):
            assert component.get("implementation", "python") == implementation
        assert (
            sm["l1_eviction_controller"].get("eviction_implementation", "python")
            == implementation
        )
        log = (path / (name + ".log")).read_text()
        assert "ERROR:" not in log and "Traceback" not in log, name
        assert (
            f"engine modules: {protocol}_transfer(" in log
            and "gRPC cache server (aio)" in log
        )
        assert ("shm-backed" in log) == (protocol == "lmcache_driven")
        triple = rows[3 * (j // 2) : 3 * (j // 2 + 1)]
        assert [r["chunks"] for r in triple] == [4, 128, 512]
        for r in triple:
            assert (r["protocol"], r["backend"], r["mode"]) == (protocol, backend, mode)
            records.append(dict(phase=phase, round=int(trial), **r))
        metadata.append(
            [
                date,
                phase,
                mode,
                trial,
                order,
                j // 2,
                backend,
                protocol,
                t,
                end,
                l1.get("implementation", "python"),
                implementation,
                "aio",
                *rest[-3:],
            ]
        )
assert len(metadata) == 136
with (raw / "servers.csv").open("w") as out:
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(
        "block_start_utc phase input round order position backend protocol start_ns end_ns l1 storage_and_policies grpc load1 load5 load15".split()
    )
    writer.writerows(metadata)
payload = "".join(json.dumps(r, separators=(",", ":")) + "\n" for r in records).encode()
(raw / "requests.jsonl.gz").write_bytes(gzip.compress(payload, mtime=0))
(raw / "installed.txt").write_bytes(Path("evidence/installed.txt").read_bytes())
lines = Path("evidence/machine.txt").read_text().splitlines()[1:]
assert "2.11.0+cpu None" in lines
(raw / "machine.txt").write_text(
    "\n".join(s for s in lines if not s.startswith(("Flags:", "Vulnerability "))) + "\n"
)
print(len(records), "cells,", len(metadata), "sequential Servers")
