#!/usr/bin/env bash
# Use a new Linux directory outside the checkout.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
mkdir "${1:?supply a new build root}"
cp "$here"/../../scripts/{bootstrap-python.sh,bootstrap-rust.sh,requirements.txt,env.sh,build.sh} "$1/"
cp "$here"/../03-server/server.txt "$here"/../05-y-step9/frames.patch.gz "$1/"
cp "$here"/{driven.py,one.sh,series.sh,schedule.sh,long.sh,probe.py,probe.sh,compile.sh,repeat.sh,collect.py,report.py} "$1/"
cd "$1"
export CUDA_VISIBLE_DEVICES="" NVIDIA_VISIBLE_DEVICES=void
git init -q --bare cache.git
base=bac1199e7b969ba7e966398c68b2906c000c2d10
git -C cache.git fetch --no-tags --depth=1 https://github.com/maobaolong/LMCache.git "$base"
git -C cache.git archive --prefix=y8/ "$base" | tar xf -
bash bootstrap-python.sh "$PWD"
bash bootstrap-rust.sh "$PWD"
bash compile.sh
bash schedule.sh &
main=$!
bash probe.sh
bash long.sh token 8-15 > results/token-long.log 2>&1 &
token=$!
bash long.sh hash 64-71 > results/hash-long.log 2>&1 &
hash=$!
wait "$main"
bash repeat.sh > results/recheck.log 2>&1
wait "$token"
wait "$hash"
python3 collect.py
python3 report.py
