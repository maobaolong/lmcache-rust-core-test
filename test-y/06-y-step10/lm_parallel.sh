source env.sh
mkdir -p lm-driven/concurrent
n=0
for lane in y9 native native y9 native y9 y9 native;do
    n=$((n+1))
    dir="$p/lm-driven/concurrent/$n-$lane"
    mkdir "$dir"
    cp lm_driven.py lm_parallel.py "$dir/"
    echo "$(date -u +%FT%TZ) $lane $n"
    (
        cd "$dir"
        export PYTHONPATH="$p/$lane:$p/extra"
        taskset -c 44-51 python lm_parallel.py 40 4,128,512 full > raw.jsonl 2>err || { tail -12 err;exit 1; }
    )
done
