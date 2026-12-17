#!/usr/bin/env bash
# CPU-only build on the target host. Run in the benchmark repository.
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
mkdir "${1:?supply a fresh absolute path}"
cp "$here"/*.{py,sh,txt} "$1/"
cp "$here/../10-native-token"/{env.sh,build.sh,environment.sh,stage.sh} "$1/"
cp "$here/../../scripts/bootstrap-rust.sh" "$1/"
cp -r "$here/cpu" "$1/"
cp -r "$here/../../scripts"/{driver,pycontrol,one.sh,next.sh,bootstrap-python.sh,env.sh,requirements.txt,build.sh,src.sha} "$1/cpu/"
cp "$here/../03-server"/{server.txt,stage.sh,rpc.py} "$1/cpu/"
cd "$1"
mkdir home
git init --bare -q source.git
origin=https://github.com/maobaolong/LMCache.git
driver=$(cat cpu/src.sha)
git -C source.git fetch -q --no-tags --depth=1 "$origin" "$driver"
git -C source.git archive --prefix=src/ "$driver" prototype/native_l1_index |tar xf - -C cpu
while read -r lane rev;do
    git -C source.git fetch -q --no-tags --depth=1 "$origin" "$rev"
    if [[ $lane == base ]];then
        base=$rev
        git -C source.git archive --prefix=src/ "$base" |tar xf -
        git -C source.git archive --prefix=base/ "$base" |tar xf - -C cpu
    else
        git -C source.git diff "$base" "$rev" >"$lane.patch"
    fi
done <versions.txt
if [[ -n ${MODEL_CONFIG:-} ]];then
    cp "$MODEL_CONFIG" model.json
else
    curl -fLsS https://huggingface.co/Qwen/Qwen3-8B/resolve/b968826d9c46dd6066d109eabc6255188de91218/config.json -o model.json
fi
echo 'f7c4eadfbbf522470667b797a3c89be2524832d2d599797248dc304fff447c30  model.json' |sha256sum -c -
bash bootstrap-rust.sh "$PWD"
python3 wide.py
python3 follow.py
