# Run in an empty build directory, using the copied scripts and pinned source manifests.
set -euo pipefail
mkdir -p tmp evidence
git init -q --bare cache.git
for lane in src "$@";do
    rev=$(cat "$lane.sha")
    [[ "$rev" =~ ^[0-9a-f]{40}$ ]]
    git -C cache.git fetch --no-tags --depth=1 https://github.com/maobaolong/LMCache.git "$rev"
    paths=()
    if [[ $lane = src ]];then paths=(prototype/native_l1_index);fi
    git -C cache.git archive --prefix="$lane/" "$rev" "${paths[@]}" | tar xf -
done
ln -sfn ../src driver/src
ln -sfn ../src pycontrol/src
source env.sh
python adapt.py
bash build.sh "$@"
