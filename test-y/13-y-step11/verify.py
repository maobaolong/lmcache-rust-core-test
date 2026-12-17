"""Check source identification, raw coverage, artifacts and reproduction links."""

from pathlib import Path
import hashlib
import json
import re

root = Path(__file__).resolve().parent
raw = root / "raw"


def verify():
    versions = dict(
        line.split() for line in (root / "versions.txt").read_text().splitlines()
    )
    assert len(versions) == 6
    for lane, sha in versions.items():
        assert re.fullmatch(r"[a-f0-9]{40}", sha)
        assert sha in (root / "METHOD.md").read_text()
        tests = (raw / f"{lane}-tests.txt").read_text()
        assert f"{719 if lane == 'base' else 720} passed, 9 skipped" in tests
    assert (raw / "base-parity.txt").read_bytes() == (
        raw / "tuned-parity.txt"
    ).read_bytes()
    assert len((raw / "base-parity.txt").read_text().splitlines()) == 7
    assert len(list(raw.glob("[0-9]*/*/*.json"))) == 6 * 5 + 6 + 5 * 14 + 2 * 18
    for sums in raw.glob("[0-9]*/*/SHA256SUMS"):
        names = set()
        for line in sums.read_text().splitlines():
            digest, name = line.split()
            names.add(name)
            assert (
                hashlib.sha256((sums.parent / name).read_bytes()).hexdigest() == digest
            )
        assert names == {p.name for p in sums.parent.glob("*.json")}
    for group, expected, rows in [
        ("main", 24, 12),
        ("extra", 4, 12),
        ("wide", 14, 8),
        ("engine", 1, 12),
        ("reference", 2, 12),
        ("route", 2, 12),
        ("tail", 4, 3),
        ("smoke", 1, 12),
    ]:
        files = list((raw / group).glob("*/rows.jsonl"))
        assert len(files) == expected, (group, len(files))
        for f in files:
            records = list(map(json.loads, f.read_text().splitlines()))
            assert len(records) == rows and all(v["verified"] for v in records), f
    assert len(list((raw / "server").glob("*/rows.jsonl"))) == 21
    checks = json.loads((raw / "isolation.json").read_text())
    assert all(x["foreign_count"] == x["unknown_count"] == 0 for x in checks.values())
    assert checks["complete"]["verdict"] == "clean"
    for f in root.glob("*.md"):
        for relative in re.findall(r"\]\(([^)]+)\)", f.read_text()):
            if relative.startswith("https://"):
                continue
            assert (root / relative.split("#")[0]).exists(), (f, relative)
    print("All coverage and path checks passed.")


if __name__ == "__main__":
    verify()
