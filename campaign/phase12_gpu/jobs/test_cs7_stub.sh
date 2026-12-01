#!/bin/bash
# dry run of change set 7 with stub commands (no GPU, no python); scratch only
set -u
T=/ephemeral/sarang/scratch/mm3x3_test_cs7; rm -rf $T; mkdir -p $T/stub/bin $T/keep/runs $T/keep/outputs
S=$T/stub; B=$S/bin
cat > $S/env.sh <<EOS
export PATH=$B:\$PATH
EOS
cat > $B/python <<'EOS'
#!/bin/bash
case "$1" in
  -c) echo /nonexistent ;;
  -) cat > /dev/null; echo "CONTROL_OK 139 {}" ;;
  flipgpu.py) shift; out=""; seed=""; cap=""; cp=""; pp=""
     while [ $# -gt 0 ]; do case "$1" in --out) out=$2;; --seed) seed=$2;; --cap) cap=$2;; --cap-plus) cp=$2;; --pplus) pp=$2;; esac; shift; done
     echo "call out=$out seed=$seed cap=$cap/$cp pplus=$pp PERS=${PERS:-unset} CUPY=${CUPY_CACHE_DIR:-unset} pwd=$(basename $PWD)" >> $STUBLOG
     mkdir -p $out
     if [ "$out" = "${ALLFAIL:-none}" ]; then rmdir $out 2>/dev/null; exit 1; fi
     if [ "$out" = "${TRYFAIL:-none}" ] && [ ! -f $STUBDIR/tried_${out//\//_} ]; then touch $STUBDIR/tried_${out//\//_} $out/hitmark; exit 1; fi
     echo '{}' > $out/summary.json; echo x > $out/ckpt.npz; exit 0 ;;
  hitcheck.py) { [ "$2" = "${HITUNIT:-none}" ] || [ -f "$2/hitmark" ]; } && echo "HIT stub $2"; exit 0 ;;
  *) exit 0 ;;
esac
EOS
cat > $B/gpu-run <<'EOS'
#!/bin/bash
while [ $# -gt 0 ] && [ "$1" != "--" ]; do shift; done; shift; exec "$@"
EOS
cat > $B/nvidia-smi <<'EOS'
#!/bin/bash
case "$*" in *memory.free*nounits*) echo "1, 60000"; echo "4, 70000";; *) echo "0 %, 100 MiB, 80000 MiB";; esac
EOS
cat > $B/sleep <<'EOS'
#!/bin/bash
exit 0
EOS
cat > $B/sha256sum <<'EOS'
#!/bin/bash
exit 0
EOS
chmod +x $B/*
export STUBDIR=$S STUBLOG=$S/calls.log
cat > $S/old.sh <<'EOS_OLD'
# Block 2 ladder (PREREG 'Amendments after council round 3', Block 2 decision rules; operational amendment and code review loop X1).
# Usage: bash b2_ladder_cmd.sh 1            rung 1: plus probability 0.002, 0.0005, 0.0001 at cap 155/160, three seeds each
#        bash b2_ladder_cmd.sh 2 PPLUS      rung 2: caps 150/155 and 165/170 at the rung-1 choice PPLUS, three seeds each
# Every unit: 262,144 walks, exactly 30,000,000 steps per walk (--max-steps), wall limit 180 minutes, starts_strict_v2.npz,
# T 0.3 to 2.0, rank cap 24, record threshold 138, record gap 2e7, nbest 2000, its own seed.
source /ephemeral/sarang/env.sh
SP=$(python -c "import site;print(site.getsitepackages()[0])")
for d in $SP/nvidia/*; do if [ -f "$d/include/cuda_runtime.h" ]; then export CUDA_PATH=$d; break; fi; done
LIBS=$(ls -d $SP/nvidia/*/lib 2>/dev/null | tr '\n' ':'); export LD_LIBRARY_PATH="${LIBS}${LD_LIBRARY_PATH}"
set +e
RUNG=$1; PSEL=$2
# arguments are checked before any GPU work (exit 4); the job exits 2 only when the ladder stopped on a failed exact check
if ! { [ "$RUNG" = "1" ] || { [ "$RUNG" = "2" ] && [ -n "$PSEL" ]; }; }; then echo "usage: b2_ladder_cmd.sh 1 | b2_ladder_cmd.sh 2 PPLUS"; exit 4; fi
sha256sum PREREG_phase12.md b2_ladder_cmd.sh flipgpu.py flipgpu_kernel.cu starts_strict_v2.npz starts_school.npz ckpt_census.py \
  rec_census.py hitcheck.py b2_stat.py canon_maps.npy R_key.json known_keys.json
