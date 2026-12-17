source env.sh
until test -e evidence/1/index/inline.json;do sleep 1;done
for k in production inline;do bash one.sh tuned 1 "$k";done & a=$!
for k in packed workers;do bash next.sh tuned 1 "$k";done & b=$!
until test -e evidence/3/index/public.json;do sleep 1;done
for r in 1 2 3;do bash one.sh tuned "$r" public;done
wait "$a";wait "$b"
