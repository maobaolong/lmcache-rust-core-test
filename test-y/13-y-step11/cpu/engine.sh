source env.sh
mkdir -p evidence/server
for r in 1 2 3;do
    stages=(base select scan locks index tuned python)
    if ((r==2));then stages=(python tuned index locks scan select base);fi
    for v in "${stages[@]}";do
        src=$v;config=full
        if [[ $v = python ]];then src=base;config=python;fi
        (
            mkdir -p "evidence/server/$r-$v"
            cd "evidence/server/$r-$v"
            PYTHONPATH=$p/$src:$p/extra taskset -c 44-51 python "$p/rpc.py" 55 4,128,512 "$config" >rows.jsonl 2>err
        )
        echo "$r $v done"
    done
done
