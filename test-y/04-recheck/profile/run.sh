source env.sh
mkdir -p trace
cp hooks.py trace.py rpc.py trace/
cd trace
export PYTHONPATH="$p/new:$p/extra"
taskset -c 44-51 python trace.py "$@" >trace.jsonl 2>err || { tail -20 err;exit 1; }
