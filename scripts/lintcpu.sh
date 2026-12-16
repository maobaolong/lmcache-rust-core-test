source env.sh
if ! test -f plugin/pytest_asyncio/plugin.py;then uv pip install --target "$p/plugin" --no-deps pytest-asyncio==1.5.0; fi
for v in "$@";do
 cd "$p/$v"
 export PYTHONPATH="$PWD:$p/plugin"
 numactl --physcpubind=44-51 --membind=1 python -m pytest -p anyio.pytest_plugin -p pytest_asyncio.plugin -q tests/v1/distributed/{rust_core_contract,l1_manager/test_l1_interface.py,l1_manager/test_rust_dram_config.py,test_object_key_identity.py,test_multi_l1.py,storage_controllers} tests/v1/multiprocess/{object_group_transfer/test_direct_transfer_dispatch.py,test_native_request_keys.py} >"$p/$v-tests.log" 2>&1 || { tail -16 "$p/$v-tests.log";exit 1; }
 tail -1 "$p/$v-tests.log"
done
