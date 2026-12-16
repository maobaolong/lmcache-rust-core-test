"""Copy completed jobs without changing their JSON or remote checksum records."""

import csv
import shutil
import sys
from pathlib import Path

FOLDERS = ["controls", "01-split", "01-y-step7", "02-y-step8"]
BASE = Path(__file__).resolve().parent


def gather(source, out, complete=True):
    out.mkdir(exist_ok=True, parents=True)
    jobs, done = {}, set()
    with (out / "timeline.csv").open("w") as timeline:
        log = csv.writer(timeline, lineterminator="\n")
        log.writerow(
            ["UTC", "run", "lane", "suite", "event", "load1", "load5", "load15"]
        )
        for line in (source / "timeline").read_text().splitlines():
            stamp, run, lane, suite, event, *load = line.split()
            job = run, lane, suite
            assert len(load) == 3
            log.writerow([stamp, *job, event, *load])
            if event == "start":
                assert job not in jobs
                phase = int(run) // 100
                node = int(suite in ("workers", "packed"))
                jobs[job] = (phase, node, *job)
            else:
                assert event == "done" and job in jobs and job not in done, line
                done.add(job)
    if complete:
        assert jobs.keys() == done, jobs.keys() ^ done
        assert {
            tuple(str(p.relative_to(source).with_suffix("")).split("/"))
            for p in source.glob("*/*/*.json")
        } == done
    with (out / "runs.tsv").open("w") as f:
        for key, row in jobs.items():
            if key not in done:
                continue
            phase, node, run, lane, suite = row
            dst = out / FOLDERS[phase] / "raw" / run / lane
            dst.mkdir(parents=True, exist_ok=True)
            for name in (suite + ".json", "SHA256SUMS"):
                shutil.copyfile(source / run / lane / name, dst / name)
            print(*row, file=f, sep="\t")
    for name in source.glob("*.txt"):
        shutil.copyfile(name, out / name.name)


if __name__ == "__main__":
    gather(Path(sys.argv[1]), Path(sys.argv[2]), "--partial" not in sys.argv)

LANES = {1: "y7", 2: "y7w", 3: "y8w"}
ROUNDS = {1: "1a", 2: "1b", 3: "2"}
