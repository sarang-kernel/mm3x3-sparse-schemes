#!/bin/bash
#SBATCH -J sym22_symsat
#SBATCH -a 0-37
#SBATCH -c 1
#SBATCH --mem=8G
#SBATCH -t 168:00:00
#SBATCH -o logs/%x_%a.out
# Edit partition/account for your site. Assumes `conda activate mm3x3` and hpc/env/build.sh already run.
set -e; cd "$(dirname "$0")"; mkdir -p logs
JOBS=( $(ls trackA_jobs/*.job.json) ); J=${JOBS[$SLURM_ARRAY_TASK_ID]}; mkdir -p results
# symworker.py expects the job json path; edit 'wall' inside the json if your scheduler wall differs
python ../../common/symworker.py $J
