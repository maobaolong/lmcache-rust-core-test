"""Keep the original benchmark cases separate from the extra tuning pass."""

import sys

for r in (1, 2):
    variants = ["base", "select", "scan", "locks", "index", "tuned", "python"]
    if r == 2:
        variants.reverse()
    suite = sys.argv[1]
    for v in variants:
        if suite == "extra":
            if v == "tuned":
                for mode in ("hash", "token") if r == 1 else ("token", "hash"):
                    print(f"{r}-{v}-{mode}-L")
        elif suite == "wide":
            print(f"{r}-{v}-hash-L")
