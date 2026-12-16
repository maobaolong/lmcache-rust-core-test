# Untimed startup plus six permutations using the existing 03-server driver.
source env.sh
mkdir -p baseline
cp rpc.py baseline
order=(python rust full full python rust rust full python python full rust rust python full full rust python)
(
cd baseline
export PYTHONPATH="$p/new:$p/extra"
taskset -c 44-51 python rpc.py 55 4,128,512 "${order[@]}" > balanced.jsonl 2>err
)
bash run.sh 55 4,128,512 "${order[@]}"
