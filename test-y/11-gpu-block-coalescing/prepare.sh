#!/bin/bash
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
mkdir "${1:?provide a fresh work directory}"
cp "$here"/*.py "$here"/*.sh "$here"/model.json "$1/"
cd "$1"
mkdir home
commit=7ae8262e4af88ed735acc229c971981a3e7b1fca
git init --bare -q source.git
git -C source.git fetch --depth=1 --no-tags https://github.com/maobaolong/LMCache.git "$commit"
git -C source.git archive --prefix=src/ "$commit"|tar xf -
echo 'f7c4eadfbbf522470667b797a3c89be2524832d2d599797248dc304fff447c30  model.json'|sha256sum -c -
bash bootstrap-rust.sh "$PWD"
