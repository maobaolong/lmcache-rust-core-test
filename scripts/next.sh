source env.sh
lane=$1;run=$2;kind=$3
v=$lane;impl=rust
if [[ $lane == python ]];then v=line1;impl=python;fi
test -f "$p/$v.ready"
export LANE=$lane PYTHONPATH="$p/$v:$p/mod-$v"
out="$p/evidence/$run/$lane"
mkdir -p "$out"
cd "$p/$v"
if test -s "$out/$kind.json"; then exit 0;fi
pin=(numactl --physcpubind=56-71 --membind=1)
src="$p/driver"
case $lane in x3) src="$p/backend3";; x4|x5|x6) src="$p/backend4";; x7|x8|initial|intermediate|dense) src="$p/backend7";; esac
if [[ $lane == python && ( $kind == public || $kind == workers || $kind == smoke ) ]]; then src="$p/pycontrol";fi
case $kind in
 public) cmd=("$src/runner/production_keys.py" --out-dir "$out/work");;
 smoke) cmd=("$src/runner/production_keys.py" --out-dir "$out/smoke" --objects 20000 --batch 200 --calls 12 --scaling-seconds 0.11 --threads 1,2,4);;
 production|inline|packed) cmd=("$src/$kind.py" "$impl");;
 workers) pin=(numactl --physcpubind=56-71 --membind=1);cmd=("$src/fairness.py");;
esac
note(){ echo "$(date -u +%FT%TZ) $run $lane $kind $1 $(cut -d' ' -f1-3 /proc/loadavg)"|tee -a "$p/evidence/timeline"; }
note start
"${pin[@]}" python "${cmd[@]}" > "$out/$kind.log" 2>&1 || { tail -14 "$out/$kind.log";note failed;exit 1; }
case $kind in
 public) mv "$out/work/"*.json "$out/$kind.tmp";;
 smoke) mv "$out/smoke/"*.json "$out/$kind.tmp";;
 production|inline|packed) grep '^{' "$out/$kind.log" >"$out/$kind.tmp";;
 workers) grep '^{' "$out/$kind.log"|python -c 'import sys,json;data=[json.loads(x) for x in sys.stdin];assert len(data)==5;print(json.dumps(data))' >"$out/$kind.tmp";;
esac
python -c 'import sys,json;assert json.load(open(sys.argv[1]))' "$out/$kind.tmp"
mv "$out/$kind.tmp" "$out/$kind.json"
(cd "$out"; sha256sum "$kind.json" >>SHA256SUMS)
note done
