source env.sh
export PYTHONPATH="$p/new"
numactl --physcpubind=56-71 --membind=1 python turns.py "$@"
