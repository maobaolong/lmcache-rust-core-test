source env.sh
if [[ ! -d candidate ]];then
 cp -R driver candidate
 sed -i 's/from lmcache.v1.distributed.api import ipc_key_to_native_batch/from lmcache.v1.distributed.rust_backend.api import ipc_key_to_native_batch/' candidate/packed.py
 sed -i 's/case $lane in x3)/case $lane in new) src="$p\/candidate";; x3)/' one.sh next.sh
fi
schedule() {
    local node=$1 driver=$2
    while read -r phase numa run lane suite;do
        [[ $numa == "$node" ]] || continue
        v=$lane
        if [[ $v == python ]];then v=line1;fi
        until [[ -f "$v.ready" ]]; do sleep 2;done
        bash "$driver" "$lane" "$run" "$suite" </dev/null
    done < plan.tsv
    echo "$node COMPLETE"
}
schedule 1 next.sh & aux=$!
schedule 0 one.sh
wait "$aux"
