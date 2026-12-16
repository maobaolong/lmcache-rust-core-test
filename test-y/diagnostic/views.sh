source env.sh
for i in 1 2 3;do
 for v in diagnostic y7w x8;do
    export LANE=$v PYTHONPATH="$p/$v"
    numactl --physcpubind=44-51 --membind=1 python backend7/packed.py rust > "$v-views$i.log" 2>&1 || exit 1
    grep '^{' "$v-views$i.log" > "evidence/$v-views$i.json"
    python -c 'import sys,json;r=json.load(open(sys.argv[1]));print(sys.argv[1],*(round(x,4) for x in r["overlapping views"].values()))' "evidence/$v-views$i.json"
 done
done
