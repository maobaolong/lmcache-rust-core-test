source env.sh
mkdir -p tmp evidence
ln -sfn ../src driver/src
ln -sfn ../src pycontrol/src
sed -i 's/from lmcache.v1.distributed.api import ipc_key_to_native_batch/from lmcache.v1.distributed.rust_backend.api import ipc_key_to_native_batch/' driver/packed.py
bash build.sh base
uv pip install --python "$PYO3_PYTHON" --target "$p/extra" -r server.txt
uv pip install --python "$PYO3_PYTHON" --target "$p/plugin" --no-deps pytest-asyncio==1.5.0
