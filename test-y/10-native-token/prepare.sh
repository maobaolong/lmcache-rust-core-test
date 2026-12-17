#!/usr/bin/env bash
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
mkdir "${1:?provide a fresh work directory}"
cp "$here"/*.py "$here"/*.sh "$here"/{versions.txt,groups.json} "$1/"
cp -R "$here"/snapshots "$1/"
cp "$here"/../../scripts/bootstrap-rust.sh "$1/"
cd "$1"
mkdir home
commit=bac1199e7b969ba7e966398c68b2906c000c2d10
git init --bare -q source.git
git -C source.git fetch --depth=1 --no-tags https://github.com/maobaolong/LMCache.git "$commit"
git -C source.git archive --prefix=src/ "$commit"|tar xf -
while read -r variant sha;do
    git -C source.git fetch --depth=1 --no-tags https://github.com/maobaolong/LMCache.git "$sha"
    git -C source.git archive --prefix="src/$variant/" "$sha" rust lmcache tests pyproject.toml|tar xf -
    if test -f "snapshots/$variant.patch";then (cd "src/$variant";git apply "../../snapshots/$variant.patch");fi
done <versions.txt
if test -n "${MODEL_CONFIG:-}";then
    cp "$MODEL_CONFIG" model.json
else
    curl -fLsS https://huggingface.co/Qwen/Qwen3-8B/resolve/b968826d9c46dd6066d109eabc6255188de91218/config.json -o model.json
fi
echo 'f7c4eadfbbf522470667b797a3c89be2524832d2d599797248dc304fff447c30  model.json'|sha256sum -c -
bash bootstrap-rust.sh "$PWD"
