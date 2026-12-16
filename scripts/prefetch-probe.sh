# Additional isolated comparison. Never merge these samples into the scored runs.
source env.sh
mkdir -p evidence/diagnostic
for v in dense x8 step7;do
    export LANE="$v" PYTHONPATH="$p/$v"
    src=backend7
    if [[ $v == step7 ]];then src=driver;fi
    numactl --physcpubind=44-51 --membind=1 python "$src/production.py" rust | grep '^{' >"evidence/diagnostic/$v.json"
done
