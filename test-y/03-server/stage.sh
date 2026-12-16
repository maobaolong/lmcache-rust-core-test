# Run in the build directory created by replay.sh.
source env.sh
n=$1
D=$p
v=${2:-s$n}
cd "$p/$v"
export PYTHONPATH="$PWD:$p/plugin:$p/extra"
t=tests/v1/distributed
m=tests/v1/multiprocess
set -- "$t"/l1_manager/test_l1_interface.py "$t/rust_core_contract" "$t/l1_manager/test_l1_manager_factory.py" "$t/test_object_key_identity.py" tests/v1/test_cache_identity.py
if [ "$n" -ge 4 ];then set -- "$@" "$t/l1_manager/test_rust_dram_config.py" "$t/storage_controllers";fi
if [ "$n" = 5 ];then set -- "$@" "$t/test_multi_l1.py" "$t/test_storage_manager_l2_keys.py";fi
if [ "$n" -ge 6 ];then set -- "$@" "$t/test_multi_l1.py" "$t/test_storage_manager_l2_keys.py" "$t/test_distributed_storage_manager.py";fi
if [ "$n" -ge 7 ];then set -- "$@" "$m/object_group_transfer/test_direct_transfer_dispatch.py" "$m/test_engine_driven_transfer.py::test_inline_retrieve_holds_read_locks_while_encoding" "$m/test_engine_driven_transfer.py::test_native_inline_retrieve_holds_read_locks_while_encoding" "$m"/{test_native_request_keys,test_session,test_packed_token_ids,test_lmcache_driven_transfer_skip,test_skip_first_n_tokens,test_cache_server}.py "$m"/{test_client_chunk_hashes,test_chunk_size,test_free_locks,test_unified_touch}.py "$m"/modules/{*lookup*,test_lmcache_driven_layout_registry,test_lmcache_driven_missing_registration,test_retrieve_completion}.py;fi
if [ "$n" -eq 3 ];then set -- "$@" "$t/l1_manager/test_rust_dram_config.py";fi
if [ "$n" -eq 8 ];then set -- "$@" tests/v1/transport/test_tensor_wire.py;fi
numactl --physcpubind=52-55 --membind=1 python -m pytest -p anyio.pytest_plugin -p pytest_asyncio.plugin -rsf -q "$@" > "$D/test$n.log" 2>&1 || { grep -E '^E |^FAILED|^ERROR|^Fatal' "$D/test$n.log" |head -14;tail -5 "$D/test$n.log";exit 1; }
tail -2 "$D/test$n.log"
grep -E '^SKIPPED| passed, .* skipped| passed in ' "$D/test$n.log" > "$D/evidence/test$n.txt"
