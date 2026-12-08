units metal
atom_style atomic
boundary p p p
read_data cu.lmp
mass 1 63.546
pair_style lj/cut 4.0
pair_coeff 1 1 0.10 2.25
velocity all create 100.0 4928459 mom yes
fix integrate all nve
timestep 0.001
dump trajectory all custom 5 cu.lammpstrj id type x y z
dump_modify trajectory sort id
thermo 5
run 10