T0=$(date +%s); DEADLINE=$(( T0 + 36000 ))
PERS=/ephemeral/sarang/scratch/mm3x3_w3; JD=$(basename $PWD); mkdir -p $PERS/B2/$JD
# --- GPU choice and duty (as for G04: GPU 1 when it has 16 GB free, else the freest such GPU, else GPU 1; duty 0.9) ---
pick_gpu() { timeout 60 nvidia-smi --query-gpu=index,memory.free --format=csv,noheader,nounits | tr -d ' ' | sort -t, -k2 -nr | \
  awk -F, -v n=16384 '$1 ~ /^[0-9]+$/ && $2 ~ /^[0-9]+$/ && $2+0 >= n { if (g == "") g = $1; if ($1 == 1) one = 1 } END { print (one ? 1 : (g == "" ? 1 : g)) }'; }
export GPU_DUTY=0.9
GPU=$(pick_gpu); G="gpu-run -g $GPU -m 8 -c 4 -- python flipgpu.py"; echo "control on GPU $GPU, GPU_DUTY $GPU_DUTY"
# --- control: schoolbook over F3, 3 minutes; the ladder runs only if it passes ---
$G --starts starts_school.npz --p 3 --nwalk 65536 --minutes 3 --tgt 23 --rank-cap 28 --cap 400 --cap-plus 400 --pplus 0 --tmin 0.5 --tmax 3 --rec-thr 139 --seed 31 --out ctl_school 2>&1 | tail -n 2
python - <<'EOF' > ctl_school.verdict
import json, os
try:
    s = json.load(open("ctl_school/summary.json")); v = s["verify"]
    ok = (v["current_valid"] == v["sample"] and v["current_support_consistent"] == v["sample"] and v["best_valid"] == v["best_written"]
          and v["records_valid"] == v["records"] and s["min_best_support"] is not None and s["min_best_support"] <= 141)
    print("CONTROL_OK" if ok else "CONTROL_FAILED", s["min_best_support"], json.dumps(v))
except Exception as e:
    print("CONTROL_FAILED", repr(e)[:200])
EOF
cat ctl_school.verdict
if ! grep -q CONTROL_OK ctl_school.verdict; then echo "control failed; ladder not run"; exit 3; fi
# --- unit list, seed-major so that a cut job leaves every configuration with about as many units ---
UNITS=()
if [ "$RUNG" = "1" ]; then
  for k in 0 1 2; do for pp in 0.002 0.0005 0.0001; do UNITS+=("$pp 155 $k"); done; done
elif [ "$RUNG" = "2" ] && [ -n "$PSEL" ]; then
  for k in 0 1 2; do for cap in 150 165; do UNITS+=("$PSEL $cap $k"); done; done
