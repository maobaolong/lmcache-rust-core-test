source env.sh
lane=$1
cp -a base "$lane"
(cd "$lane" && git apply "../../$lane.patch")
cargo build --locked --release --manifest-path "$lane/rust/core/Cargo.toml" >"$lane.log" 2>&1
cp "$CARGO_TARGET_DIR/release/liblmcache_rust_core.so" "$lane/lmcache/v1/distributed/_rust_core$(python -c 'import sysconfig;print(sysconfig.get_config_var("EXT_SUFFIX"))')"
touch "$lane.ready"
