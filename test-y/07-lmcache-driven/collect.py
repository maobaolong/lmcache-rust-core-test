"""Keep all timestamps and a small, verifiable subset of CLI status and logs."""

import csv
import gzip
import json
import re
import shutil
from pathlib import Path


def impl(obj):
    return obj.get("implementation", "python")


target = Path("raw")
target.mkdir(exist_ok=True)
for p in Path("evidence").glob("*.txt"):
    if p.name == "installed.txt":
        shutil.copyfile(p, target / p.name)
    if p.name == "machine.txt":
        lines = p.read_text().splitlines()
        (target / p.name).write_text(
            "\n".join(
                x for x in lines[1:] if not x.startswith(("Flags:", "Vulnerability "))
            )
            + "\n"
        )
items = []
backends = []
for p in sorted(Path("results").glob("*.log")):
    assert p.read_text().splitlines()[-1].startswith("PASS")
    (target / p.name).write_text(re.sub(r" \d+/\d+ \d+\n", "\n", p.read_text()))
for phase in ("results", "probe"):
    for p in sorted(Path(phase).rglob("out.jsonl")):
        directory = p.parent
        for line in p.read_text().splitlines():
            item = json.loads(line)
            name = directory.relative_to(phase).as_posix()
            if phase == "probe":
                name = "probe/" + name
            items.append({"group": name, **item})
        for file in sorted(directory.glob("*.status")):
            status = json.loads(file.read_text())
            sm = status["storage_manager"]
            l1 = sm["l1_managers"]["test"]
            log = file.with_suffix(".log").read_text()
            assert status["is_healthy"] and status["chunk_size"] == 8
            assert "shm-backed" in log and "gRPC cache server (aio)" in log
            errors = [x for x in log.splitlines() if "ERROR:" in x]
            assert all("Cannot serve the fd channel" in e for e in errors), errors
            expected = "rust" if file.name.startswith("full") else "python"
            assert (
                impl(sm)
                == impl(sm["store_controller"])
                == impl(sm["prefetch_controller"])
                == expected
            )
            assert (
                sm["l1_eviction_controller"].get("eviction_implementation", "python")
                == expected
            )
            assert impl(l1) == ("python" if file.name.startswith("python") else "rust")
            backends.append(
                [
                    name,
                    file.stem,
                    impl(l1),
                    impl(sm),
                    impl(sm["store_controller"]),
                    impl(sm["prefetch_controller"]),
                    expected,
                    "aio",
                    "cpu_shm",
                    len(errors),
                ]
            )
        if phase == "probe":
            shutil.copyfile(
                directory / "path.json", target / (directory.name + ".json")
            )
with (target / "servers.csv").open("w") as f:
    out = csv.writer(f, lineterminator="\n")
    out.writerow(
        [
            "group",
            "server",
            "pool",
            "storage",
            "store",
            "prefetch",
            "eviction",
            "grpc",
            "transport",
            "fd_channel_warnings",
        ]
    )
    out.writerows(backends)
with (target / "samples.jsonl.gz").open("wb") as out:
    out.write(
        gzip.compress(
            (
                "".join(json.dumps(d, separators=(",", ":")) + "\n" for d in items)
            ).encode(),
            mtime=0,
        )
    )
print("Collected", len(items), "cells from", len(backends), "servers")
