source env.sh
if ! test -e diagnostic;then cp -a y7 diagnostic;fi
patch -o diagnostic/lmcache/v1/distributed/l1_manager/rust_dram.py y7/lmcache/v1/distributed/l1_manager/rust_dram.py <candidate.patch
for v in y7 diagnostic diagnostic y7;do
 export LANE=$v PYTHONPATH="$p/$v"
 numactl --physcpubind=56-71 --membind=1 python probe.py
done