fi
mkdir -p B2; LASTC=""; n=0
for spec in "${UNITS[@]}"; do
  set -- $spec; PL=$1; C=$2; K=$3; SEED=$(( 5000 + 100 * RUNG + n )); U=B2/r${RUNG}_u$(printf %02d $n)
  for TRY in 1 2 3; do
    [ $(( DEADLINE - $(date +%s) )) -lt 4500 ] && { echo "$U not started: under 75 minutes to the deadline (a unit needs about 55)" >> B2_units.log; break 2; }
    # the driver's wall limit is capped by the time left, so that a slow unit still writes its summary (code review loop Y1 S4)
    MIN=$(( (DEADLINE - $(date +%s) - 900) / 60 )); [ $MIN -gt 180 ] && MIN=180
    GPU=$(pick_gpu); G="gpu-run -g $GPU -m 8 -c 4 -- python flipgpu.py"
    echo "$U try $TRY pplus $PL cap $C seed $SEED gpu $GPU: $(timeout 30 nvidia-smi -i $GPU --query-gpu=utilization.gpu,memory.used,memory.free --format=csv,noheader 2>&1)" >> B2_units.log
    $G --starts starts_strict_v2.npz --p 3 --nwalk 262144 --steps 2000 --minutes $MIN --max-steps 30000000 --tgt 23 --rank-cap 24 \
       --cap $C --cap-plus $(( C + 5 )) --pplus $PL --tmin 0.3 --tmax 2.0 --rec-thr 138 --rec-gap 20000000 --seed $SEED --nbest 2000 \
       --out $U 2>&1 | tail -n 4 > $U.out; RC=${PIPESTATUS[0]}
    echo "$U rc=$RC" >> B2_units.log
    [ -f $U/summary.json ] && break
    if [ -f $U/ckpt.npz ]; then echo "$U stopped after its first checkpoint: kept as partial (not ranked)" >> B2_units.log; break; fi
    HT=$(python hitcheck.py $U 138 2>&1); [ -n "$HT" ] && echo "$U try $TRY hitcheck: $HT" >> B2_units.log
    echo "$HT" | grep -q '^HIT' && { echo "$HT" > $PERS/B2/$JD/HIT_$(basename $U)_try$TRY; echo "!!! ${U}_try$TRY: $HT" | tee -a B2_units.log; }
    echo "$U wrote no checkpoint; kept as ${U}_try$TRY" >> B2_units.log; [ -d $U ] && mv $U ${U}_try$TRY
    [ $TRY -lt 3 ] && sleep 300
  done
  # hit test: strict track, support <= 138 or rank < 23 is an event (PREREG 'What counts')
  HC=$(python hitcheck.py $U 138 2>&1) || HC="$HC HITCHECK_ERROR"; [ -n "$HC" ] && echo "$U hitcheck: $HC" >> B2_units.log
  if echo "$HC" | grep -qE '^HIT|^VERIFY_FAILED|HITCHECK_ERROR|^BAD_SUMMARY'; then echo "$HC" > $PERS/B2/$JD/HIT_$(basename $U); echo "!!! $U: $HC" | tee -a B2_units.log; fi
  CK=$PERS/B2/$JD/$(basename $U)_ckpt.npz
  [ "$RC" = "2" ] && [ ! -f $U/summary.json ] && echo "$U rc 2 without summary.json (not an exact-check failure)" >> B2_units.log
  if { [ "$RC" = "2" ] && [ -f $U/summary.json ]; } || echo "$HC" | grep -q '^VERIFY_FAILED' || grep -q 'EXACT CHECK FAILED' $U.out 2>/dev/null; then
    [ -f $U/ckpt.npz ] && mv -n $U/ckpt.npz $CK   # kept: candidates of a failed run still go to W2
    echo "$U failed its exact checks; ladder stopped" | tee -a B2_units.log; FAIL=2; break; fi
  # checkpoint to the persistent folder, then census and statistic there, one at a time
  [ -n "$LASTC" ] && wait $LASTC
  ( [ -f $U/ckpt.npz ] && mv -n $U/ckpt.npz $CK; [ -f $CK ] && { nice -n 10 python ckpt_census.py $CK $U/ck 23 141 starts_strict_v2.npz 3 > $U/ck.log 2>&1; \
      nice -n 10 python b2_stat.py $CK starts_strict_v2.npz $U/summary.json $U/stat.json 3 $PL $C > $U/stat.log 2>&1; } ) &
  LASTC=$!
  n=$(( n + 1 ))
