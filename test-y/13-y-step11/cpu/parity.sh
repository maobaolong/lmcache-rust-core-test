source env.sh
for v in base tuned;do
    PYTHONPATH=$p/$v timeout 120 numactl --physcpubind=0-5 --membind=0 python parity.py >"evidence/$v-parity.txt"
done
diff -u evidence/{base,tuned}-parity.txt
