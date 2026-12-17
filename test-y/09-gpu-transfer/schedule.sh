#!/usr/bin/env bash
source /bench/env.sh
cd /bench
mkdir -p results
orders=("python full rust" "full rust python" "rust full python" "python rust full")
for round in 0 1 2 3;do
    modes="token hash"
    order=EL
    if ((round%2)); then modes="hash token";order=LE;fi
    for mode in $modes;do
        for backend in ${orders[$round]};do
            path="results/$round-$mode-$backend"
            if test -e "$path/done";then continue;fi
            mkdir "$path"
            echo "$(date -u +%FT%TZ) $path $order $(cut -d' ' -f1-3 /proc/loadavg)"
            (
                cd "$path"
                python /bench/driver.py "$round" "$mode" "$backend" "$order" >rows.jsonl 2>err
                touch done
            )
        done
    done
done
echo "PASS $(date -u +%FT%TZ)"
