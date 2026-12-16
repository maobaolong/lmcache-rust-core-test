#!/usr/bin/env bash
# Linux with NUMA support. Never reuse an existing evidence directory.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
mkdir "${1:?use a fresh work directory}"
cp -R "$here"/../../scripts/. "$1/"
cp "$here"/{old.sha,new.sha,plan.tsv,main.sh} "$1/"
cp "$here"/../03-server/{rpc.py,server.txt} "$1/"
cp "$here"/profile/{run.sh,hooks.py,trace.py} "$1/"
cd "$1"
export CUDA_VISIBLE_DEVICES="" NVIDIA_VISIBLE_DEVICES=void
sed -i 's/x7|x8|/old|x7|x8|/' one.sh next.sh
bash bootstrap-python.sh "$PWD"
bash bootstrap-rust.sh "$PWD"
source env.sh
bash prepare.sh line1 line2 old new
uv pip install --python "$PYO3_PYTHON" --target "$p/extra" -r server.txt
bash main.sh
python "$here/check.py" "$p/evidence" "$p/report"
