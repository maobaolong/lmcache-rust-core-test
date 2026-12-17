source /bench/env.sh
sha256sum /bench/model.json
lscpu |grep -E '^CPU\(s\):|Thread\(s\) per core|Core\(s\) per socket|^Socket|^Model name|NUMA node[01] CPU'
nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv
python --version;rustc --version;cargo --version;gcc --version|head -1;nvcc --version|tail -2
grep Cpus_allowed_list /proc/self/status
python - <<'PY'
import importlib.metadata as m
for k in "torch vllm grpcio-tools grpcio protobuf setuptools pygrpc-native ninja blake3 pytest".split():
 print(k+"="+m.version(k))
PY
