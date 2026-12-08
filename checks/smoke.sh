#!/usr/bin/env bash
set -euo pipefail

checks_dir=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
source "$checks_dir/../activate.sh"
export OMP_NUM_THREADS=1
mkdir -p "$checks_dir/../.atomistic-tools/results"
output_dir=$(mktemp -d "$checks_dir/../.atomistic-tools/results/run.XXXXXX")
cd "$output_dir"
atomsk --create fcc 3.615 Cu -duplicate 3 3 3 cu.lmp
mpiexec -n 2 lmp -in "$checks_dir/in.cu"
python "$checks_dir/check_trajectory.py"
printf 'Output directory: %s\n' "$PWD"
