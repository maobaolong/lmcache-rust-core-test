"""Retest only the small token-write tail. Leave the original series unchanged."""

from pathlib import Path

s = Path("driver.py").read_text()
s = s.replace("for size in SIZES:", "for size in (1,):")
s = s.replace("for workers in (1, 4):", "for workers in (1,):")
s = s.replace("{1: 10, 4: 6, 16: 4}", "{1: 128, 4: 6, 16: 4}")
s = s.replace("marker = w + 8 * j + 1", "marker = j + 1")
assert "marker = j + 1" in s
assert "128, 4: 6" in s and "for workers in (1,):" in s
Path("tail_driver.py").write_text(s)
