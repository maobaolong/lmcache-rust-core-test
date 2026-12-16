source env.sh
mkdir probe
cp coverage_probe.py rpc.py probe/
cd probe
export PYTHONPATH="$p/frames:$p/extra"
taskset -c 52-55 python coverage_probe.py >result 2>err || { tail -8 err;exit 1; }
cat coverage.json
