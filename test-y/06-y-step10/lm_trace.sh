# Reuse the existing CPU transfer hook in an independent Full-only trial.
source env.sh
for mode in token hash;do
    base_driver="$p/lm_driven.py"
    if [[ "$mode" == hash ]];then base_driver="$p/hash-study/lm_driven.py";fi
    for lane in y9 batch native;do
        path="$p/shm-trace/$mode/$lane"
        mkdir -p "$path"
        cp "$p/probe.py" "$path"
        sed -e '/^        "-m",$/d' -e 's/"lmcache.cli.main"/"probe.py"/' -e 's/rows.append(\[(lookup - ts) \/ 1e6, (end - ts) \/ 1e6\])/rows.append([ts, lookup, end])/' "$base_driver" >"$path/test.py"
        grep -q 'rows.append(\[ts, lookup, end\])' "$path/test.py"
        echo "$(date -u +%FT%TZ) $mode $lane"
        (
            cd "$path"
            export PYTHONPATH="$p/$lane:$p/extra"
            taskset -c 52-55 python test.py 55 4,128,512 full >raw.jsonl 2>err || { tail -8 err;exit 1; }
        )
    done
done
