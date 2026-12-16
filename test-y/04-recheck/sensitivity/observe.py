"""Low-frequency CPU sampling outside the timed process. No process control."""

import os, time
from pathlib import Path

p = Path.cwd()


def read(task):
    try:
        cpu = int(Path(f"/proc/{task}/stat").read_text().split()[38])
        khz = int(
            Path(
                f"/sys/devices/system/cpu/cpu{cpu}/cpufreq/scaling_cur_freq"
            ).read_text()
        )
        return cpu, khz
    except (OSError, ValueError):
        return -1, 0


def target(lane):
    for item in Path("/proc").iterdir():
        if not item.name.isdigit():
            continue
        try:
            if (
                item.stat().st_uid == os.getuid()
                and (item / "cwd").resolve() == p / lane
                and b"/production.py" in (item / "cmdline").read_bytes()
            ):
                return item.name
        except OSError:
            pass
    return None


deadline = time.monotonic() + 2000
print("utc,trial,lane,cpu,kHz", flush=True)
while time.monotonic() < deadline:
    events = (p / "evidence/timeline").read_text().splitlines()
    if (
        any(" 307 " in line and " production done " in line for line in events)
        and sum(" 307 " in line and " production done " in line for line in events) == 2
    ):
        break
    _, trial, lane, kind, event, *_ = events[-1].split()
    if kind == "production" and event == "start":
        pid = target(lane)
        if pid:
            while Path("/proc/" + pid).exists() and time.monotonic() < deadline:
                cpu, khz = read(pid)
                print(f"{time.time():.3f},{trial},{lane},{cpu},{khz}", flush=True)
                time.sleep(0.1)
    time.sleep(0.3)
