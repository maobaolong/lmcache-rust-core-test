#!/usr/bin/env bash
# Collect only benchmark results, excluding build outputs and machine-specific logs.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
dest=${2:?absolute output path}
cd "${1:?build directory}"
mkdir -p "$dest"
tar -cf - worker-check.log extra-workers/evidence/timeline extra-workers/evidence/*/*/{*.json,SHA256SUMS} evidence/timeline evidence/*.txt evidence/*/*/{*.json,SHA256SUMS} server/*/balanced.jsonl server.log confirmation/*/raw.jsonl confirm.log profile.log repeat-packed.log extra-packed/evidence/timeline extra-packed/evidence/*/*/{*.json,SHA256SUMS} pin.log pinned/*.{json,khz} concurrent.log concurrent/*/raw.jsonl server/*/profile/trace.jsonl server/*/profile/*.gz |tar -C "$dest" -xf -
cp probe/coverage.json "$dest/"
mv "$dest/evidence" "$dest/raw"
for group in extra-packed extra-workers; do
    mv "$dest/$group/evidence" "$dest/repeat"
    rmdir "$dest/$group"
    mv "$dest/repeat" "$dest/$group"
done
python3 "$here/workers.py" "$dest"
python3 "$here/server_report.py" "$dest"
python3 "$here/pin_report.py" "$dest"
python3 "$here/contention.py" "$dest"
python3 "$here/diagnostics.py" "$dest"
python3 "$here/score.py" "$dest"
