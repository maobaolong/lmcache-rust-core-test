set -euo pipefail
mode=$1; workers=$2; export CPUS=$3
orders=("python rust full" "full python rust" "rust full python" "python full rust" "rust python full" "full rust python")
repeat=55
if [[ $workers == 4 ]]; then
    orders=("python full" "full python" "full python" "python full")
    repeat=40
fi
for trial in "${!orders[@]}"; do
    lanes="y8 y9"
    if (( trial%2 )); then lanes="y9 y8"; fi
    for lane in $lanes; do
        dest=results/$mode-$workers/$trial-$lane
        if test -e "$dest/done"; then continue; fi
        echo "$(date -u +%FT%TZ) $dest $CPUS $(cat /proc/loadavg)"
        bash one.sh "$lane" "$mode" "$workers" "$dest" "$repeat" 4,128,512 ${orders[$trial]}
        touch "$dest/done"
    done
done
echo "PASS $(date -u +%FT%TZ)"
