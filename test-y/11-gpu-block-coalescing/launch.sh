set -euo pipefail
cd /bench
until grep -q '^READY' build.log;do sleep 3;done
bash variants.sh
for config in on off;do
 for backend in python full; do
   bash route.sh "$config" "$backend"
   echo "$config $backend"
   cat probe-"$config"-"$backend"/lmcache_driven.json
 done
done
echo READY
