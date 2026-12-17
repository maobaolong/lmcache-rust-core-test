source env.sh
export LMCACHE_TRACK_USAGE=false PYTHONPATH="$p/y8:$p/extra"
sed '/^        "-m",$/d;s/"lmcache.cli.main",/str(pathlib.Path(__file__).with_name("probe.py")),/' paired.py >probe_client.py
for input in token hash;do
    mkdir -p "probe/$input"
    (cd "probe/$input"; taskset -c 44-51 python "$p/probe_client.py" "$input" 1 15 EL full >out.jsonl 2>err)
done
