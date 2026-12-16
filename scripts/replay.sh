#!/usr/bin/env bash
# From a clean clone, run on a host with the topology documented in METHOD.md.
set -euo pipefail
srcdir=$(cd "$(dirname "$0")" && pwd)
work=${1:?Supply a new directory for the rerun}
mkdir "$work"
cp -R "$srcdir"/. "$work/"
cd "$work"
export CUDA_VISIBLE_DEVICES="" NVIDIA_VISIBLE_DEVICES=void
bash bootstrap-python.sh "$PWD"
bash bootstrap-rust.sh "$PWD"
source env.sh
bash prepare.sh step7 line1 line2 pr62 initial intermediate dense x8 x3 x4 x5 x6 x7
bash lintcpu.sh x8
for n in 3 4 5 6 7 8;do bash check-stage.sh "$n";done
bash allocations.sh
bash prefetch-probe.sh
run_node() {
    local phase=$1 node=$2 file=$3
    while read -r pass numa run implementation suite;do
        if [[ $pass == "$phase" && $numa == "$node" ]];then
            bash "$file" "$implementation" "$run" "$suite" </dev/null
        fi
    done < runs.tsv
}
for phase in 1 2;do
    run_node "$phase" 1 next.sh & other=$!
    run_node "$phase" 0 one.sh
    wait "$other"
done
python organize.py evidence results "$(dirname "$srcdir")"
python verify.py results
