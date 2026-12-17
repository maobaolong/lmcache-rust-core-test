source env.sh
mkdir -p optin
sed 's/"--storage-manager", "rust"/"--storage-manager", "rust", "--native-request-keys"/' rpc.py > optin/rpc.py
for lane in y9 batch native;do
    until grep -q " $lane done" server.log;do sleep 2;done
    mkdir "optin/$lane"
    (
        cd "optin/$lane"
        export PYTHONPATH="$p/$lane:$p/extra"
        echo "$(date -u +%FT%TZ) $lane start"
        taskset -c 44-51 python ../rpc.py 55 4,128,512 full full full full full full >balanced.jsonl 2>err
        echo "$(date -u +%FT%TZ) $lane done"
    )
done
