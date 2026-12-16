"""Run from a full LMCache git repo after fetching the pinned commits."""

import ast
import subprocess
from pathlib import Path

here = Path(__file__).resolve().parent


def g(*args):
    return subprocess.check_output(["git", *args], text=True).strip("\n")


def apis(s):
    r = {}

    def add(p, ns):
        for n in ns:
            if isinstance(n, ast.ClassDef):
                add(n.name + ".", n.body)
            elif isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and (
                not n.name.startswith("_") or n.name == "__init__"
            ):
                r[p + n.name] = [
                    ast.dump(i) if i else "-"
                    for i in (n.args, n.returns, *n.decorator_list)
                ]

    add("", ast.parse(s).body)
    return r


def rev(k):
    parent = here if k.startswith("y") else here.parent / "scripts"
    return (parent / (k + ".sha")).read_text().strip()


base = "80ba14ac118f5303c10dfba9d68e6df9454bcd19"
assert g("rev-parse", rev("y7") + "^{tree}") == g("rev-parse", rev("x8") + "^{tree}")
prev = base
for n in range(3, 9):
    sha = rev("y" + str(n))
    assert g("rev-parse", sha + "^") == prev
    assert "Signed-off-by:" in g(
        "show", "-s", "--format=%(trailers:key=Signed-off-by)", sha
    )
    prev = sha


def changed(k):
    return g(
        "diff",
        "--no-renames",
        "--name-only",
        "--diff-filter=MDT",
        base,
        rev(k),
        "--",
        "lmcache/",
    ).splitlines()


assert not changed("y7") and not changed("y7w")
for n in range(3, 9):
    sha = rev(f"y{n}w")
    assert g("rev-parse", sha + "^") == rev(f"y{n}")
    if n > 3:
        assert g("rev-parse", sha + "^2") == rev(f"y{n - 1}w")
    assert "Signed-off-by:" in g(
        "show", "-s", "--format=%(trailers:key=Signed-off-by)", sha
    )

for f in changed("y8w"):
    assert "/l1_manager/" not in f and not f.endswith(("/api.py", "/internal_api.py"))
    before = apis(g("show", base + ":" + f))
    after = apis(g("show", rev("y8w") + ":" + f))
    assert before == after, f
    print(f, len(before), "unchanged public signatures and decorator lists")
