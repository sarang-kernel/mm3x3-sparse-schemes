# Block 2 ladder (PREREG 'Amendments after council round 3', Block 2 decision rules; operational amendment and code review loop X1).
# Usage: bash b2_ladder_cmd.sh 1            rung 1: plus probability 0.002, 0.0005, 0.0001 at cap 155/160, three seeds each
#        bash b2_ladder_cmd.sh 2 PPLUS      rung 2: caps 150/155 and 165/170 at the rung-1 choice PPLUS, three seeds each
#        bash b2_ladder_cmd.sh 3 PPLUS CAP N FIRST [TMIN TMAX]   long strict run: N units at one configuration, unit numbers
#                                           FIRST..FIRST+N-1 (seed 5300 + unit number), same unit definition; a hit ends the job
#                                           after that unit; TMIN TMAX, both or neither (default 0.3 2.0), is the temperature
#                                           range (Phase 13, Q5)
# Every unit: 262,144 walks, exactly 30,000,000 steps per walk (--max-steps), wall limit 180 minutes, starts_strict_v2.npz,
# T 0.3 to 2.0 (mode 3: TMIN to TMAX), rank cap 24, record threshold 138, record gap 2e7, nbest 2000, its own seed.
source /ephemeral/sarang/env.sh
SP=$(python -c "import site;print(site.getsitepackages()[0])")
for d in $SP/nvidia/*; do if [ -f "$d/include/cuda_runtime.h" ]; then export CUDA_PATH=$d; break; fi; done
LIBS=$(ls -d $SP/nvidia/*/lib 2>/dev/null | tr '\n' ':'); export LD_LIBRARY_PATH="${LIBS}${LD_LIBRARY_PATH}"
set +e
RUNG=$1; PSEL=$2; CSEL=$3; NUN=$4; FIRST=$5; TMIN=${6-0.3}; TMAX=${7-2.0}   # an explicit empty argument is refused below
# arguments are checked before any GPU work (exit 4); the job exits 2 only when the ladder stopped on a failed exact check,
# 7 when a mode-3 job stopped after a unit that reported a hit, and 8 when a mode-3 unit had three tries without a checkpoint
NUMRE='^(0|[1-9][0-9]*)$'   # decimal without leading zeros (a leading zero would be read as octal below)
TRE='^[0-9]+(\.[0-9]+)?$'   # temperature: unsigned decimal
if ! { [ "$RUNG" = "1" ] || { [ "$RUNG" = "2" ] && [ -n "$PSEL" ]; } || { [ "$RUNG" = "3" ] && [ -n "$PSEL" ] && [[ "$CSEL" =~ $NUMRE ]] && [[ "$NUN" =~ $NUMRE ]] && [[ "$FIRST" =~ $NUMRE ]]; }; } || ! { [[ "$TMIN" =~ $TRE ]] && [[ "$TMAX" =~ $TRE ]] && python -c "import sys; a, b = float(sys.argv[1]), float(sys.argv[2]); sys.exit(0 if 0 < a < b else 1)" "$TMIN" "$TMAX"; } \
   || { [ "$RUNG" != "3" ] && [ $# -gt 5 ]; } || { [ "$RUNG" = "3" ] && [ $# -ne 5 ] && [ $# -ne 7 ]; }; then
  echo "usage: b2_ladder_cmd.sh 1 | b2_ladder_cmd.sh 2 PPLUS | b2_ladder_cmd.sh 3 PPLUS CAP N FIRST [TMIN TMAX]  (0 < TMIN < TMAX)"; exit 4; fi
echo "temperature range $TMIN to $TMAX"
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
    echo "$U try $TRY pplus $PL cap $C T $TMIN-$TMAX seed $SEED gpu $GPU: $(timeout 30 nvidia-smi -i $GPU --query-gpu=utilization.gpu,memory.used,memory.free --format=csv,noheader 2>&1)" >> B2_units.log
    $G --starts starts_strict_v2.npz --p 3 --nwalk 262144 --steps 2000 --minutes $MIN --max-steps 30000000 --tgt 23 --rank-cap 24 \
       --cap $C --cap-plus $(( C + 5 )) --pplus $PL --tmin $TMIN --tmax $TMAX --rec-thr 138 --rec-gap 20000000 --seed $SEED --nbest 2000 \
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
