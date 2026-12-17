source env.sh
for name in base select scan locks index;do
    bash probe.sh "$name"
    cp "evidence/$name.jsonl" "evidence/$name-external.jsonl"
done
