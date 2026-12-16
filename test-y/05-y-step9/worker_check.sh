# Independent, alternating pairs for the worst individual worker cycles.
source env.sh
mkdir extra-workers
cd extra-workers
for f in next.sh y8 frames y8.ready frames.ready src driver;do ln -s "../$f" "$f";done
sed 's|^base="$p"$|base="$(dirname "$p")"|' ../env.sh >env.sh
mkdir tmp evidence
for n in {1..16};do
    order=(y8 frames)
    if ((n%2==0));then order=(frames y8);fi
    for lane in "${order[@]}";do
        bash next.sh "$lane" "$((400+n))" workers
    done
done
