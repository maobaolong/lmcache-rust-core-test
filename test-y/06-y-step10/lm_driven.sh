# CPU SHM, stock LMCache-driven gRPC. Same workload and configuration order as inline.
source env.sh
mkdir -p lm-driven
for lane in y9 batch native;do
    mkdir "lm-driven/$lane"
    (
        cd "lm-driven/$lane"
        export PYTHONPATH="$p/$lane:$p/extra"
        echo "$(date -u +%FT%TZ) $lane start"
        taskset -c 44-51 python "$p/lm_driven.py" 55 4,128,512 python rust full full python rust rust full python python full rust rust python full full rust python > balanced.jsonl 2>err
        echo "$(date -u +%FT%TZ) $lane done"
    )
done
n=0
for order in "y9 batch native" "batch native y9" "native y9 batch" "native batch y9" "y9 native batch" "batch y9 native";do
    n=$((n+1))
    for lane in $order;do
        mkdir -p "lm-driven/confirmation/$lane-$n"
        (
            cd "lm-driven/confirmation/$lane-$n"
            export PYTHONPATH="$p/$lane:$p/extra"
            echo "$(date -u +%FT%TZ) $lane $n"
            taskset -c 44-51 python "$p/lm_driven.py" 300 4,128,512 full >raw.jsonl 2>err
        )
    done
done
echo finished
