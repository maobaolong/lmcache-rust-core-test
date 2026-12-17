source env.sh
until test -e evidence/1/index/public.json; do sleep 2;done
for lane in index base;do bash one.sh "$lane" 2 public;done
for lane in base index;do bash one.sh "$lane" 3 public;done
