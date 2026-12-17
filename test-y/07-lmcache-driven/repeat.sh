set -euo pipefail
export CPUS=32-39
until grep -q ^PASS results/token-4.log; do sleep 3; done
for trial in 0 1; do
    lanes="y8 y9"
    if (( trial%2 )); then lanes="y9 y8"; fi
    for lane in $lanes; do
        echo "$(date -u +%FT%TZ) $trial-$lane $CPUS $(cat /proc/loadavg)"
        bash one.sh "$lane" token 4 "results/recheck/$trial-$lane" 40 4,128,512 python
    done
done
echo "PASS $(date -u +%FT%TZ)"
