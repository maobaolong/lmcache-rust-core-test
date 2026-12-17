source /bench/env.sh
cd /bench/src
cargo build --locked --release --manifest-path rust/core/Cargo.toml >/bench/cargo.log 2>&1 & pid=$!
python setup.py build_ext --inplace >/bench/cuda.log 2>&1 & cp=$!
uv pip install --python "$PYO3_PYTHON" --target /bench/extra --no-deps grpcio-tools==1.78.0
python lmcache/v1/transport/grpc/_proto_gen/_generate.py
wait "$pid"
cp /bench/target/release/liblmcache_rust_core.so "lmcache/v1/distributed/_rust_core$(python -c 'import sysconfig;print(sysconfig.get_config_var("EXT_SUFFIX"))')"
wait "$cp"
python -c 'import torch,lmcache.cuda_ops as c;from lmcache.v1.distributed import _rust_core as r; print(c.__file__,r.__file__);assert all(x.__file__.startswith("/bench/src/") for x in (c,r))'
echo READY
