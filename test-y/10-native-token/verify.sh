set -euo pipefail
source /bench/env.sh
if [[ ! -d /bench/plugins ]]; then
  uv pip install --python "$PYO3_PYTHON" --target /bench/plugins --no-deps \
    pytest-asyncio==1.5.0 pytest-mock==3.17.0 pytest-timeout==2.4.0 \
    pytest-xdist==3.9.0 pytest-rerunfailures==16.7 execnet==2.1.2 \
    hypothesis==6.177.0 sortedcontainers==2.4.0
fi
bash unit.sh "$1" tests/v1/distributed/rust_core_contract tests/v1/multiprocess/{test_native_request_keys.py,test_session.py,object_group_transfer/test_direct_transfer_dispatch.py,object_group_transfer/test_direct_copy_planner_gpu.py,test_lmcache_driven_transfer_skip.py} tests/v1/mp_observability/{test_event_bus.py,subscribers/logging}
