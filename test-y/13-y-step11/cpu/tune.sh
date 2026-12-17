source env.sh
until test -e tuned.ready;do sleep 1;done
bash probe.sh tuned
cp evidence/tuned.jsonl evidence/tuned-external.jsonl
for r in 1 2 3;do
    PYTHONPATH=$p/tuned numactl --physcpubind=0-5 --membind=0 python threads.py >evidence/threads/tuned-$r.jsonl
done
bash stage.sh 8 tuned >tuned-tests.log 2>&1
cp evidence/test8.txt evidence/tuned-tests.txt
