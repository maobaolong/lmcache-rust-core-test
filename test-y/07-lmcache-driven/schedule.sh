set -eu
mkdir -p results
pids=()
for spec in token:1:44-51 hash:1:100-107 token:4:32-39 hash:4:88-95; do
    bash series.sh ${spec//:/ } > "results/${spec%%:*}-$(cut -d: -f2 <<< "$spec").log" 2>&1 &
    pids+=($!)
done
rc=0
for pid in "${pids[@]}";do wait "$pid" || rc=1; done
exit "$rc"
