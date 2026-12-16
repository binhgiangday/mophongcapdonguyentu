set -eu
source ../activate.sh
export OVITO_THREAD_COUNT=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
for d in 35 0 15 25; do
 until [ -f live/full$d.pull.done ]; do sleep 30; done
 cp live/full$d.*.in live/full$d.*.log snapshot/
 python full_dxa.py "$d"
done
