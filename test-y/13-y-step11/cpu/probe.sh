source env.sh
export PYTHONPATH=$p/$1
numactl --physcpubind=44 --membind=0 env LD_PRELOAD="$p/probe.so" python probe.py >evidence/"$1".jsonl
