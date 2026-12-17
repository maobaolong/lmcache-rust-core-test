source /bench/env.sh
cd /bench
for config in on off;do
  mkdir "src/$config"
  cp -a src/lmcache "src/$config/"
done
python - <<'PY'
from pathlib import Path
p=Path('src/lmcache/v1/multiprocess/object_group_transfer/direct_copy.py')
s=p.read_text()
guard='            and isinstance(memory_objs, HostMemoryBatch)\n'
assert s.count(guard)==1
on=s.replace(guard,'')
start=on.index('        if (\n            is_h2d\n')
stop=on.index('        group_specs.append(',start)
off=on[:start]+on[stop:]
for name,code in [('on',on),('off',off)]:
    (Path('src')/name/p.relative_to('src')).write_text(code)
PY
