#!/usr/bin/env bash
# Run on an allocated Linux GPU host. Start from a clean copy of this directory.
set -euo pipefail
: "${OWNER:?set the GPU account email}"
: "${GPU_INDEX:?set the allocated physical GPU ordinal}"
: "${CONTAINER:?set a unique container name}"
: "${SOURCE:?path to the local LMCache git repository}"
export OWNER GPU_INDEX CONTAINER
base=$(cat base)
head=$(cat prsha)
git -C "$SOURCE" merge-base --is-ancestor "$base" "$head"
mkdir home
git -C "$SOURCE" archive --prefix=src/ "$base" | tar xf -
git -C "$SOURCE" archive --prefix=delta/ "$head" -- \
    lmcache/v1/multiprocess/object_group_transfer/direct_copy.py \
    tests/v1/multiprocess/object_group_transfer/test_direct_{transfer_dispatch,copy_planner_gpu}.py | tar xf -
bash runtime.sh
trap 'docker stop -t 5 "$CONTAINER" >/dev/null' EXIT
inside(){ docker exec "$CONTAINER" bash -c "$1"; }
inside 'bash build.sh >build.log 2>&1'
inside 'source env.sh; uv pip install --python "$PYO3_PYTHON" --target /bench/plugins --no-deps pytest-asyncio==1.5.0 pytest-mock==3.17.0 pytest-timeout==2.4.0 pytest-xdist==3.9.0 pytest-rerunfailures==16.7 execnet==2.1.2 hypothesis==6.177.0 sortedcontainers==2.4.0'
inside 'bash prepare.sh'
inside 'bash run.sh smoke 1 1 >smoke.log 2>&1'
echo 'Check exclusive GPU access before starting the measured runs.'
read -r -p "Enter run after the check passes: " verdict
[[ $verdict == run ]]
inside 'bash run.sh full 4 4 >full.log 2>&1'
(cd full && python3 ../score.py)
