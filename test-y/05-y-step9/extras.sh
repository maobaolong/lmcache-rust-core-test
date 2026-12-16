source env.sh
bash stage.sh 8 y8 >y8-test.log 2>&1
cp evidence/test8.txt evidence/y8.txt
for lane in y8 frames;do
    (
        cd "$lane"
        export PYTHONPATH="$PWD:$p/plugin:$p/extra"
        taskset -c 52-55 python -m pytest -p anyio.pytest_plugin -p pytest_asyncio.plugin -rsf -q tests/v1/multiprocess/{test_session.py,test_engine_driven_transfer.py,test_client_chunk_hashes.py} tests/v1/transport/test_tensor_wire.py > "$p/$lane-more.log" 2>&1 || { tail -14 "$p/$lane-more.log";exit 1; }
        grep -E '^SKIPPED| passed, .* skipped| passed in ' "$p/$lane-more.log" >"$p/evidence/$lane-more.txt"
    )
done
