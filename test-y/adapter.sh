source env.sh
for v in "$@";do
 cd "$p/$v"
 export PYTHONPATH="$PWD:$p/plugin"
 numactl --physcpubind=44-51 --membind=1 python "$p/adapter.py" > "$p/$v-adapter.log" 2>&1 || { tail -12 "$p/$v-adapter.log";exit 1; }
 grep '^PASS ' "$p/$v-adapter.log" |tee "$p/evidence/$v-adapter.txt"
done
