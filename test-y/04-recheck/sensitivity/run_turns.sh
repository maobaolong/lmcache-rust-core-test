set -euo pipefail
bash turns.sh 4000,4800,5600,3200 16 8 >turns.data
bash turns.sh 4000,4200,4400,4600 16 10 >fine.data
bash turns.sh 4000,4300 8,16 14 >checkturn.data
