# Optional reproduction of the same-PID teardown conflict. Outside acceptance.
source env.sh
for v in x8 y8; do
    test -d "$p/$v"
    (cd "$p/$v"; export PYTHONPATH="$PWD:$p/plugin" USE_DEFAULT_NAMES=1
     numactl --physcpubind=44-51 --membind=1 python "$p/extra.py") >"$p/$v-default.log" 2>&1 || {
        grep -q "FileNotFoundError: .*lmcache_l1_pool_" "$v-default.log" || exit 1
    }
    grep -E '^_ ERROR at teardown|^E +FileNotFoundError:|^=+ .* passed' "$v-default.log" |
        sed -E 's/lmcache_l1_pool_[0-9]+/lmcache_l1_pool_PID/g' > "evidence/$v-default-names.txt"
done