done
[ -n "$LASTC" ] && wait $LASTC
echo "== units"; cat B2_units.log | tail -n 60
echo "== statistics (config, ranked, levels)"
for d in B2/r${RUNG}_u*/; do python -c "import json,sys;s=json.load(open(sys.argv[1]+'stat.json'));print(sys.argv[1],s['config']['pplus'],s['config']['cap'],s['ranked'],json.dumps(s['levels']))" $d 2>/dev/null || echo "$d no stat"; done
ls $PERS/B2/$JD/HIT_* 2>/dev/null || true
exit ${FAIL:-0}
EOS_OLD
cat > $S/new.sh <<'EOS_NEW'
# Block 2 ladder (PREREG 'Amendments after council round 3', Block 2 decision rules; operational amendment and code review loop X1).
# Usage: bash b2_ladder_cmd.sh 1            rung 1: plus probability 0.002, 0.0005, 0.0001 at cap 155/160, three seeds each
#        bash b2_ladder_cmd.sh 2 PPLUS      rung 2: caps 150/155 and 165/170 at the rung-1 choice PPLUS, three seeds each
#        bash b2_ladder_cmd.sh 3 PPLUS CAP N FIRST   long strict run: N units at one configuration, unit numbers FIRST..FIRST+N-1
#                                           (seed 5300 + unit number), same unit definition; a hit ends the job after that unit
# Every unit: 262,144 walks, exactly 30,000,000 steps per walk (--max-steps), wall limit 180 minutes, starts_strict_v2.npz,
# T 0.3 to 2.0, rank cap 24, record threshold 138, record gap 2e7, nbest 2000, its own seed.
source /ephemeral/sarang/env.sh
SP=$(python -c "import site;print(site.getsitepackages()[0])")
for d in $SP/nvidia/*; do if [ -f "$d/include/cuda_runtime.h" ]; then export CUDA_PATH=$d; break; fi; done
LIBS=$(ls -d $SP/nvidia/*/lib 2>/dev/null | tr '\n' ':'); export LD_LIBRARY_PATH="${LIBS}${LD_LIBRARY_PATH}"
set +e
RUNG=$1; PSEL=$2; CSEL=$3; NUN=$4; FIRST=$5
# arguments are checked before any GPU work (exit 4); the job exits 2 only when the ladder stopped on a failed exact check,
# 7 when a mode-3 job stopped after a unit that reported a hit, and 8 when a mode-3 unit had three tries without a checkpoint
NUMRE='^(0|[1-9][0-9]*)$'   # decimal without leading zeros (a leading zero would be read as octal below)
if ! { [ "$RUNG" = "1" ] || { [ "$RUNG" = "2" ] && [ -n "$PSEL" ]; } || { [ "$RUNG" = "3" ] && [ -n "$PSEL" ] && [[ "$CSEL" =~ $NUMRE ]] && [[ "$NUN" =~ $NUMRE ]] && [[ "$FIRST" =~ $NUMRE ]]; }; }; then
  echo "usage: b2_ladder_cmd.sh 1 | b2_ladder_cmd.sh 2 PPLUS | b2_ladder_cmd.sh 3 PPLUS CAP N FIRST"; exit 4; fi
sha256sum PREREG_phase12.md b2_ladder_cmd.sh flipgpu.py flipgpu_kernel.cu starts_strict_v2.npz starts_school.npz ckpt_census.py \
  rec_census.py hitcheck.py b2_stat.py canon_maps.npy R_key.json known_keys.json
T0=$(date +%s); DEADLINE=$(( T0 + 36000 )); [ "$RUNG" = "3" ] && DEADLINE=$(( T0 + 43200 ))
# a unit starts only with this much time left; mode 3 keeps 90 minutes so that a started unit always gets a wall limit of 75 minutes or more
MARGIN=4500; [ "$RUNG" = "3" ] && MARGIN=5400
# checkpoints go to PERS: the kept-data run folder when the caller sets it (long run), else the old scratch folder (rungs 1 and 2)
PERS=${PERS:-/ephemeral/sarang/scratch/mm3x3_w3}; JD=$(basename $PWD); mkdir -p $PERS/B2/$JD
# --- GPU choice and duty (as for G04: GPU 1 when it has 16 GB free, else the freest such GPU, else GPU 1; duty 0.9) ---
pick_gpu() { timeout 60 nvidia-smi --query-gpu=index,memory.free --format=csv,noheader,nounits | tr -d ' ' | sort -t, -k2 -nr | \
  awk -F, -v n=16384 '$1 ~ /^[0-9]+$/ && $2 ~ /^[0-9]+$/ && $2+0 >= n { if (g == "") g = $1; if ($1 == 1) one = 1 } END { print (one ? 1 : (g == "" ? 1 : g)) }'; }
export GPU_DUTY=0.9
GPU=$(pick_gpu); G="gpu-run -g $GPU -m 8 -c 4 -- python flipgpu.py"; echo "control on GPU $GPU, GPU_DUTY $GPU_DUTY"
# --- control: schoolbook over F3, 3 minutes; the ladder runs only if it passes ---
$G --starts starts_school.npz --p 3 --nwalk 65536 --minutes 3 --tgt 23 --rank-cap 28 --cap 400 --cap-plus 400 --pplus 0 --tmin 0.5 --tmax 3 --rec-thr 139 --seed 31 --out ctl_school 2>&1 | tail -n 2
python - <<'EOF' > ctl_school.verdict
import json, os
try:
    s = json.load(open("ctl_school/summary.json")); v = s["verify"]
    ok = (v["current_valid"] == v["sample"] and v["current_support_consistent"] == v["sample"] and v["best_valid"] == v["best_written"]
          and v["records_valid"] == v["records"] and s["min_best_support"] is not None and s["min_best_support"] <= 141)
    print("CONTROL_OK" if ok else "CONTROL_FAILED", s["min_best_support"], json.dumps(v))
