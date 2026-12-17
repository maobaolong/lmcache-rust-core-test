#!/usr/bin/env bash
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
dest=${2:?absolute output path}
cd "${1:?build directory}"
mkdir "$dest"
tar -cf - flows/*/out.jsonl probe/*/coverage.json evidence/timeline evidence/*.txt evidence/*/*/{*.json,SHA256SUMS} server/*/balanced.jsonl server.log shm-trace.log shm-trace/*/*/{raw.jsonl,path.json} hash-study.log hash-study/lm-driven.log hash-study/lm-driven/*/balanced.jsonl hash-study/lm-driven/probe/*/coverage.json hash-study/lm-driven/confirmation/*/raw.jsonl hash-study/lm-driven/concurrent/*/raw.jsonl hash-study/lm-driven/parallel.log lm-driven.log lm-driven/*/balanced.jsonl lm-driven/probe/*/coverage.json lm-driven/confirmation/*/raw.jsonl lm-driven/concurrent/*/raw.jsonl lm-driven/parallel.log paired.log paired/evidence/timeline paired/evidence/*/*/{*.json,SHA256SUMS} tails.log tails/*.txt locality.log locality/evidence/timeline locality/evidence/*/*/{*.json,SHA256SUMS} balanced.log balanced/clocks/*.csv balanced/evidence/timeline balanced/evidence/*/*/{*.json,SHA256SUMS} repeat-inline.log extra-inline/evidence/timeline extra-inline/evidence/*/*/{*.json,SHA256SUMS} repeat-production.log extra-production/evidence/timeline extra-production/evidence/*/*/{*.json,SHA256SUMS} pin.log pinned/*.khz pinned/*.json worker_check.log extra-workers/evidence/timeline extra-workers/evidence/*/*/{*.json,SHA256SUMS} confirmation/*/raw.jsonl confirm.log profile.log repeat-packed.log extra-packed/evidence/timeline extra-packed/evidence/*/*/{*.json,SHA256SUMS} concurrent.log concurrent/*/raw.jsonl server/*/profile/trace.jsonl server/*/profile/*.gz |tar -C "$dest" -xf -
mv "$dest/evidence" "$dest/raw"
mv "$dest/extra-packed/evidence" "$dest/repeat"
rmdir "$dest/extra-packed"
mv "$dest/repeat" "$dest/extra-packed"
mv "$dest/extra-workers/evidence" "$dest/other"
rmdir "$dest/extra-workers"
mv "$dest/other" "$dest/extra-workers"
mv "$dest/extra-production/evidence" "$dest/prod"
rmdir "$dest/extra-production"
mv "$dest/prod" "$dest/extra-production"
mv "$dest/extra-inline/evidence" "$dest/inline"
rmdir "$dest/extra-inline"
mv "$dest/inline" "$dest/extra-inline"
for report in lm_times lm_report tails_report locality_report placement pin_report workers verify_paths server_report contention diagnostics score;do
    python3 "$here/$report.py" "$dest"
done
