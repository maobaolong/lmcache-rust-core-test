source env.sh
mkdir -p pinned
# Six permutations, then repeat them once for a full counterbalanced replicate.
r=0
for cycle in 1 2; do
for sequence in "old new tuned" "new tuned old" "tuned old new" "old tuned new" "tuned new old" "new old tuned"; do
    r=$((r+1))
    for lane in $sequence;do
        dir=$p/$lane
        if [[ $lane == tuned ]];then dir=$p/tuned/new;fi
        file="$p/pinned/$r-$lane"
        (cd "$dir" && PYTHONPATH="$dir" numactl --physcpubind=56 --membind=1 python "$p/pinned.py" "$lane" > "$file.out" 2>"$file.err")
        grep '^{' "$file.out" > "$file.json"
        grep '^CLOCK ' "$file.out"|cut -c7- > "$file.khz"
        echo "$r $lane done"
    done
done
done
