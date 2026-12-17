"""Check Server selections and logs before archiving measurements."""

import csv
import gzip
import json
import re
from pathlib import Path

raw = Path("raw")
raw.mkdir(exist_ok=True)
servers = []
records = []
done = []
for line in Path("timeline").read_text().splitlines():
    if line.startswith("PASS"):
        continue
    date, location, order, *load = line.split()
    path = Path(location)
    if not (path / "done").exists():
        continue
    assert path not in done
    done.append(path)
    trial, mode, backend = path.name.split("-")
    assert order == ("EL" if int(trial) % 2 == 0 else "LE")
    err = (path / "err").read_text()
    assert "Traceback" not in err
    stamps = re.findall(r"^(\d+) (\d+) (\w+) (\w+) (\w+) (start|end)$", err, re.M)
    assert len(stamps) == 4, stamps
    rows = list(map(json.loads, (path / "rows.jsonl").read_text().splitlines()))
    cells = 3 if backend == "rust" else 6
    assert len(rows) == 2 * cells
    for index, code in enumerate(order):
        protocol = {"E": "engine_driven", "L": "lmcache_driven"}[code]
        start, end = stamps[2 * index : 2 * index + 2]
        assert start[1:5] == end[1:5] == (trial, mode, backend, protocol)
        assert start[-1] == "start" and end[-1] == "end"
        prefix = path / f"{mode}-{backend}-{trial}-{protocol}"
        status = json.loads(prefix.with_suffix(".status").read_text())
        assert (
            status["is_healthy"]
            and status["chunk_size"] == 256
            and status["hash_algorithm"] == "blake3"
        )
        sm = status["storage_manager"]
        l1 = sm["l1_managers"]["test"]
        assert l1["backend"] == "dram" and l1["is_healthy"]
        pool = l1.get("implementation", "python")
        assert pool == ("python" if backend == "python" else "rust")
        policies = "rust" if backend == "full" else "python"
        for part in (sm, sm["store_controller"], sm["prefetch_controller"]):
            assert part.get("implementation", "python") == policies
        assert (
            sm["l1_eviction_controller"].get("eviction_implementation", "python")
            == policies
        )
        log = prefix.with_suffix(".log").read_text()
        assert "Traceback" not in log and "ERROR:" not in log, prefix
        assert (
            "gRPC cache server (aio)" in log
            and f"engine modules: {protocol}_transfer(" in log
        )
        servers.append(
            [
                date,
                trial,
                mode,
                backend,
                order,
                protocol,
                start[0],
                end[0],
                pool,
                policies,
                "aio",
                *load,
            ]
        )
        for row in rows[cells * index : cells * (index + 1)]:
            assert (row["round"], row["phase"], row["backend"], row["protocol"]) == (
                int(trial),
                mode,
                backend,
                protocol,
            )
            records.append(row)
print(
    len(servers),
    "servers",
    len(records),
    "cells",
    sum(len(lane) for r in records for lane in r["samples"]),
    "verified reads",
)
if len(done) == 24:
    with (raw / "servers.csv").open("w") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(
            "block_start_utc round input backend order protocol start_ns end_ns l1 policies grpc load1 load5 load15".split()
        )
        w.writerows(servers)
    payload = "".join(
        json.dumps(r, separators=(",", ":")) + "\n" for r in records
    ).encode()
    (raw / "requests.jsonl.gz").write_bytes(gzip.compress(payload, mtime=0))
