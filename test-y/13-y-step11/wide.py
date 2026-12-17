"""Make the same KV payload span 16 times more keys for the scan threshold test."""

from pathlib import Path

s = Path("driver.py").read_text()
for old, new in [
    ("size_gb=4.0", "size_gb=8.0"),
    ("CHUNK = 256", "CHUNK = 16"),
    ("SIZES = (1, 4, 16)", "SIZES = (128, 512)"),
    ("{1: 16, 4: 8, 16: 4}", "{128: 8, 512: 4}"),
    ("{1: 5, 4: 3, 16: 2}", "{128: 3, 512: 2}"),
    ("{1: 10, 4: 6, 16: 4}", "{128: 6, 512: 4}"),
]:
    assert old in s, old
    s = s.replace(old, new)
Path("many.py").write_text(s)
