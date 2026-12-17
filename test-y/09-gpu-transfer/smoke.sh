source /bench/env.sh
mkdir -p "/bench/$1"
cd "/bench/$1"
shift
python /bench/driver.py -1 "$@" smoke >smoke.jsonl 2>err
echo PASS