except Exception as e:
    print("CONTROL_FAILED", repr(e)[:200])
EOF
cat ctl_school.verdict
if ! grep -q CONTROL_OK ctl_school.verdict; then echo "control failed; ladder not run"; exit 3; fi
# --- unit list, seed-major so that a cut job leaves every configuration with about as many units ---
UNITS=()
if [ "$RUNG" = "1" ]; then
  for k in 0 1 2; do for pp in 0.002 0.0005 0.0001; do UNITS+=("$pp 155 $k"); done; done
elif [ "$RUNG" = "2" ] && [ -n "$PSEL" ]; then
  for k in 0 1 2; do for cap in 150 165; do UNITS+=("$PSEL $cap $k"); done; done
elif [ "$RUNG" = "3" ]; then
  for k in $(seq 1 $NUN); do UNITS+=("$PSEL $CSEL $k"); done
fi
mkdir -p B2; LASTC=""; n=0; [ "$RUNG" = "3" ] && n=$FIRST
for spec in "${UNITS[@]}"; do
  set -- $spec; PL=$1; C=$2; K=$3; SEED=$(( 5000 + 100 * RUNG + n )); U=B2/r${RUNG}_u$(printf %02d $n); UHIT=""
  for TRY in 1 2 3; do
    if [ $(( DEADLINE - $(date +%s) )) -lt $MARGIN ]; then
      if [ $TRY -eq 1 ]; then echo "$U not started: under $(( MARGIN / 60 )) minutes to the deadline (ladder units took 38 to 65 wall minutes)" >> B2_units.log
      else echo "$U try $TRY not started: under $(( MARGIN / 60 )) minutes to the deadline (unit already started; counts as killed)" >> B2_units.log; fi
      [ "$RUNG" = "3" ] && [ -n "$UHIT" ] && HITSTOP=7
      break 2; fi
    # the driver's wall limit is capped by the time left, so that a slow unit still writes its summary (code review loop Y1 S4)
    MIN=$(( (DEADLINE - $(date +%s) - 900) / 60 )); [ $MIN -gt 180 ] && MIN=180
    GPU=$(pick_gpu); G="gpu-run -g $GPU -m 8 -c 4 -- python flipgpu.py"
    echo "$U try $TRY pplus $PL cap $C seed $SEED gpu $GPU: $(timeout 30 nvidia-smi -i $GPU --query-gpu=utilization.gpu,memory.used,memory.free --format=csv,noheader 2>&1)" >> B2_units.log
    $G --starts starts_strict_v2.npz --p 3 --nwalk 262144 --steps 2000 --minutes $MIN --max-steps 30000000 --tgt 23 --rank-cap 24 \
       --cap $C --cap-plus $(( C + 5 )) --pplus $PL --tmin 0.3 --tmax 2.0 --rec-thr 138 --rec-gap 20000000 --seed $SEED --nbest 2000 \
       --out $U 2>&1 | tail -n 4 > $U.out; RC=${PIPESTATUS[0]}
    echo "$U rc=$RC" >> B2_units.log
    [ -f $U/summary.json ] && break
    if [ -f $U/ckpt.npz ]; then echo "$U stopped after its first checkpoint: kept as partial (not ranked)" >> B2_units.log; break; fi
    HT=$(python hitcheck.py $U 138 2>&1); [ -n "$HT" ] && echo "$U try $TRY hitcheck: $HT" >> B2_units.log
    echo "$HT" | grep -q '^HIT' && { echo "$HT" > $PERS/B2/$JD/HIT_$(basename $U)_try$TRY; echo "!!! ${U}_try$TRY: $HT" | tee -a B2_units.log; UHIT=1; }
    echo "$U wrote no checkpoint; kept as ${U}_try$TRY" >> B2_units.log; [ -d $U ] && mv $U ${U}_try$TRY
    [ $TRY -lt 3 ] && sleep 300
  done
  # hit test: strict track, support <= 138 or rank < 23 is an event (PREREG 'What counts')
  HC=$(python hitcheck.py $U 138 2>&1) || HC="$HC HITCHECK_ERROR"; [ -n "$HC" ] && echo "$U hitcheck: $HC" >> B2_units.log
  if echo "$HC" | grep -qE '^HIT|^VERIFY_FAILED|HITCHECK_ERROR|^BAD_SUMMARY'; then echo "$HC" > $PERS/B2/$JD/HIT_$(basename $U); echo "!!! $U: $HC" | tee -a B2_units.log; fi
  CK=$PERS/B2/$JD/$(basename $U)_ckpt.npz
  [ "$RC" = "2" ] && [ ! -f $U/summary.json ] && echo "$U rc 2 without summary.json (not an exact-check failure)" >> B2_units.log
  if { [ "$RC" = "2" ] && [ -f $U/summary.json ]; } || echo "$HC" | grep -q '^VERIFY_FAILED' || grep -q 'EXACT CHECK FAILED' $U.out 2>/dev/null; then
    [ -f $U/ckpt.npz ] && mv -n $U/ckpt.npz $CK   # kept: candidates of a failed run still go to W2
    echo "$U failed its exact checks; ladder stopped" | tee -a B2_units.log; FAIL=2; break; fi
  # checkpoint to the persistent folder, then census and statistic there, one at a time
  [ -n "$LASTC" ] && wait $LASTC
  ( [ -f $U/ckpt.npz ] && mv -n $U/ckpt.npz $CK; [ -f $CK ] && { nice -n 10 python ckpt_census.py $CK $U/ck 23 141 starts_strict_v2.npz 3 > $U/ck.log 2>&1; \
      nice -n 10 python b2_stat.py $CK starts_strict_v2.npz $U/summary.json $U/stat.json 3 $PL $C > $U/stat.log 2>&1; } ) &
  LASTC=$!
  # mode 3: a hit in the unit or in any of its tries ends the job after this unit (exit 7), so that the states go to W2 first
  if [ "$RUNG" = "3" ] && { echo "$HC" | grep -q '^HIT' || [ -n "$UHIT" ]; }; then echo "$U reported a hit: the long-run job stops after this unit (its states go to W2 first)" | tee -a B2_units.log; HITSTOP=7; break; fi
  # mode 3: three tries without a checkpoint (for example the GPU wrapper refusing at start) stop the job (exit 8), so that the
  # cause is looked at before more unit numbers are used up
  if [ "$RUNG" = "3" ] && [ ! -d $U ]; then echo "$U: three tries without a checkpoint; the long-run job stops after this unit" | tee -a B2_units.log; HITSTOP=8; break; fi
  n=$(( n + 1 ))
