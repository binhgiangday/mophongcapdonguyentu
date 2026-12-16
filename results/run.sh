set -eu
source ../activate.sh
export OMP_NUM_THREADS=1
case "$1" in
 pilot) eq=1500; steps=5000;;
 full) eq=30000; steps=200000;;
 *) exit 2;;
esac
for d in 0 15 25 35; do
 mpiexec -n 2 lmp -var case "$1$d" -var eqsteps "$eq" -var steps "$steps" -in ta.in -log "$1$d.log" -screen none
done
