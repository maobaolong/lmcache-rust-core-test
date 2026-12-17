source /bench/env.sh
cd /bench
sed '/^        "-m",$/d;s/"lmcache.cli.main",/"\/bench\/probe.py",/' driver.py >probe_driver.py
for mode in token hash;do
    mkdir "probe-$mode"
    (cd "probe-$mode"; python /bench/probe_driver.py -1 "$mode" full EL smoke >rows.jsonl 2>err)
done
python - <<'PY'
import json
from pathlib import Path
output={}
for mode in ("token","hash"):
    for protocol in ("engine_driven","lmcache_driven"):
        obj=json.loads(Path(f"probe-{mode}/{protocol}.json").read_text())
        print(mode,protocol,obj,flush=True)
        output[mode+"-"+protocol]=obj
Path("raw").mkdir(exist_ok=True)
Path("raw/paths.json").write_text(json.dumps(output,indent=2)+"\n")
PY
