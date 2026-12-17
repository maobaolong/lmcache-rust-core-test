#!/usr/bin/env bash
set -euo pipefail
output=${1:?supply a fresh absolute output directory}
mkdir "$output"
(cd cpu/evidence;tar cf - server/*/rows.jsonl threads *-parity.txt *-external.jsonl *-tests.txt installed.txt machine.txt timeline */*/*.json */*/SHA256SUMS) | tar xf - -C "$output"
tar cf - environment.txt */*/rows.jsonl */*/counts.json | tar xf - -C "$output"
