#!/usr/bin/env bash
set -euo pipefail
cd cpu
ln -s ../cargo .
ln -s ../rustup .
bash bootstrap-python.sh "$PWD"
bash setup.sh
for stage in select scan locks index tuned; do bash install.sh "$stage";done
gcc -O2 -shared -fPIC probe.c -o probe.so
bash validate.sh
bash parity.sh
bash trace.sh
bash threads.sh
bash run.sh base 1
bash run.sh select 1
bash queue.sh & q=$!
bash tune.sh & tune=$!
bash final.sh & final=$!
bash pairs.sh & pairs=$!
bash repack.sh & repack=$!
bash repeat.sh & r=$!
bash public.sh & p=$!
wait "$q";wait "$r";wait "$p"
wait "$tune";wait "$final";wait "$pairs"
wait "$repack"
bash engine.sh
