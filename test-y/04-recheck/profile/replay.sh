#!/usr/bin/env bash
# Run after building the pinned revisions with ../replay.sh.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
cd "${1:?supply the recheck build directory}"
test -f new.ready
for dir in trace variants baseline gc-run; do test ! -e "$dir"; done
cp "$here"/{hooks.py,trace.py,run.sh,compare.sh,experiments.py,variants.sh,gc_server.py,gc_trials.py,gc.sh} .
cp "$here"/../../03-server/rpc.py .
bash compare.sh
bash variants.sh
bash gc.sh
mkdir -p measurements
cp baseline/balanced.jsonl variants/trials.jsonl gc-run/gc.jsonl trace/trace.jsonl measurements/
for f in trace/timeline.client trace/*.server;do
    gzip -n -c "$f" >"measurements/$(basename "$f").gz"
done
python3 "$here/report_server.py" "$PWD/measurements"
