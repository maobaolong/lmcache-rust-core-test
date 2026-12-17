# Longer runs in a balanced Latin square. One Full Server at a time per trial.
source env.sh
mkdir -p confirmation
cd confirmation
cp "$p/rpc.py" .
n=0
for order in "y9 batch native" "batch native y9" "native y9 batch" "native batch y9" "y9 native batch" "batch y9 native";do
    n=$((n+1))
    for lane in $order; do
        echo "$(date -u +%FT%TZ) $lane $n"
        mkdir "$lane-$n"
        (
            cd "$lane-$n"
            export PYTHONPATH="$p/$lane:$p/extra"
            taskset -c 44-51 python ../rpc.py 300 4,128,512 full >raw.jsonl 2>err
        )
    done
done
