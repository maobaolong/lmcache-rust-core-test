source env.sh
export LMCACHE_TRACK_USAGE=false PYTHONPATH="$p/y8:$p/extra"
test -e y8.ready
out=$1; shift
# Keep Python in the longer confirmation with the same sample count.
case "$out" in
    results/confirm-*-0|results/confirm-*-3) set -- "$@" python ;;
    results/confirm-*-1|results/confirm-*-2) set -- "$1" "$2" "$3" "$4" python full ;;
esac
mkdir -p "$out"
cd "$out"
taskset -c 44-51 python "$p/paired.py" "$@" >out.jsonl 2>err
touch done
