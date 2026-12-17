source env.sh
run() {
    local kind=$1 cores=$2 node=$3 rounds=$4
    local order=(base select scan locks index)
    sed "s/numactl --physcpubind=56-71 --membind=1/numactl --physcpubind=$cores --membind=$node/g" next.sh > "$kind.sh"
    for ((r=2;r<=rounds+1;r++)); do
        for ((i=0;i<5;i++));do
            lane=${order[$((((r%2==0?4-i:i)+r/2-1)%5))]}
            bash "$kind.sh" "$lane" "$r" "$kind"
        done
    done
}
run production 44-51 0 6 & first=$!
run packed 72-79 1 4 & second=$!
run inline 88-95 1 4 & third=$!
wait "$first";wait "$second";wait "$third"
