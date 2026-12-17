source env.sh
for lane in "$@";do
    mkdir -p "probe/$lane"
    cp coverage_probe.py rpc.py "probe/$lane"
    (
        cd "probe/$lane"
        export PYTHONPATH="$p/$lane:$p/extra"
        taskset -c 52-55 python coverage_probe.py >result 2>err || { tail -10 err;exit 1; }
        cat coverage.json
    )
done
