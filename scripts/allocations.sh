source env.sh
for l in initial intermediate dense x8 step7;do
    LANE="$l" PYTHONPATH="$p/$l" taskset -c 44-51 python lifetime.py 2>&1 | grep -E '^(cold|r|t|u|f|released|w0|w1|w2|end) \(' >"evidence/$l-lifetime.txt"
done
