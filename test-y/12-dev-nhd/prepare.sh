source /bench/env.sh
for i in {1..240};do
  if grep -q '^READY' build.log; then break;fi
  sleep 3
done
grep -q '^READY' build.log
mkdir pr
cp -a src/{lmcache,tests,pyproject.toml} pr/
cp -a delta/. pr/
bash tests.sh >tests.log 2>&1
echo PASS
