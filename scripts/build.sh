source env.sh
mkdir -p tmp evidence
uv pip freeze --python "$PYO3_PYTHON" > evidence/installed.txt
{ hostname;date -u;python -V;cargo -V;rustc -V;numactl --hardware; lscpu; python -c 'import torch;print(torch.__version__,torch.version.cuda);assert torch.version.cuda is None and not torch.cuda.is_available()'; } | sed 's/[[:space:]]*$//' >evidence/machine.txt
suffix=$(python -c 'import sysconfig;print(sysconfig.get_config_var("EXT_SUFFIX"))')
for lane in "$@";do
 cd "$p/$lane"
 export PYTHONPATH="$PWD:$p/mod-$lane"
 if [[ $lane = line2 ]];then
 (cd rust/l1_index; maturin build --release --locked --compatibility linux --interpreter "$PYO3_PYTHON" --out "$p/wheels";uv pip install --target "$p/mod-line2" --python "$PYO3_PYTHON" --no-deps "$p/wheels/"*.whl) >"$p/line2-index.log" 2>&1
 fi
 echo "$lane start $(date -u)"
 cargo build --locked --release --manifest-path rust/core/Cargo.toml >"$p/$lane-rust.log" 2>&1 & pid=$!
 python setup.py build_ext --inplace --build-temp "$p/obj-$lane" --build-lib "$p/lib-$lane" >"$p/$lane-ext.log" 2>&1
 wait "$pid"
 cp "$CARGO_TARGET_DIR/release/liblmcache_rust_core.so" "lmcache/v1/distributed/_rust_core$suffix"
 if test -f lmcache/v1/transport/grpc/_proto_gen/_generate.py;then python lmcache/v1/transport/grpc/_proto_gen/_generate.py;fi
 python -c 'import torch,os;assert torch.version.cuda is None;from lmcache.v1.distributed import _rust_core as r;print(r.__file__);assert r.__file__.startswith(os.getcwd()+"/")'
 touch "$p/$lane.ready"
 echo "$lane built $(date -u)"
done
