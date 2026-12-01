#!/bin/bash
#SBATCH -J trackR
#SBATCH -a 0-63
#SBATCH -c 1
#SBATCH --mem=4G
#SBATCH -t 48:00:00
#SBATCH -o logs/%x_%a.out
# Edit partition/account for your site. Assumes `conda activate mm3x3` and hpc/env/build.sh already run.
set -e; cd "$(dirname "$0")"; mkdir -p logs
RUN=runs/m6_p3; [ -d $RUN/queue ] || python make_jobs.py $RUN 6 --p 3 --timeout 3600
python ../../common/rworker900.py $RUN $SLURM_ARRAY_TASK_ID
