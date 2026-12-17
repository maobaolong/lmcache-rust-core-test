source env.sh
export LMCACHE_TRACK_USAGE=false WORKERS=1
sed '/^        "-m",$/d;s/"lmcache.cli.main",/str(pathlib.Path(__file__).with_name("probe.py")),/' driven.py >probe_client.py
for MODE in hash token;do
    for lane in y8 y9;do
        export MODE PYTHONPATH="$p/$lane:$p/extra"
        mkdir -p probe/$lane-$MODE
        (cd probe/$lane-$MODE; taskset -c 20-27 python "$p/probe_client.py" 15 4,128,512 full > out.jsonl 2>err)
    done
done
