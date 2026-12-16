source env.sh
mkdir -p server
for lane in y8 decode keys frames; do
    until test -f "$lane.ready";do sleep 2;done
    mkdir -p server/"$lane"
    (
        cd server/"$lane"
        cp "$p/rpc.py" .
        export PYTHONPATH="$p/$lane:$p/extra"
        echo "$(date -u +%FT%TZ) $lane start"
        taskset -c 44-51 python rpc.py 55 4,128,512 python rust full full python rust rust full python python full rust rust python full full rust python > balanced.jsonl 2>err
        echo "$(date -u +%FT%TZ) $lane done"
    )
done
