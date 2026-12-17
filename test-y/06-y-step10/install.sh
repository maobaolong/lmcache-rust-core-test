source env.sh
lane=$1
test ! -e "$lane"
cp -a y9 "$lane"
(cd "$lane" && git apply "../$lane.patch")
if grep -q '^diff --git a/rust/' "$lane.patch";then
    cargo build --locked --release --manifest-path "$lane/rust/core/Cargo.toml" >"$lane-build.log" 2>&1 || { tail -20 "$lane-build.log";exit 1; }
    suffix=$(python -c 'import sysconfig;print(sysconfig.get_config_var("EXT_SUFFIX"))')
    cp "$CARGO_TARGET_DIR/release/liblmcache_rust_core.so" "$lane/lmcache/v1/distributed/_rust_core$suffix"
fi
bash stage.sh 8 "$lane" > "$lane-test.log" 2>&1 || { tail -14 "$lane-test.log";exit 1; }
cp evidence/test8.txt "evidence/$lane.txt"
tail -2 "$lane-test.log"
touch "$lane.ready"
