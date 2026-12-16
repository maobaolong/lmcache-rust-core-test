source env.sh
cd tuned
source env.sh
ln -s ../extra extra
cp ../stage.sh .
cp ../rpc.py .
uv pip install --python "$PYO3_PYTHON" --target "$p/plugin" --no-deps pytest-asyncio==1.5.0
bash stage.sh 8 new
mkdir -p baseline
cp rpc.py baseline
cd baseline
export PYTHONPATH="$p/new:$p/extra"
taskset -c 44-51 python rpc.py 55 4,128,512 python rust full full python rust rust full python python full rust rust python full full rust python > balanced.jsonl 2>err
