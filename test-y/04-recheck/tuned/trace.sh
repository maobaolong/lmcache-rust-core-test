# From the primary build root after verify.sh
source env.sh
cd tuned
test ! -e trace
cp ../{run.sh,trace.py,hooks.py} .
bash run.sh 55 4,128,512 python rust full full python rust rust full python python full rust rust python full full rust python
mkdir -p profile
cp trace/trace.jsonl profile/
for file in trace/timeline.client trace/*.server;do
    gzip -n -c "$file" > "profile/$(basename "$file").gz"
done
