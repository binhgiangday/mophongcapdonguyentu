#!/bin/bash
set -eu
source ../activate.sh
export OMP_NUM_THREADS=1
mkdir -p live
exec 9>live/lock
flock -n 9
sha256sum -c SHA256SUMS
for d in 35 0 15 25; do
 c=full$d
 for stage in eq pull; do
  b=live/$c.$stage
  test ! -f "$b.done" || continue
  last=$(ls -t "$b".restart.* 2>/dev/null | head -1)
  log=$b.$(date +%s)
  {
   echo units metal
   if [[ -n $last ]]; then echo read_restart "$last"
   elif [[ $stage == eq ]]; then echo read_data "$c.lmp.gz"
   else echo read_restart "live/$c.eq.done"; fi
   sed -n '4,10p' ta.in
   echo 'thermo_modify flush yes lost error'
   if [[ $stage == eq ]]; then
    if [[ -z $last ]]; then sed -n '11,14p' ta.in; fi
    sed -n '15p' ta.in
    echo "restart 1000 $b.restart.a $b.restart.b"
    echo 'run 30000 upto'
   else
    if [[ -z $last ]]; then
     echo 'reset_timestep 0'
     echo 'run 0'
     echo 'print "$(lz:%.16g)" file live/'$c'.length'
     echo 'variable L equal $(lz)'
    else echo variable L equal "$(cat live/$c.length)"; fi
    sed -n '20,22p' ta.in
    echo 'fix pull all deform 1 z vel $(v_L*0.001) remap x'
    echo 'compute s all stress/atom NULL virial'
    echo 'variable nextframe equal step+((step>=80000)&&(step<160000)?500:5000)' | sed 's/step+((step>=80000)\&\&(step<160000)?500:5000)/step+5000-4500*((step>=80000)\&\&(step<160000))/'
    echo "dump pos all custom/gz 5000 $log.xyz.gz id type x y z"
    echo "dump_modify pos every v_nextframe first yes sort id"
    echo "dump tr all custom/gz 10000 $log.stress.gz id type x y z c_s[1] c_s[2] c_s[3] c_s[4] c_s[5] c_s[6]"
    sed -n '29,30p' ta.in
    echo 'thermo_modify flush yes lost error'
    echo "restart 5000 $b.restart.a $b.restart.b"
    echo 'run 200000 upto'
   fi
   echo "write_restart $b.tmp"
  } > "$log.in"
  mpiexec -n 2 lmp -in "$log.in" -log "$log.log" -screen none
  mv "$b.tmp" "$b.done"
 done
done
