source /bench/env.sh
cd "/bench/src/$1"
export PYTHONPATH="$PWD:/bench/extra"
cargo build --release --locked --manifest-path rust/core/Cargo.toml
cp /bench/target/release/liblmcache_rust_core.so "lmcache/v1/distributed/_rust_core$(python -c 'import sysconfig;print(sysconfig.get_config_var("EXT_SUFFIX"))')"
python lmcache/v1/transport/grpc/_proto_gen/_generate.py
cp /bench/src/lmcache/*.so lmcache/
python -c 'import torch, lmcache.cuda_ops as c;from lmcache.v1.distributed import _rust_core as m;print(c.__file__,m.__file__)'
echo READY
