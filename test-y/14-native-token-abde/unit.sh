source /bench/env.sh
cd /bench/src/$1;shift
export PYTHONPATH=$PWD:/bench/extra:/bench/plugins
python -m pytest -q --disable-warnings --tb=short "$@" >test.log 2>&1
echo PASS >>test.log
