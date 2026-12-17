source env.sh
mkdir extra-inline
cd extra-inline
for f in one.sh y9 batch native y9.ready batch.ready native.ready src driver;do ln -s "../$f" "$f";done
sed 's|^base="$p"$|base="$(dirname "$p")"|' ../env.sh >env.sh
mkdir tmp evidence
order=(y9 batch native)
for n in {18..34};do
    for i in {0..2};do
        lane=${order[$(((n-1+i)%3))]}
        bash one.sh "$lane" "$((300+n))" inline
    done
done
