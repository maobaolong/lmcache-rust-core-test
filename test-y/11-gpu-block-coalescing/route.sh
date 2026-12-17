source /bench/env.sh
cd /bench
sed '/^        "-m",$/d;s/"lmcache.cli.main",/"\/bench\/probe.py",/' driver.py >probe_driver.py
mkdir "probe-$1-$2"
cd "probe-$1-$2"
PYTHONPATH=/bench/src/$1:/bench/extra python /bench/probe_driver.py -1 token "$2" L smoke >rows.jsonl 2>err
