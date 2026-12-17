source /bench/env.sh
cd /bench
group=$1
mkdir "$group"
date -u +%FT%TZ > "$group/begin"
orders=("P0 R0 R1 P1" "R0 P1 P0 R1" "P1 R1 R0 P0" "R1 P0 P1 R0")
for round in 0 1 2 3;do
  index=$round
  if [[ $group = confirm ]]; then index=$((3-round));fi
  for variant in ${orders[$index]};do
    path="$group/$round-token-$variant"
    mkdir "$path"
    echo "$(date -u +%FT%TZ) $path L $(cut -d' ' -f1-3 /proc/loadavg)"
    (
      cd "$path"
      backend=full
      config=off
      if [[ $variant == P* ]];then backend=python;fi
      if [[ $variant == *1 ]];then config=on;fi
      export PYTHONPATH="/bench/src/$config:/bench/extra"
      python /bench/driver.py "$round" token "$backend" L >rows.jsonl 2>err
      touch done
    )
  done
done
date -u +%FT%TZ > "$group/end"
echo "PASS $(date -u +%FT%TZ)"
