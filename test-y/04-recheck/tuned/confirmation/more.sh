# In the original build directory after paired.sh. Keep the initial sweep separate.
source env.sh
mkdir more
cd more
for item in one.sh old old.ready new new.ready backend7 candidate src env.sh;do
    ln -s "../tuned/$item" "$item"
done
mkdir -p tmp evidence
for run in {304..317};do
    lanes=(new old)
    if ((run%2==0)); then lanes=(old new);fi
    for lane in "${lanes[@]}";do
        bash one.sh "$lane" "$run" inline
    done
done
