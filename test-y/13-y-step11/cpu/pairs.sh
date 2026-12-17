source env.sh
run() {
    local kind=$1 end=$2 n=$3
    until [[ -d evidence/"$end" && $(find evidence/"$end" -name "$kind.json"|wc -l) -ge 5 ]];do sleep 2;done
    for ((i=0;i<n;i++));do
        order=(tuned base)
        if ((i%2));then order=(base tuned);fi
        for lane in "${order[@]}";do bash "$kind.sh" "$lane" "$((11+i))" "$kind";done
    done
}
run production 7 6 & a=$!
run packed 5 4 & b=$!
run inline 5 4 & c=$!
wait "$a";wait "$b";wait "$c"
