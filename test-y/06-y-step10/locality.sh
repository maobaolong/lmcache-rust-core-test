# Independent same-NUMA control. Keep each driver and memory policy, fix CPU 7.
source env.sh
mkdir locality
cd locality
for f in y9 batch native y9.ready batch.ready native.ready src driver;do ln -s "../$f" "$f";done
sed 's|^base="$p"$|base="$(dirname "$p")"|' ../env.sh >env.sh
sed 's/--physcpubind=8-39 /--physcpubind=7 /' ../one.sh >one.sh
grep -q -- '--physcpubind=7 --membind=0' one.sh
test -d /sys/devices/system/cpu/cpu7/node0
mkdir tmp evidence
order=(y9 batch native)
for n in {1..17};do
    for i in {0..2};do
        lane=${order[$(((n-1+i)%3))]}
        if ((n<=7));then bash one.sh "$lane" "$((300+n))" production;fi
        bash one.sh "$lane" "$((300+n))" inline
    done
done
