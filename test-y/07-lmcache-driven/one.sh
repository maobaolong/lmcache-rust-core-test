source env.sh
lane=$1;export MODE=$2 WORKERS=$3;out=$4;repeat=$5;sizes=$6;shift 6
test -e "$lane.ready"
export PYTHONPATH="$p/$lane:$p/extra" LMCACHE_TRACK_USAGE=false
mkdir -p "$out";cd "$out"
taskset -c "$CPUS" python "$p/driven.py" "$repeat" "$sizes" "$@" >out.jsonl 2>err
