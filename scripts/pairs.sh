source env.sh
for i in $(seq "$2" "$3");do
  order=(step7 "${4:-x8}")
  if ((i%2));then order=("${4:-x8}" step7);fi
  for lane in "${order[@]}";do
    if [[ $1 = packed ]];then bash next.sh "$lane" "$i" packed
    elif [[ $1 = full ]];then
      for group in public production inline;do bash one.sh "$lane" "$i" "$group"; done
    else bash one.sh "$lane" "$i" "$1";fi
  done
done
