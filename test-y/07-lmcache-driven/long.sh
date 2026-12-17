set -euo pipefail
mode=$1
export CPUS=$2
for trial in 0 1 2 3;do
    lanes="y8 y9"
    if (( trial==1 || trial==2 ));then lanes="y9 y8";fi
    for lane in $lanes;do
        dest=results/$mode-long/$trial-$lane
        echo "$(date -u +%FT%TZ) $dest $CPUS $(cat /proc/loadavg)"
        bash one.sh "$lane" "$mode" 1 "$dest" 300 4,128,512 full
    done
done
echo "PASS $(date -u +%FT%TZ)"
