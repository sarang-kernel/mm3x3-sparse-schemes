#!/bin/bash
# Phase 15 planning pilots (not scored): budget 138 with three freed products on four library patterns, and samples of
# 64 freed quintuples at budget 137 on L000 and L022.  One run_q14.sh per question, all started together.
source /ephemeral/sarang/env.sh >/dev/null 2>&1
export PYTHONPATH=/ephemeral/sarang/envs/satlib
export PATH=/ephemeral/sarang/envs/qc/bin:$PATH
cd "$(dirname "$0")"
for P in L000 L003 L030 L100; do bash run_q14.sh pilot15_B3_$P $P 3 138 8 1000 - none 10 > pilot15_B3_$P.out 2>&1 & done
bash run_q14.sh pilot15_L5_L000 L000 5 137 16 1000 - none 20 pilot15_L5_L000_sets.json > pilot15_L5_L000.out 2>&1 &
bash run_q14.sh pilot15_L5_L022 L022 5 137 16 1000 - none 20 pilot15_L5_L022_sets.json > pilot15_L5_L022.out 2>&1 &
wait
echo "$(date -u +%FT%TZ) pilots done" > pilot15.done
