set -euo pipefail
export CUDA_VISIBLE_DEVICES="" NVIDIA_VISIBLE_DEVICES=void
bash bootstrap-python.sh "$PWD" >py.log 2>&1 & python_pid=$!
bash bootstrap-rust.sh "$PWD" >rust.log 2>&1 & rust_pid=$!
wait "$python_pid"
wait "$rust_pid"
source env.sh
mkdir -p tmp evidence
uv pip install --python "$PYO3_PYTHON" --target "$p/extra" -r server.txt
while ! test -f source.ready;do sleep 1;done
bash build.sh y8
