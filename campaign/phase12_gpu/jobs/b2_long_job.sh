#!/bin/bash
# b2_long_job.sh -- one job of the long strict run of Block 2 (PREREG_phase12.md, 'Futility reading and long run').
# Usage: bash b2_long_job.sh FIRST N      units FIRST..FIRST+N-1 (within 0..35) at plus probability 0.002 and cap 165/170,
#                                         seed 5300 + unit number
# Storage rule of the shared node (17 November 2026): kept data lives in /data/ruchita-v2; each run has its own folder
# runs/<run-id> and the job runs from inside it, with checkpoints, logs and caches there; /ephemeral is scratch only.
# The job folder of the harness (in scratch) holds only the uploaded inputs and a copy of the small outputs for harvest.
# Exit status: that of the ladder (0 done or cut by the deadline, 2 failed exact check, 3 failed control, 7 stopped after a
# unit that reported a hit, 8 stopped after a unit whose three tries wrote no checkpoint), or 4 bad arguments, 5 refused (unit already started, or folder/archive exists), 6 setup error.
set -u
FIRST=${1:-}; NUN=${2:-}; NUMRE='^(0|[1-9][0-9]*)$'
if ! { [[ "$FIRST" =~ $NUMRE ]] && [[ "$NUN" =~ $NUMRE ]] && [ "$NUN" -ge 1 ] && [ $(( FIRST + NUN - 1 )) -le 35 ]; }; then
  echo "usage: b2_long_job.sh FIRST N   (N >= 1; units FIRST..FIRST+N-1 within 0..35)"; exit 4; fi
LAST=$(( FIRST + NUN - 1 )); JOB=$PWD; KEEP=/data/ruchita-v2
[ -d $KEEP/runs ] && [ -d $KEEP/outputs ] || { echo "kept-data folders missing under $KEEP"; exit 6; }
# a unit number is never run twice (no replacement units): refuse if an earlier long-run job started any of these units;
# the ladder logs a line 'B2/r3_uKK try N ...' before every try, so units of killed jobs are found as well
for k in $(seq $FIRST $LAST); do
  if grep -qs "^B2/r3_u$(printf %02d $k) try" $KEEP/runs/B2L_*/B2_units.log; then
    echo "unit $k was already started by an earlier long-run job ($(grep -ls "^B2/r3_u$(printf %02d $k) try" $KEEP/runs/B2L_*/B2_units.log | head -1)); not rerun"; exit 5; fi
done
# the run id carries the start time, so a job that started no unit can be followed by another for the same units
RID=B2L_u$(printf %02d $FIRST)-$(printf %02d $LAST)_$(date -u +%Y%m%dT%H%MZ); RUN=$KEEP/runs/$RID
[ -e $KEEP/outputs/$RID.tgz ] && { echo "$KEEP/outputs/$RID.tgz exists; not overwritten"; exit 5; }
mkdir $RUN || { echo "$RUN exists or cannot be made; a run folder is never reused"; exit 5; }
mkdir -p $RUN/.cache/cupy || exit 6
cp -p PREREG_phase12.md R_key.json b2_ladder_cmd.sh b2_stat.py canon_maps.npy ckpt_census.py flipgpu.py flipgpu_kernel.cu hitcheck.py known_keys.json rec_census.py starts_school.npz starts_strict_v2.npz $RUN/ || exit 6
cd $RUN || exit 6
export PERS=$RUN CUPY_CACHE_DIR=$RUN/.cache/cupy
echo "run $RID (units $FIRST to $LAST) in $RUN from job folder $JOB, $(date -u +%FT%TZ)" > run_info.txt
timeout 60 nvidia-smi --query-gpu=index,memory.used,memory.free,utilization.gpu --format=csv,noheader >> run_info.txt 2>&1
bash b2_ladder_cmd.sh 3 0.002 165 $NUN $FIRST > ladder.log 2>&1; RC=$?
echo "ladder exit $RC, $(date -u +%FT%TZ)" >> run_info.txt
# small outputs: one archive in outputs/ (checkpoints stay in the run folder), and a copy in the job folder for harvest
{ tar czf $KEEP/outputs/$RID.tgz --exclude='*.npz' --exclude='.cache' -C $KEEP/runs $RID && cp -p $KEEP/outputs/$RID.tgz $JOB/; } \
  || echo "archive or copy-back failed; the run folder is complete" | tee -a run_info.txt
tail -n 80 ladder.log
exit $RC
