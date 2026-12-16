set -eu
for i in 1 2 3 4 5 6 7;do
 for lane in "$@";do bash one.sh "$lane" "$i" workers;done
done
