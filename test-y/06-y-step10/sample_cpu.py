"""Observe a separate benchmark process. No hooks in the timed interpreter."""
import csv
import os
from pathlib import Path
import subprocess
import sys
import time

# The unmodified job driver invokes numactl, which execs python in place.
lane, trial, suite = sys.argv[1:]
job = subprocess.Popen(["bash", "one.sh", lane, trial, suite])
children = Path(f"/proc/{job.pid}/task/{job.pid}/children")
os.sched_setaffinity(0, {52})
with open(f"clocks/{trial}-{lane}.csv", "w") as fp:
    writer = csv.writer(fp, lineterminator="\n")
    writer.writerow(["monotonic_ns", "cpu", "scaling_khz", "user_ticks", "system_ticks"])
    while job.poll() is None:
        try:
            for pid in children.read_text().split():
                proc = Path("/proc") / pid
                cmd = (proc / "cmdline").read_bytes()
                if b"/driver/production.py" not in cmd:
                    continue
                stat = (proc / "stat").read_text().rsplit(")", 1)[1].split()
                cpu = int(stat[36])  # stat field 39, indexed from field 3
                if cpu not in range(8, 40):
                    continue
                freq = Path(f"/sys/devices/system/cpu/cpu{cpu}/cpufreq/scaling_cur_freq")
                writer.writerow([time.monotonic_ns(), cpu, int(freq.read_text()), stat[11], stat[12]])
        except (FileNotFoundError, ProcessLookupError):
            pass
        time.sleep(0.025)
sys.exit(job.returncode)
