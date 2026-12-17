source env.sh
for lane in y9 batch native;do
    dir="$p/lm-driven/probe/$lane"
    mkdir -p "$dir"
    cp coverage_probe.py "$dir"
    cp lm_driven.py "$dir/rpc.py"
    (
        cd "$dir"
        export PYTHONPATH="$p/$lane:$p/extra"
        taskset -c 52-55 python coverage_probe.py >result 2>err || { tail -10 err;exit 1; }
        cat coverage.json
    )
done
