source /bench/env.sh
export PYTHONPATH=/bench/pr:/bench/extra:/bench/plugins
cd /bench/pr
python -m pytest -q -rs tests/v1/multiprocess/object_group_transfer/test_direct_{transfer_dispatch,copy_planner_gpu}.py
