#!/bin/bash
#SBATCH -J sym22_linsat
#SBATCH -a 0-9
#SBATCH -c 1
#SBATCH --mem=8G
#SBATCH -t 168:00:00
#SBATCH -o logs/%x_%a.out
# Edit partition/account for your site. Assumes `conda activate mm3x3` and hpc/env/build.sh already run.
set -e; cd "$(dirname "$0")"; mkdir -p logs
JOBS=( $(ls s4_jobs/*.json) ); J=${JOBS[$SLURM_ARRAY_TASK_ID]}; mkdir -p results
python ../../common/linworker.py $J
