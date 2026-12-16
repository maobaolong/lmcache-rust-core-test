# Supplemental trials only. Use after the primary node 1 jobs are finished.
source env.sh
mkdir repeat
cd repeat
for item in next.sh old new new.ready old.ready candidate backend7 src;do ln -s "../$item" "$item";done
sed 's|^base="$p"$|base="$(dirname "$p")"|' ../env.sh > env.sh
mkdir -p tmp evidence
for i in {1..14};do
  lanes=(old new)
  if (( i%2==0 ));then lanes=(new old);fi
  for lane in "${lanes[@]}";do
    bash next.sh "$lane" "$i" workers
    if (( i<=7 ));then bash next.sh "$lane" "$i" production;fi
  done
done
