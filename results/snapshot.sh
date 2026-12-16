set -eu
mkdir -p snapshot
cp live/*.eq.*.log live/*.eq.*.in snapshot/
# Copy the older rotating file while LAMMPS writes the newer generation.
old=$(ls -t live/full35.eq.restart.* | tail -1)
gzip -c "$old" >snapshot/eq.restart.gz
gzip -t snapshot/eq.restart.gz
sha256sum snapshot/eq.restart.gz >snapshot/checkpoint.sha256
