source env.sh
for v in x8 y7w;do
 export LANE=$v PYTHONPATH="$p/$v"
 numactl --physcpubind=44-51 --membind=1 python gc_probe.py >"$v-trace.log" 2>&1 || { tail -5 "$v-trace.log";exit 1; }
 grep '^TRACE ' "$v-trace.log"|cut -c7- > "evidence/$v-trace.jsonl"
done
