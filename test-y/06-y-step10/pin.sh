source env.sh
mkdir -p pinned
n=0
for block in 1 2;do
    for order in "y9 batch native" "batch native y9" "native y9 batch" "native batch y9" "y9 native batch" "batch y9 native";do
        n=$((n+1))
        for lane in $order;do
            f="$p/pinned/$n-$lane"
            echo "$(date -u +%FT%TZ) $n $lane"
            (cd "$p/$lane" && PYTHONPATH="$PWD" numactl --physcpubind=44 --membind=0 python "$p/pinned.py" "$lane" >"$f.log" 2>&1)
            grep '^{' "$f.log" >"$f.json"
            grep '^CLOCK ' "$f.log"|cut -c7- > "$f.khz"
        done
    done
done
