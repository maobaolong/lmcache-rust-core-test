#!/usr/bin/env bash
# No two trials overlap. Reverse both the input order and the protocol order.
set -euo pipefail
mkdir -p results
orders=("python rust full" "full python rust" "rust full python" "python full rust" "rust python full" "full rust python")
for phase in single concurrent confirm; do
    case $phase in
        single) rounds=6; workers=1; samples=55 ;;
        concurrent) rounds=4; workers=4; samples=40 ;;
        confirm) rounds=4; workers=1; samples=300 ;;
    esac
    for ((r=0;r<rounds;r++)); do
        inputs="token hash"
        if ((r%2)); then inputs="hash token";fi
        for mode in $inputs;do
            order=EL
            if ((r%2));then order=LE;fi
            case $phase in
                single) backends=${orders[$r]} ;;
                concurrent) backends="python full"; if [[ $r = 1 || $r = 2 ]];then backends="full python";fi ;;
                confirm) backends=full ;;
            esac
            dest=results/$phase-$mode-$r
            if [[ -f "$dest/done" ]];then continue;fi
            echo "$(date -u +%FT%TZ) $dest $order $backends $(cut -d' ' -f1-3 /proc/loadavg)"
            bash one.sh "$dest" "$mode" "$workers" "$samples" "$order" $backends
        done
    done
done
echo "PASS $(date -u +%FT%TZ)"
