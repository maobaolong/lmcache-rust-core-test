source env.sh
mkdir -p pinned
n=0
for block in 1 2 3;do
    for order in "y8 decode frames keys" "decode keys y8 frames" "keys frames decode y8" "frames y8 keys decode";do
        n=$((n+1))
        for lane in $order;do
            f="$p/pinned/$n-$lane"
            echo "$(date -u +%FT%TZ) $n $lane"
            (cd "$p/$lane" && PYTHONPATH="$PWD" numactl --physcpubind=56 --membind=1 python "$p/pinned.py" "$lane" >"$f.log" 2>&1)
            grep '^{' "$f.log" >"$f.json"
            grep '^CLOCK ' "$f.log"|cut -c7- > "$f.khz"
        done
    done
done