done
[ -n "$LASTC" ] && wait $LASTC
echo "== units"; cat B2_units.log | tail -n 60
echo "== statistics (config, ranked, levels)"
for d in B2/r${RUNG}_u*/; do python -c "import json,sys;s=json.load(open(sys.argv[1]+'stat.json'));print(sys.argv[1],s['config']['pplus'],s['config']['cap'],s['ranked'],json.dumps(s['levels']))" $d 2>/dev/null || echo "$d no stat"; done
ls $PERS/B2/$JD/HIT_* 2>/dev/null || true
exit ${FAIL:-${HITSTOP:-0}}
EOS_NEW
cat > $S/wrap.sh <<'EOS_WR'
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
EOS_WR
for f in old new; do sed -i "s#source /ephemeral/sarang/env.sh#source $S/env.sh#" $S/$f.sh; done
sed -i "s#^PERS=/ephemeral/sarang/scratch/mm3x3_w3;#PERS=$T/pers_old;#" $S/old.sh; grep -c "mm3x3_w3" $S/old.sh $S/new.sh
sed -i "s#KEEP=/data/ruchita-v2#KEEP=$T/keep#" $S/wrap.sh
echo "== bash -n"; for f in old new wrap; do bash -n $S/$f.sh && echo "$f syntax ok"; done
run() {  # name script args...
  local name=$1; shift; local sc=$1; shift; mkdir -p $T/w_$name; cd $T/w_$name; : > $STUBLOG
  PERS=$T/pers_$name bash $S/$sc.sh "$@" > out.txt 2>&1; echo "rc=$?" > rc.txt; cp $STUBLOG calls.txt; cd $T; }
