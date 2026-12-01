#!/bin/bash
#SBATCH -J dy_census
#SBATCH -a 0-317%40
#SBATCH -c 1
#SBATCH --mem=40G
#SBATCH -t 12:00:00
#SBATCH -o logs/%x_%a.out
# Edit partition/account for your site. Assumes `conda activate mm3x3` and hpc/env/build.sh already run.
set -e; cd "$(dirname "$0")"; mkdir -p logs
python - <<'EOF'
import json,os,subprocess,sys
jobs=json.load(open('../../data/census_jobs.json')); i=int(os.environ['SLURM_ARRAY_TASK_ID']); name,f,sup=jobs[i]
f=os.path.basename(f); src=f'../../data/schemes/{f}' if os.path.exists(f'../../data/schemes/{f}') else f'reps/{f}'
os.makedirs(name,exist_ok=True); cap=sup+4
subprocess.run(['../../bin/flipbfs_dy',src,name,str(cap),'15000000','../../data/schemes/s138_exact_dyadic.txt'],env=dict(os.environ,DEN='8',CAPN='64'),stdout=open(name+'.log','w'))
EOF
