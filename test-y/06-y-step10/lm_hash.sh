# Use a separate directory, same SHM driver, precomputed hashes per prompt.
source env.sh
mkdir hash-study
for f in y9 batch native extra;do ln -s "../$f" "hash-study/$f";done
cp lm_parallel.py hash-study/
sed 's|^base="$p"$|base="$(dirname "$p")"|' env.sh >hash-study/env.sh
sed 's/"read_native_batch"/"read_native_batch","_read_transfer_batch"/' coverage_probe.py >hash-study/coverage_probe.py
for s in lm_driven.sh lm_probe.sh lm_parallel.sh;do
    sed 's/taskset -c 44-51/taskset -c 56-63/' "$s" >hash-study/"$s"
done
python - <<'PY'
from pathlib import Path
s = Path("lm_driven.py").read_text()
s = s.replace("    cmd = [", """        args.append("--native-request-keys")
    args += ["--kv-event-log-size", "0", "--disable-logging"]
    cmd = [""")
s = s.replace("            key = lambda rid: IPCCacheServerKey.from_token_ids(",
              """            from lmcache.v1.common.token_hasher import TokenHasher
            hashes = TokenHasher(8, "blake3").compute_chunk_hashes([size] * (size * 8))
            key = lambda rid: IPCCacheServerKey.from_chunk_hashes(""")
s = s.replace('0, [size] * (size * 8), start=0', '0, hashes, start=0')
assert '0, hashes, start=0' in s
Path("hash-study/lm_driven.py").write_text(s)
PY
cd hash-study
bash lm_probe.sh >probe.log 2>&1
bash lm_driven.sh >lm-driven.log 2>&1
bash lm_parallel.sh >lm-driven/parallel.log 2>&1
echo finished
