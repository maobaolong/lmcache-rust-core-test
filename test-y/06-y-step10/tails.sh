source env.sh
mkdir tails
n=0
for order in "y9 batch native" "batch native y9" "native y9 batch" "native batch y9" "y9 native batch" "batch y9 native";do
    n=$((n+1))
    for lane in $order;do
        echo "$(date -u +%FT%TZ) $n $lane"
        (cd "$p/$lane" && PYTHONPATH="$PWD" numactl --physcpubind=6 --membind=0 python "$p/tails.py" >"$p/tails/$n-$lane.log" 2>&1)
        grep '^TRACE ' "tails/$n-$lane.log"|cut -c7- >"tails/$n-$lane.txt"
    done
done
