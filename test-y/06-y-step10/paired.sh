# Cover the original mask exactly once, with affinity shared within each triplet.
source env.sh
mkdir paired
cd paired
for f in y9 batch native y9.ready batch.ready native.ready src driver;do ln -s "../$f" "$f";done
sed 's|^base="$p"$|base="$(dirname "$p")"|' ../env.sh >env.sh
mkdir tmp evidence
orders=("y9 batch native" "batch native y9" "native y9 batch" "native batch y9" "y9 native batch" "batch y9 native")
for cpu in {8..39};do
    test -d "/sys/devices/system/cpu/cpu$cpu/node0"
    sed "s/--physcpubind=8-39 /--physcpubind=$cpu /" ../one.sh >one.sh
    grep -q -- "--physcpubind=$cpu --membind=0" one.sh
    for lane in ${orders[$(((cpu-8)%6))]};do
        bash one.sh "$lane" "$((500+cpu))" production
    done
done
