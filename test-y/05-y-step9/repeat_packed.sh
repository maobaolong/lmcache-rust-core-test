source env.sh
mkdir extra-packed
cd extra-packed
for f in next.sh y8 decode keys frames y8.ready decode.ready keys.ready frames.ready src driver;do ln -s "../$f" "$f";done
sed 's|^base="$p"$|base="$(dirname "$p")"|' ../env.sh >env.sh
mkdir tmp evidence
order=(y8 decode keys frames)
for n in {8..21};do
    for i in {0..3};do
        lane=${order[$(((n-1+i)%4))]}
        bash next.sh "$lane" "$((300+n))" packed
    done
done
