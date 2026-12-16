source env.sh
mkdir -p gc-run
cp gc_trials.py gc_server.py rpc.py gc-run/
cd gc-run
export PYTHONPATH="$p/new:$p/extra"
taskset -c 44-51 python gc_trials.py "$@" > gc.jsonl 2> err
