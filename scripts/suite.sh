set -eu
for run in $(seq "$1" "$2");do
  for lane in "${@:3}";do
   bash one.sh "$lane" "$run" public
   bash one.sh "$lane" "$run" production
   if ((run<=3));then bash one.sh "$lane" "$run" inline;fi
  done
done
