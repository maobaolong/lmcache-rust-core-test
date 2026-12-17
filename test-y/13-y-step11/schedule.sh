source /bench/env.sh
group=$1
shift
mkdir -p "$group"
date -u +%FT%TZ > "$group/begin"
for plan in "$@";do
    IFS=- read -r round variant mode transfer <<<"$plan"
    mkdir "$group/$plan"
    echo "$(date -u +%FT%TZ) $plan $(cut -d' ' -f1-3 /proc/loadavg)"
    (
      cd "$group/$plan"
      backend=full
      case "$variant" in
        python) backend=python;;
        base) ;;
        *) export PYTHONPATH="/bench/src/$variant:/bench/extra";;
      esac
      prog=/bench/driver.py
      if [[ $group = tail ]];then prog=/bench/tail_driver.py; fi
      if [[ $group = wide* || $group = smokew* ]];then prog=/bench/many.py; fi
      flags=()
      if [[ $group = smoke* || $group = route* ]];then flags=(smoke); fi
      if [[ $group = route* ]];then
          sed '/^        "-m",$/d;s/"lmcache.cli.main",/"\/bench\/route.py",/' "$prog" >probe_driver.py
          prog=probe_driver.py
      fi
      python "$prog" "$round" "$mode" "$backend" "$transfer" "${flags[@]}" >rows.jsonl 2>err
      touch done
    )
done
date -u +%FT%TZ > "$group/end"
echo PASS
