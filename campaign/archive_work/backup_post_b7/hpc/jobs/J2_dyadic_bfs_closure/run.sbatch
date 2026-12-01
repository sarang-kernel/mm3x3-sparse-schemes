#!/bin/bash
#SBATCH -J dyadic_bfs
#SBATCH -a 0-3
#SBATCH -c 1
#SBATCH --mem=120G
#SBATCH -t 48:00:00
#SBATCH -o logs/%x_%a.out
# Edit partition/account for your site. Assumes `conda activate mm3x3` and hpc/env/build.sh already run.
set -e; cd "$(dirname "$0")"; mkdir -p logs
CAPS=(145 146 145 146); STARTS=(smirnov smirnov s138_exact_dyadic s138_exact_dyadic); TG=(s138_exact_dyadic s138_exact_dyadic smirnov smirnov)
C=${CAPS[$SLURM_ARRAY_TASK_ID]}; S=${STARTS[$SLURM_ARRAY_TASK_ID]}; T=${TG[$SLURM_ARRAY_TASK_ID]}; mkdir -p out_${S}_cap$C
DEN=8 CAPN=64 ../../bin/flipbfs_dy ../../data/schemes/$S.txt out_${S}_cap$C $C 40000000 ../../data/schemes/$T.txt > out_${S}_cap$C.log
