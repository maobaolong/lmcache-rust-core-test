source /bench/env.sh
cd /bench/src
python setup.py build_ext --inplace >/bench/cuda.log 2>&1 & cp=$!
uv pip install --python "$PYO3_PYTHON" --target /bench/extra --no-deps grpcio-tools==1.78.0
python lmcache/v1/transport/grpc/_proto_gen/_generate.py
wait "$cp"
python -c 'import torch,lmcache.cuda_ops as c;print(c.__file__);assert c.__file__.startswith("/bench/src/")'
echo READY
