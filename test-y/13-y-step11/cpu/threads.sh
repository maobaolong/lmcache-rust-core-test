source env.sh
mkdir -p evidence/threads
for r in 1 2 3;do
    order=(base select scan locks index)
    if ((r==2));then order=(index locks scan select base);fi
    for v in "${order[@]}";do
        PYTHONPATH=$p/$v numactl --physcpubind=0-5 --membind=0 python threads.py >evidence/threads/$v-$r.jsonl
    done
done
