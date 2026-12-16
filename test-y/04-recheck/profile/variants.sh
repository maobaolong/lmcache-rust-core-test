source env.sh
mkdir -p variants
cp experiments.py rpc.py variants/
(cd new
export PYTHONPATH="$PWD:$p/extra"
taskset -c 44-51 python ../variants/experiments.py --check >../variants/check.log 2>&1)
cd variants
export PYTHONPATH="$p/new:$p/extra"
taskset -c 44-51 python experiments.py "$@" > trials.jsonl 2>err
