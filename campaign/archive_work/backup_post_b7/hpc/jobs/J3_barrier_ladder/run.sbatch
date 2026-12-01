#!/bin/bash
#SBATCH -J barrier
#SBATCH -a 0-7
#SBATCH -c 1
#SBATCH --mem=16G
#SBATCH -t 96:00:00
#SBATCH -o logs/%x_%a.out
# Edit partition/account for your site. Assumes `conda activate mm3x3` and hpc/env/build.sh already run.
set -e; cd "$(dirname "$0")"; mkdir -p logs
CAP=(161 164 167 170 153 156 145 150); C24=(159 162 165 168 153 156 145 150); D=(1 1 1 1 2 2 3 3)
i=$SLURM_ARRAY_TASK_ID; O=exc_${CAP[$i]}_${C24[$i]}_d${D[$i]}; mkdir -p $O
../../bin/flipbfs_exc ../../data/schemes/smirnov.txt $O ${CAP[$i]} ${C24[$i]} ${D[$i]} 5000000 138 ../../data/schemes/ours138_mod3.txt > $O.log
