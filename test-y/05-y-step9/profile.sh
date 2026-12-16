# Additional diagnostics. Keep clocks and coverage counters out of both benchmarks.
source env.sh
for lane in y8 decode keys frames;do
    dest="$p/server/$lane/profile"
    mkdir -p "$dest"
    (
        cd "$dest"
        cp "$p"/{hooks.py,trace.py,rpc.py} .
        export PYTHONPATH="$p/$lane:$p/extra"
        echo "$(date -u +%FT%TZ) $lane start"
        taskset -c 44-51 python trace.py 55 4,128,512 python rust full full python rust rust full python python full rust rust python full full rust python > trace.jsonl 2>err
        for f in timeline.client *.server;do gzip -n "$f";done
        echo "$(date -u +%FT%TZ) $lane done"
    )
done
