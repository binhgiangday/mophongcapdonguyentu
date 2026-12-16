set -eu
source ../activate.sh
export OMP_NUM_THREADS=1
# Replay archived schedule with identical seed and MPI ranks, then reverse box velocity.
sed -e '26,27d' ta.in > reverse.in
cat >> reverse.in <<'END'
unfix pull
fix reverse all deform 1 z vel $(-v_L*0.04) remap x
run 5000
unfix reverse
unfix lat
fix rest all npt temp 300 300 0.1 aniso 0 0 1
run 3000
write_dump all custom/gz ${case}.residual.gz id type x y z
END
for d in 35 0; do
 mpiexec -n 2 lmp -var case pilot$d -var steps 5000 -var eqsteps 1500 -in reverse.in -log reverse$d.log -screen none
done
