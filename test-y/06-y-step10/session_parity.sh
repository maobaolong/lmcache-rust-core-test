source env.sh
export PYTHONPATH="$p/native:$p/extra"
taskset -c 52-55 python session_parity.py >parity.log 2>&1 || { tail -12 parity.log;exit 1; }
grep '^chunk_size=' parity.log >evidence/parity.txt
test "$(wc -l <evidence/parity.txt)" -eq 8
