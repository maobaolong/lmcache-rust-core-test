set -eu
for i in 1 2 3;do
  for lane in "$@";do bash next.sh "$lane" "$i" packed;done
done
