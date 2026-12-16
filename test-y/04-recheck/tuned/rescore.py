"""Use the same controls and a fresh matched old/new sweep. Never pool trial IDs."""

import sys
from pathlib import Path
from tempfile import TemporaryDirectory
import shutil

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import check


def rescore(root):
    parent = root.parent
    check.names.update(new="Tuned (line1)", before="First pass (line1)")
    check.REFS.insert(1, "before")
    data = check.collect((root / "raw").glob("*/*/*.json"))
    prior = check.collect((parent / "raw").glob("*/*/*.json"))
    data["before"] = prior["new"]
    for k in ("python", "line2"):
        assert data[k] == prior[k]
    for key in ("new", "old"):
        assert set(data[key]) == set(prior[key])
        for suite, rows in data[key].items():
            assert rows.keys() == prior[key][suite].keys()
    check.results(data, root)


if __name__ == "__main__":
    if len(sys.argv) == 1:
        rescore(HERE)
    else:
        primary, tuned, report = map(Path, sys.argv[1:])
        with TemporaryDirectory() as temp:
            p = Path(temp)
            first = (primary / "timeline").read_text().splitlines()
            controls = [line for line in first if int(line.split()[1]) < 100]
            (p / "timeline").write_text(
                "\n".join(controls) + "\n" + (tuned / "timeline").read_text()
            )
            for d in list(primary.iterdir()) + list(tuned.iterdir()):
                if (
                    d.is_dir()
                    and d.name.isdigit()
                    and ((int(d.name) < 100) == (d.parent == primary))
                ):
                    shutil.copytree(d, p / d.name)
            for name in ("machine.txt", "installed.txt"):
                shutil.copyfile(primary / name, p / name)
            check.jobs(p, report, False)
        rescore(report)
