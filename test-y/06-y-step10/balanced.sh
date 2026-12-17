# All six permutations, repeated four times. Unchanged one.sh and production.py.
source env.sh
mkdir balanced
cp sample_cpu.py balanced/
cd balanced
for f in one.sh y9 batch native y9.ready batch.ready native.ready src driver;do ln -s "../$f" "$f";done
sed 's|^base="$p"$|base="$(dirname "$p")"|' ../env.sh >env.sh
mkdir tmp evidence clocks
n=321
for block in {1..4}; do
    for order in "y9 batch native" "batch native y9" "native y9 batch" "native batch y9" "y9 native batch" "batch y9 native";do
        n=$((n+1))
        for lane in $order;do
            python sample_cpu.py "$lane" "$n" production
        done
    done
done
