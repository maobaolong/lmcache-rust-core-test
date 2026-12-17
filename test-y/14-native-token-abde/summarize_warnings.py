"""Summarize the H2D pinning warning per server run from the driver's stderr."""

from pathlib import Path
import csv
import sys

out = csv.writer(sys.stdout, lineterminator="\n")
out.writerow(["group", "round", "variant", "protocol", "unpinned_h2d_warnings"])
for group in ("gate", "hashes"):
    for p in sorted(Path(group).glob("*/err")):
        rnd, _, variant = p.parent.name.split("-")
        protocol = None
        for line in p.read_text().splitlines():
            if line.endswith(" start") and line.split()[0].isdigit():
                protocol = line.split()[4]
                n = 0
            if "Unpinned host chunks in a native H2D block transfer" in line:
                assert protocol is not None
                n += 1
            if line.endswith(" end") and line.split()[0].isdigit():
                assert line.split()[4] == protocol
                out.writerow([group, rnd, variant, protocol, n])
                protocol = None
        assert protocol is None
