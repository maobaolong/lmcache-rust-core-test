#!/usr/bin/env bash
# From this directory, use a new work directory on a Linux x86_64 machine.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
scripts="$here/../../scripts"
mkdir "${1:?pass an unused directory}"
cd "$1"
work=$PWD
cp "$scripts"/{requirements.txt,env.sh} "$here"/{rpc.py,probe.py,adapter.py,packed.py,stage.sh,optin.sh,report.py} "$here/../extra.py" .
mkdir tmp evidence
git init -q --bare repo.git
while read -r lane sha; do
  git --git-dir=repo.git fetch --depth=1 https://github.com/maobaolong/LMCache.git "$sha"
  git --git-dir=repo.git archive --prefix="$lane/" "$sha" | tar xf -
done < "$here/commits.txt"
bash "$scripts/bootstrap-python.sh" "$work"
bash "$scripts/bootstrap-rust.sh" "$work"
source env.sh
bash "$scripts/build.sh" s3 s7 s8
uv pip install --python "$PYO3_PYTHON" --target "$p/extra" -r "$here/server.txt"
run_case() (
  lane=$1 out=$2 driver=$3 count=$4
  sizes=4,128,512
  if [[ $out == small ]]; then sizes=4; fi
  shift 4
  cd "$lane"
  export PYTHONPATH="$PWD:$p/extra"
  taskset -c 44-51 python "../$driver.py" "$count" "$sizes" "$@" > "../$out.jsonl"
)
run_case s3 s3 probe 45 python rust rust python python rust
for lane in s7 s8; do
  run_case "$lane" "$lane" probe 45 python rust full full rust python python rust full
done
run_case s8 formal rpc 55 python rust full full python rust rust full python python full rust rust python full full rust python
run_case s8 small rpc 500 python rust full full python rust rust full python python full rust rust python full full rust python
python report.py > tables.md
bash optin.sh
uv pip install --python "$PYO3_PYTHON" --target "$p/plugin" --no-deps pytest-asyncio==1.5.0
(
  cd s8
  export PYTHONPATH="$PWD:$p/plugin:$p/extra"
  taskset -c 52-55 python ../adapter.py
  taskset -c 52-55 python ../extra.py
)
for n in 8 7 3; do bash stage.sh "$n" "s$n"; done
