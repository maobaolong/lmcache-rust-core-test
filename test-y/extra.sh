source env.sh
for v in "$@";do
 cd "$p/$v"
 export PYTHONPATH="$PWD:$p/plugin"
 numactl --physcpubind=44-51 --membind=1 python "$p/extra.py" > "$p/$v-extra.log" 2>&1 || { tail -15 "$p/$v-extra.log";exit 1; }
 tail -1 "$p/$v-extra.log"
 grep -E '^SKIPPED| passed(, .*| in )' "$p/$v-extra.log" > "$p/evidence/$v-extra.txt"
done
