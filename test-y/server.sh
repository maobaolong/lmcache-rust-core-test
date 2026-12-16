source env.sh
cd "$p/y8"
export PYTHONPATH="$PWD:$p/plugin"
numactl --physcpubind=44-51 --membind=1 python "$p/server.py" > "$p/server.log" 2>&1 || { tail -15 "$p/server.log";exit 1; }
grep '^PASS ' "$p/server.log" |tee "$p/evidence/server.txt"
