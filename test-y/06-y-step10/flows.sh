source env.sh
for lane in "$@";do
    mkdir -p "flows/$lane"
    cp flows.py rpc.py "flows/$lane"
    (
        cd "flows/$lane"
        export PYTHONPATH="$p/$lane:$p/extra"
        taskset -c 52-55 python flows.py 1 4 full >out.jsonl 2>err || { tail -12 err;exit 1; }
        tail -2 out.jsonl
    )
done
