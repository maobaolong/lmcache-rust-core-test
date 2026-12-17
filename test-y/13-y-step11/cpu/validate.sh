source env.sh
for name in base select scan locks index;do
    until test -f "$name.ready";do sleep 1;done
    bash stage.sh 8 "$name" >"$name-tests.log" 2>&1
    cp evidence/test8.txt "evidence/$name-tests.txt"
done
