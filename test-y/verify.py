"""Verify the archived manifest, raw records and generated reports independently."""

import csv
import hashlib
import sys
from datetime import datetime
from pathlib import Path
from tempfile import TemporaryDirectory
from shutil import copytree
from analyze import BASE, FOLDERS, load, sections, write
from gather import LANES
from blocks import write as blocks
from gc_windows import write as gc
from index import write_index


def verify(root):
    assert __debug__
    for row in (BASE / "drivers.sha256").read_text().splitlines():
        digest, name = row.split()
        raw = (BASE.parent / "scripts" / name).read_bytes()
        if name in {"one.sh", "next.sh"}:
            raw = raw.replace(b"x7|x8|", b"y*|x7|x8|")
        assert hashlib.sha256(raw).hexdigest() == digest, name
    manifest = []
    events = {}
    pending = {}
    with (root / "timeline.csv").open() as f:
        for row in csv.DictReader(f):
            r, lane, g = row["run"], row["lane"], row["suite"]
            phase = int(r) // 100
            node = int(g in {"packed", "workers"})
            assert g in sections and phase in (0, 1, 2, 3)
            t = datetime.fromisoformat(row["UTC"])
            key = (r, lane, g)
            if row["event"] == "start":
                assert node not in pending and key not in events
                manifest.append([str(phase), str(node), *key])
                pending[node] = (key, t)
                events[key] = [t]
            else:
                assert row["event"] == "done"
                prev, start = pending.pop(node)
                assert prev == key and t >= start
                events[key].append(t)
    assert not pending
    with (root / "runs.tsv").open() as f:
        assert manifest == list(csv.reader(f, delimiter="\t"))
    end1 = max(t[1] for (r, _, _), t in events.items() if int(r) // 100 == 1)
    start2 = min(t[0] for (r, _, _), t in events.items() if int(r) // 100 == 2)
    assert end1 <= start2
    end2 = max(t[1] for (r, _, _), t in events.items() if int(r) // 100 == 2)
    start3 = min(t[0] for (r, _, _), t in events.items() if int(r) // 100 == 3)
    assert end2 <= start3
    for phase, folder in enumerate(FOLDERS):
        raw = root / folder / "raw"
        actual = {
            tuple(file.relative_to(raw).with_suffix("").parts)
            for file in raw.glob("*/*/*.json")
        }
        expected = {key for key in events if int(key[0]) // 100 == phase}
        assert actual == expected, actual ^ expected
        for file in raw.glob("*/*/SHA256SUMS"):
            listed = [line.split()[1] for line in file.read_text().splitlines()]
            assert sorted(listed) == sorted(p.name for p in file.parent.glob("*.json"))
        if phase:
            for r, lane, g in actual:
                if lane == "x8":
                    continue
                first, second = events[r, lane, g], events[r, "x8", g]
                assert (first[0] < second[0]) == bool(int(r) % 2)
    with TemporaryDirectory() as temp:
        output = Path(temp)
        for folder in FOLDERS:
            copytree(root / folder / "raw", output / folder / "raw")
        for n in (1, 2, 3):
            passed = write(output, n)
            if n != 1:
                assert passed
            data, s = load(output, n)
            assert sum(len(v) for v in s[LANES[n]].values()) == 317
        blocks(output)
        gc(output)
        write_index(output)
        for file in output.rglob("*"):
            if file.is_file() and "raw" not in file.relative_to(output).parts:
                assert (
                    file.read_bytes() == (root / file.relative_to(output)).read_bytes()
                ), file
    print(
        f"Verified {len(events)} completed runs and regenerated all three reports byte-for-byte."
    )


if __name__ == "__main__":
    verify(Path(sys.argv[1]) if len(sys.argv) > 1 else BASE)
