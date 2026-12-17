source /bench/env.sh
mkdir "$1"
cd "$1"
date -u +%FT%TZ > begin
for ((i=1;i<=$2;i++)); do
  order='dev pr'
  if ((i % 2 == 0)); then order='pr dev'; fi
  for variant in $order; do
    export PYTHONPATH=/bench/src:/bench/extra
    if [[ $variant == pr ]]; then export PYTHONPATH=/bench/pr:/bench/extra; fi
    python -u /bench/bench.py "$variant" "$i" "$3"
  done
done
date -u +%FT%TZ > end
