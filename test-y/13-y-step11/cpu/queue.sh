source env.sh
until test -f evidence/1/select/inline.json;do sleep 2;done
for name in scan locks index;do bash run.sh "$name" 1;done
