#!/usr/bin/env bash
# New build directory outside any Git checkout.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
mkdir "${1:?supply an unused directory}"
cp -R "$here"/../../scripts/. "$1/"
cp "$here"/../03-server/{rpc.py,server.txt,stage.sh} "$1/"
cp "$here"/../04-recheck/profile/trace.py "$1/"
cp "$here"/../07-lmcache-driven/probe.py "$1/"
cp "$here"/{setup,install,session_parity,manager,server,confirm,profile,extras,checkpath,flows,concurrent,pin,worker_check,lm_trace,lm_probe,lm_hash,lm_driven,lm_parallel,paired,tails,locality,balanced,repeat_inline,repeat_production,repeat_packed}.sh "$1/"
cp "$here"/{lm_driven.py,lm_parallel.py,tails.py,sample_cpu.py,api_parity.py,session_parity.py,pinned.py,hooks.py,flows.py,coverage_probe.py,concurrent_reads.py,y9.sha,*.patch.gz} "$1/"
cd "$1"
export CUDA_VISIBLE_DEVICES="" NVIDIA_VISIBLE_DEVICES=void
git init --bare -q cache.git
for item in src y9;do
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
bash stage.sh 8 y9 >y9-test.log 2>&1
cp evidence/test8.txt evidence/y9.txt
for lane in batch native;do
    gzip -dc "$lane.patch.gz" >"$lane.patch"
    bash install.sh "$lane"
done
bash checkpath.sh y9 batch native
bash flows.sh y9 batch native
bash session_parity.sh
python api_parity.py >evidence/api-parity.txt
sha256sum {y9,batch,native}/lmcache/v1/distributed/_rust_core*so >evidence/extensions.txt
bash manager.sh >manager.log 2>&1 & main=$!
bash server.sh >server.log 2>&1
bash confirm.sh >confirm.log 2>&1
bash profile.sh >profile.log 2>&1
bash concurrent.sh >concurrent.log 2>&1
bash extras.sh
bash pin.sh >pin.log 2>&1
wait "$main"
bash repeat_production.sh >repeat-production.log 2>&1
bash locality.sh >locality.log 2>&1 & control=$!
bash repeat_inline.sh >repeat-inline.log 2>&1
bash balanced.sh >balanced.log 2>&1
wait "$control"
bash tails.sh >tails.log 2>&1
bash repeat_packed.sh >repeat-packed.log 2>&1
bash worker_check.sh >worker_check.log 2>&1
bash paired.sh >paired.log 2>&1 & pairs=$!
bash lm_probe.sh
bash lm_hash.sh >hash-study.log 2>&1 & hashes=$!
bash lm_driven.sh >lm-driven.log 2>&1
bash lm_parallel.sh >lm-driven/parallel.log 2>&1
wait "$pairs"
wait "$hashes"
bash lm_trace.sh >shm-trace.log 2>&1
bash "$here/collect.sh" "$PWD" "$PWD/report"