echo "== modes 1 and 2: old against new"
run o1 old 1; run n1 new 1; run o2 old 2 0.002; run n2 new 2 0.002
for m in 1 2; do diff <(sed 's/ PERS=.*//' $T/w_o$m/calls.txt) <(sed 's/ PERS=.*//' $T/w_n$m/calls.txt) > /dev/null && echo "mode $m calls identical ($(wc -l < $T/w_n$m/calls.txt) calls)" || echo "mode $m calls DIFFER"; \
  diff <(sed -e "s#pers_o[0-9]#P#g" -e "s#pers_old#P#g" $T/w_o$m/B2_units.log) <(sed -e "s#pers_n[0-9]#P#g" $T/w_n$m/B2_units.log) > /dev/null && echo "mode $m B2_units.log identical" || echo "mode $m B2_units.log DIFFERS"; \
  echo "mode $m rc old $(cat $T/w_o$m/rc.txt) new $(cat $T/w_n$m/rc.txt)"; done
echo "== mode 3 bad arguments"
for a in "3 0.002 165 9" "3 0.002 165 09 0" "3 0.002 165 9 x"; do mkdir -p $T/w_bad; cd $T/w_bad; bash $S/new.sh $a > /dev/null 2>&1; echo "args [$a] rc=$?"; cd $T; done
echo "== mode 3 units 9..11"
run m3 new 3 0.002 165 3 9; sed 's/ CUPY=.*//' $T/w_m3/calls.txt | grep -v ctl_school; cat $T/w_m3/rc.txt
echo "== mode 3 hit in final hitcheck of u10"
HITUNIT=B2/r3_u10 run h3 new 3 0.002 165 3 9; grep -c "out=B2/r3" $T/w_h3/calls.txt; grep "reported a hit" $T/w_h3/B2_units.log; cat $T/w_h3/rc.txt
echo "== mode 3 hit in a failed first try of u10"
TRYFAIL=B2/r3_u10 run t3 new 3 0.002 165 3 9; grep "out=B2/r3" $T/w_t3/calls.txt | sed 's/ PERS=.*//'; grep -E "hitcheck|reported a hit|kept as" $T/w_t3/B2_units.log; cat $T/w_t3/rc.txt
echo "== mode 3, all three tries of u10 without a checkpoint"
ALLFAIL=B2/r3_u10 run a3 new 3 0.002 165 3 9; grep -c "out=B2/r3_u10" $T/w_a3/calls.txt | sed 's/^/tries of u10: /'; grep -c "out=B2/r3_u11" $T/w_a3/calls.txt | sed 's/^/calls of u11: /'; grep "three tries" $T/w_a3/B2_units.log; cat $T/w_a3/rc.txt
echo "== wrapper"
mkdir -p $T/job; cd $T/job; for f in PREREG_phase12.md R_key.json b2_ladder_cmd.sh b2_stat.py canon_maps.npy ckpt_census.py flipgpu.py flipgpu_kernel.cu hitcheck.py known_keys.json rec_census.py starts_school.npz starts_strict_v2.npz; do echo stub > $f; done
cat > b2_ladder_cmd.sh <<'EOS'
echo "ladder args $* PERS=$PERS CUPY=$CUPY_CACHE_DIR pwd=$PWD"; mkdir -p B2/r3_u09; echo '{}' > B2/r3_u09/summary.json; echo x > B2/r3_u09/ckpt.npz
for k in $(seq $5 $(( $5 + $4 - 1 ))); do echo "B2/r3_u$(printf %02d $k) try 1 pplus 0.002 cap 165 seed $((5300 + k))" >> B2_units.log; done; exit 7
EOS
for a in "" "09 1" "30 7" "0 0" "x 1"; do bash $S/wrap.sh $a > /dev/null 2>&1; echo "wrap args [$a] rc=$?"; done
bash $S/wrap.sh 9 3 > w1.txt 2>&1; echo "wrap 9 3 rc=$?"; grep "ladder args" w1.txt
ls $T/keep/runs; ls $T/keep/outputs; ls $T/job/*.tgz 2>/dev/null | xargs -n1 basename
tar tzf $T/keep/outputs/*.tgz | grep -c npz | sed 's/^/npz files in archive: /'
bash $S/wrap.sh 11 2 > w2.txt 2>&1; echo "wrap 11 2 (overlaps unit 11) rc=$?"; head -1 w2.txt
bash $S/wrap.sh 12 2 > w3.txt 2>&1; echo "wrap 12 2 rc=$?"
