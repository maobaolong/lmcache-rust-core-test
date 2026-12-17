source env.sh
lane=$1;round=$2
until test -e "$lane.ready";do sleep 2;done
run(){ for test in "$@";do bash next.sh "$lane" "$round" "$test";done; }
( for k in public production inline;do bash one.sh "$lane" "$round" "$k";done ) & pid=$!
run packed workers
wait "$pid"
