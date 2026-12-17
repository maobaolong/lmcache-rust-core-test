source /bench/env.sh
until grep -q READY build.log;do sleep 1;done
for name in select scan locks index tuned;do
    mkdir -p src/"$name"
    cp -a src/{lmcache,rust,tests,pyproject.toml} src/"$name"/
    (cd "src/$name";git apply "/bench/$name.patch")
    bash stage.sh "$name" > "$name.log" 2>&1
    echo "$name ready"
done
