#!/bin/bash
source /bench/env.sh
cd /bench
group=$1
shift
mkdir "$group"
date -u +%FT%TZ > "$group/begin"
for round in 0 1 2 3; do
  order=L
  if [[ "$group" = gate ]]; then
    order=EL
    if (( round % 2 )); then order=LE; fi
  fi
  variants="$*"
  if ((round%2)); then variants=$(printf '%s\n' "$@"|tac); fi
  for variant in $variants; do
    mode=token
    if [[ "$group" = hashes ]]; then mode=hash; fi
    path="$group/$round-$mode-$variant"
    mkdir "$path"
    echo "$(date -u +%FT%TZ) $path $order $(cut -d' ' -f1-3 /proc/loadavg)"
    (
      cd "$path"
      backend=full
      case "$variant" in
        python) backend=python;;
        base) ;;
        *) export PYTHONPATH="/bench/src/$variant:/bench/extra";;
      esac
      python /bench/driver.py "$round" "$mode" "$backend" "$order" >rows.jsonl 2>err
      touch done
    )
  done
done
date -u +%FT%TZ > "$group/end"
echo "PASS $(date -u +%FT%TZ)"
