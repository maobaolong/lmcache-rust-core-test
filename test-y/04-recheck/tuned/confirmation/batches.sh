# Supplemental instrumented runs on NUMA node 1, separate from acceptance data.
source env.sh
mkdir -p batches
for run in {1..6};do
    lanes=(new old)
    if ((run%2==0)); then lanes=(old new);fi
    for lane in "${lanes[@]}";do
        file="$p/batches/$run-$lane"
        dir=$p/tuned/$lane
        (cd "$dir" && PYTHONPATH="$dir" numactl --physcpubind=56-71 --membind=1 python "$p/batches.py" "$lane" > "$file.log" 2>&1) || { tail -10 "$file.log";exit 1; }
        grep '^BATCHES ' "$file.log"|cut -c9- > "$file.json"
        echo "$run $lane done"
    done
done
