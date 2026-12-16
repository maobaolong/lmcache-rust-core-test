source env.sh
mkdir -p concurrent
n=0
for lane in y8 frames frames y8 frames y8 y8 frames;do
    n=$((n+1))
    dir="$p/concurrent/$n-$lane"
    mkdir "$dir"
    cp rpc.py concurrent_reads.py "$dir/"
    echo "$(date -u +%FT%TZ) $lane $n"
    (
        cd "$dir"
        export PYTHONPATH="$p/$lane:$p/extra"
        taskset -c 44-51 python concurrent_reads.py 40 4,128,512 full > raw.jsonl 2>err || { tail -12 err;exit 1; }
    )
done
