source env.sh
mkdir extra-packed
cd extra-packed
for f in next.sh y9 batch native y9.ready batch.ready native.ready src driver;do ln -s "../$f" "$f";done
sed 's|^base="$p"$|base="$(dirname "$p")"|' ../env.sh >env.sh
mkdir tmp evidence
order=(y9 batch native)
for n in {8..21};do
    for i in {0..2};do
        lane=${order[$(((n-1+i)%3))]}
        bash next.sh "$lane" "$((300+n))" packed
    done
done
