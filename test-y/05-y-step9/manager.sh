# Rotate each round. Use a fresh process per job and a shared y8 within the block.
source env.sh
run() {
    local node=$1 script=$2
    local order=(y8 decode keys frames)
    for n in {1..17};do
        for i in {0..3};do
            local lane=${order[$(((n-1+i)%4))]}
            local jobs=()
            if ((node==0));then
                if ((n<=7));then jobs+=(public production);fi
                jobs+=(inline)
            else
                if ((n<=7));then jobs+=(packed);fi
                if ((n<=14));then jobs+=(workers);fi
            fi
            for suite in "${jobs[@]}";do
                until test -f "$lane.ready";do sleep 2;done
                bash "$script" "$lane" "$((300+n))" "$suite" </dev/null
            done
        done
    done
    echo "$node complete"
}
run 1 next.sh & worker=$!
run 0 one.sh
wait "$worker"
