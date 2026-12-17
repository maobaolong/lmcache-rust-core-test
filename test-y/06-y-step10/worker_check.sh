# Independent, alternating pairs for the worker latency and fairness.
source env.sh
mkdir extra-workers
cd extra-workers
for f in next.sh y9 native y9.ready native.ready src driver;do ln -s "../$f" "$f";done
sed 's|^base="$p"$|base="$(dirname "$p")"|' ../env.sh >env.sh
mkdir tmp evidence
for n in {1..16};do
    order=(y9 native)
    if ((n%2==0));then order=(native y9);fi
    for lane in "${order[@]}";do
        bash next.sh "$lane" "$((400+n))" workers
    done
done
