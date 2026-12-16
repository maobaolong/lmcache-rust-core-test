#!/usr/bin/env bash
# Start from a clean Linux build root outside any Git repository.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
mkdir "${1:?supply a new build directory}"
cp -R "$here"/../../scripts/. "$1/"
cp "$here"/../03-server/{rpc.py,server.txt,stage.sh} "$1/"
cp "$here"/../04-recheck/profile/{hooks.py,trace.py} "$1/"
cp "$here"/{setup,install,manager,server,confirm,profile,extras,coverage,concurrent,pin,repeat_packed,worker_check}.sh "$1/"
cp "$here"/{coverage_probe.py,concurrent_reads.py,pinned.py,y8.sha,*.patch.gz} "$1/"
cd "$1"
export CUDA_VISIBLE_DEVICES="" NVIDIA_VISIBLE_DEVICES=void
git init --bare -q cache.git
for item in src y8;do
    commit=$(cat "$item.sha")
    git -C cache.git fetch --no-tags --depth=1 https://github.com/maobaolong/LMCache.git "$commit"
    paths=()
    if [[ $item == src ]];then paths=(prototype/native_l1_index);fi
    git -C cache.git archive --prefix="$item/" "$commit" "${paths[@]}"|tar -xf -
done
bash bootstrap-python.sh "$PWD"
bash bootstrap-rust.sh "$PWD"
source env.sh
bash setup.sh
for lane in decode keys frames;do
    gzip -dc "$lane.patch.gz" >"$lane.patch"
    bash install.sh "$lane"
done
bash extras.sh
bash coverage.sh
bash manager.sh >manager.log 2>&1 & main=$!
bash server.sh >server.log 2>&1
bash confirm.sh >confirm.log 2>&1
bash profile.sh >profile.log 2>&1
bash concurrent.sh >concurrent.log 2>&1
wait "$main"
bash pin.sh >pin.log 2>&1
bash repeat_packed.sh >repeat-packed.log 2>&1
bash worker_check.sh >worker-check.log 2>&1
bash "$here/collect.sh" "$PWD" "$PWD/report"
