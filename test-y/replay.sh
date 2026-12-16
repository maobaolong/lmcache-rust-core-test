#!/usr/bin/env bash
# Run from a clean test-y checkout on a matching Linux/NUMA machine.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
work=${1:?Provide a new directory for all builds and measurements}
mkdir "$work"
cp -R "$here"/../scripts/. "$work/"
cp "$here"/{y*.sha,extra.py,extra.sh,diagnose.sh,adapter.py,adapter.sh,server.py,server.sh,drivers.sha256,runs.tsv} "$work/"
cd "$work"
export CUDA_VISIBLE_DEVICES="" NVIDIA_VISIBLE_DEVICES=void
sed -i 's/x7|x8|/y*|x7|x8|/' one.sh next.sh
sha256sum -c drivers.sha256
bash bootstrap-python.sh "$PWD"
bash bootstrap-rust.sh "$PWD"
source env.sh
bash prepare.sh line1 line2 x8 y3 y4 y5 y6 y7 y8 y3w y4w y5w y6w y7w y8w
test "$(git -C cache.git rev-parse "$(cat y7.sha)^{tree}")" = "$(git -C cache.git rev-parse "$(cat x8.sha)^{tree}")"
bash lintcpu.sh y7
for n in 3 4 5 6 7;do bash check-stage.sh "$n" "y$n";done
uv pip install --target "$p/plugin" pydantic==2.14.4 pydantic-core==2.50.5 \
    annotated-types==0.8.0 typing-extensions==4.16.0 typing-inspection==0.4.5
bash lintcpu.sh y8
bash check-stage.sh 8 y8
bash extra.sh x8 y8
bash adapter.sh y8 x8
bash server.sh
for n in 3 4 5 6 7 8;do
    v="y${n}w"
    if ((n >= 7));then bash lintcpu.sh "$v";fi
    cp "evidence/test$n.txt" "original$n.txt"
    bash check-stage.sh "$n" "$v"
    mv "evidence/test$n.txt" "evidence/$v.txt"
    mv "original$n.txt" "evidence/test$n.txt"
done
bash adapter.sh y7w y8w
bash extra.sh y8w
sed -e 's|/y8|/y8w|g' -e 's/server.txt/y8w-server.txt/g' server.sh >server-final.sh
bash server-final.sh

run_node() {
    local step=$1 node=$2 driver=$3
    while read -r phase numa run lane suite;do
        if [[ $phase == "$step" && $numa == "$node" ]];then
            bash "$driver" "$lane" "$run" "$suite" </dev/null
        fi
    done < runs.tsv
}
for round in 1 2 3;do
    (
        if [[ $round == 1 ]];then run_node 0 1 next.sh;fi
        run_node "$round" 1 next.sh
    ) & aux=$!
    if [[ $round == 1 ]];then run_node 0 0 one.sh;fi
    run_node "$round" 0 one.sh
    wait "$aux"
    python "$here/gather.py" evidence results
    python "$here/analyze.py" results --stage "$round"
done
python "$here/blocks.py" results
python "$here/gc_windows.py" results
python "$here/index.py" results
python "$here/verify.py" results
