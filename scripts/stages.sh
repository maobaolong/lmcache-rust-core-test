source env.sh
for i in $(seq "$1" "$2");do
  for v in x3 x4 x5 x6 x7;do
   if [[ $3 = main ]];then
    bash one.sh "$v" "$i" public
    if [[ $v != x3 && $v != x4 ]];then
      bash one.sh "$v" "$i" production
      bash one.sh "$v" "$i" inline
    fi
   else
    bash one.sh "$v" "$i" workers
    if [[ $v = x7 ]] && ((i<=3));then bash next.sh "$v" "$i" packed;fi
   fi
  done
done
