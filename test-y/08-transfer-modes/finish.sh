set -euo pipefail
venv/bin/python collect.py
venv/bin/python report.py
bash probe.sh
venv/bin/python probe_collect.py
sha256sum metrics.csv pairs.csv summary.md tables.md raw/requests.jsonl.gz > verify.sha
echo "PASS $(date -u +%FT%TZ)"
