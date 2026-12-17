source env.sh
until test -e evidence/14/tuned/packed.json;do sleep 2;done
for r in 15 16 17 18;do
    order=(tuned base)
    if ((r%2));then order=(base tuned);fi
    for name in "${order[@]}";do bash packed.sh "$name" "$r" packed;done
done
