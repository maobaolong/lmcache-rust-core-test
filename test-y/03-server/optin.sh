source env.sh
mkdir -p nocore
tar --exclude='_rust_core*.so' -C s8 -cf - lmcache|tar -xf - -C nocore
cd nocore
export PYTHONPATH=$PWD:$p/extra
python -c "from importlib.util import find_spec;assert find_spec('lmcache.v1.distributed._rust_core') is None"
taskset -c 52-55 python ../rpc.py 3 4 python >../nocore.jsonl
if taskset -c 52-55 python ../rpc.py 1 4 rust >../failure.log 2>&1;then exit 2;fi
grep -q LMCACHE_BUILD_RUST_CORE=1 rust-0.log
echo "PASS no optional core with Python, explicit Rust unavailable"
cd ../s8
export PYTHONPATH=$PWD:$p/extra
taskset -c 52-55 python ../packed.py
