#!/usr/bin/env bash
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
mkdir "${1:?give an unused Linux work directory}"
cp "$here"/../../scripts/{env.sh,build.sh,bootstrap-python.sh,bootstrap-rust.sh,requirements.txt} "$1/"
cp "$here"/../03-server/server.txt "$1/"
cp "$here"/{compile.sh,run.sh,one.sh,paired.py,probe.py,probe.sh,probe_collect.py,collect.py,report.py,breakdown.py,finish.sh} "$1/"
cd "$1"
export CUDA_VISIBLE_DEVICES="" NVIDIA_VISIBLE_DEVICES=void
git init -q --bare cache.git
rev=bac1199e7b969ba7e966398c68b2906c000c2d10
git -C cache.git fetch --no-tags --depth=1 https://github.com/maobaolong/LMCache.git "$rev"
git -C cache.git archive --prefix=y8/ "$rev" | tar xf -
touch source.ready
bash compile.sh
bash run.sh >timeline
bash finish.sh
venv/bin/python breakdown.py
