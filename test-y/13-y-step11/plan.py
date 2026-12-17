for r in (1, 2):
    stages = ["base", "select", "scan", "locks", "index", "python"]
    for variant in stages if r == 1 else stages[::-1]:
        for mode in ("hash", "token") if r == 1 else ("token", "hash"):
            print(f"{r}-{variant}-{mode}-L")
