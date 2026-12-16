set -eu
source ../activate.sh
export OMP_NUM_THREADS=1 OVITO_THREAD_COUNT=1
for d in 0 15 25 35; do
 while ! grep -qs 'Total wall time' "$1$d.log"; do
  if grep -qs ERROR "$1$d.log"; then exit 1; fi
  sleep 3
 done
 python micro.py "$1$d"
done
