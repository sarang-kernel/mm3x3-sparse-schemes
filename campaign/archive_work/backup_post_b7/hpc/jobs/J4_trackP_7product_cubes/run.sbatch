#!/bin/bash
#SBATCH -J trackP_cc
#SBATCH -a 0-3021%200
#SBATCH -c 1
#SBATCH --mem=4G
#SBATCH -t 12:00:00
#SBATCH -o logs/%x_%a.out
# Edit partition/account for your site. Assumes `conda activate mm3x3` and hpc/env/build.sh already run.
set -e; cd "$(dirname "$0")"; mkdir -p logs
# one cube per array task: cube i of cubes.jsonl; ccworker.py documents the queue format — here we call its single-cube entry point
LINE=$(sed -n "$((SLURM_ARRAY_TASK_ID+1))p" cubes.jsonl); CASE=$(echo $LINE | python -c "import sys,json; print(json.load(sys.stdin)['case'])"); PAT=$(echo $LINE | python -c "import sys,json; print(json.load(sys.stdin)['pattern'])")
mkdir -p results; timeout 11h python ../../common/ccworker.py cases.json $CASE $PAT results >> results/cc_$SLURM_ARRAY_TASK_ID.jsonl
