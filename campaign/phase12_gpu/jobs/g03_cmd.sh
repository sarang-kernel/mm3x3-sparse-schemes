source /ephemeral/sarang/env.sh
SP=$(python -c "import site;print(site.getsitepackages()[0])")
for d in $SP/nvidia/*; do if [ -f "$d/include/cuda_runtime.h" ]; then export CUDA_PATH=$d; break; fi; done
LIBS=$(ls -d $SP/nvidia/*/lib 2>/dev/null | tr '\n' ':'); export LD_LIBRARY_PATH="${LIBS}${LD_LIBRARY_PATH}"
set +e
sha256sum PREREG_phase12.md g03_cmd.sh flipgpu.py flipgpu_kernel.cu starts_R.npz starts_school.npz sweep_m6.py m6worker.py \
  m6common.py gf3lns_span.py lns.py ours138_mod3.txt pi.txt m6_reps_unsettled.json m6_stratum2_order.json ckpt_census.py \
  rec_census.py hitcheck.py canon_maps.npy R_key.json known_keys.json starts_strict.npz
T0=$(date +%s); DEADLINE=$(( T0 + 42000 ))
PERS=/ephemeral/sarang/scratch/mm3x3_w3; JD=$(basename $PWD); mkdir -p $PERS/m6 $PERS/G03/$JD
SAT=/ephemeral/sarang/envs/satlib
JOBS=/ephemeral/sarang/scratch/<toolhome>/jobs
# --- checkpoints of G01 and G02 (council round 1: retrieve them) ---
cp $JOBS/16b8d958-fefc-4615-9a7b-a37d7415c922/G01/ckpt.npz G01_ckpt.npz 2>&1 | tail -n 2
cp $JOBS/e7a13eda-b1c0-4fee-99c7-06cff640a5aa/G02/ckpt.npz G02_ckpt.npz 2>&1 | tail -n 2
cp -n G01_ckpt.npz $PERS/G01_ckpt.npz 2>/dev/null; cp -n G02_ckpt.npz $PERS/G02_ckpt.npz 2>/dev/null
sha256sum G01_ckpt.npz G02_ckpt.npz $PERS/G01_ckpt.npz $PERS/G02_ckpt.npz 2>&1
# --- GPU choice and duty (user, 15 Nov 2026 ~17:15Z: any free GPU may be used, duty above 0.5 allowed) ---
# pick_gpu: the GPU with the most free memory, if it has at least 8 GB + 6 GB reserve + 2 GB margin; else GPU 1
pick_gpu() { nvidia-smi --query-gpu=index,memory.free --format=csv,noheader,nounits | tr -d ' ' | sort -t, -k2 -nr | \
  awk -F, -v n=16384 'NR==1{ if ($2>=n) print $1; else print 1 }'; }
export GPU_DUTY=0.9
GPU=$(pick_gpu); echo "GPU $GPU GPU_DUTY $GPU_DUTY"; nvidia-smi --query-gpu=index,memory.used,memory.free,utilization.gpu --format=csv,noheader
G="gpu-run -g $GPU -m 8 -c 4 -- python flipgpu.py"
# --- control of the patched driver: schoolbook, 3 minutes; the scored part runs only if it passes ---
$G --starts starts_school.npz --p 3 --nwalk 65536 --minutes 3 --tgt 23 --rank-cap 28 --cap 400 --cap-plus 400 --pplus 0 --tmin 0.5 --tmax 3 --rec-thr 139 --seed 21 --out ctl_school 2>&1 | tail -n 3
python - <<'EOF' > ctl_school.verdict
import json, os
s = json.load(open("ctl_school/summary.json")); v = s["verify"]
ok = (v["current_valid"] == v["sample"] and v["current_support_consistent"] == v["sample"] and v["best_valid"] == v["best_written"]
      and v["records_valid"] == v["records"] and s["min_best_support"] is not None and s["min_best_support"] <= 141
      and os.path.exists("ctl_school/progress.jsonl"))
if ok:
    last = json.loads(open("ctl_school/progress.jsonl").read().strip().splitlines()[-1])
    ok = last.get("tag") == "final" and last.get("steps_per_walk") == s["steps_per_walk"]
print("CONTROL_OK" if ok else "CONTROL_FAILED", s["min_best_support"], json.dumps(v))
EOF
cat ctl_school.verdict
if ! grep -q CONTROL_OK ctl_school.verdict; then echo "driver control failed; G03 not run"; ls -l ctl_school; exit 3; fi
# --- check of the new --max-steps option for Block 2 units (not a gate for G03, which does not use it; council round 3) ---
$G --starts starts_school.npz --p 3 --nwalk 4096 --minutes 3 --max-steps 9000 --tgt 23 --rank-cap 28 --cap 400 --cap-plus 400 --pplus 0 --tmin 0.5 --tmax 3 --rec-thr 139 --seed 22 --out ctl_maxsteps 2>&1 | tail -n 1
python - <<'EOF' > ctl_maxsteps.verdict 2>&1
import json
try:
    s = json.load(open("ctl_maxsteps/summary.json")); v = s["verify"]
    ok = (s["steps_per_walk"] == 9000 and s["reached_max_steps"] and s["wall_s"] < 170 and v["current_valid"] == v["sample"]
          and v["current_support_consistent"] == v["sample"] and v["best_valid"] == v["best_written"] and v["records_valid"] == v["records"])
    print("MAXSTEPS_OK" if ok else "MAXSTEPS_FAILED", s["steps_per_walk"], s["reached_max_steps"], s["wall_s"], json.dumps(v))
except Exception as e:
    print("MAXSTEPS_FAILED", repr(e)[:200])
EOF
cat ctl_maxsteps.verdict
# --- W3a beside: six-product stratum sweep continues (10 workers, nice 10; results persist in $PERS) ---
(
  export PYTHONPATH=$SAT
  nice -n 10 python sweep_m6.py 2 10 1800 $(( DEADLINE - 1800 )) cadical153 $PERS/m6/results_stratum2.jsonl > m6_sweep.log 2>&1
) &
M6PID=$!
# --- G01 and G02 checkpoints recensused with the current census (support <= 141, categories; council round 3) ---
( for g in G01 G02; do [ -f ${g}_ckpt.npz ] && nice -n 10 python ckpt_census.py ${g}_ckpt.npz ${g}_ck141 23 141 starts_strict.npz 3 > ${g}_ck141.log 2>&1; done ) &
RECPID=$!
# --- G03: restarts of 20 wall minutes on the R family; cell = (cap, plus probability), 3 x 3 cells, cycled ---
# attempt i: cap CAPS[i%3], plus PP[(i/3)%3], seed 2001+i; attempts 0, 4 and 8 (each cap and each plus probability once)
# also record support 138 (one row per walk per 3e6 steps; council round 3)
CAPS=(150 160 170); PP=(0.002 0.0005 0.0001); i=0; NOK=0; LASTC=""
while [ $NOK -lt 36 ] && [ $(( DEADLINE - $(date +%s) )) -gt 1500 ]; do
  C=${CAPS[$(( i % 3 ))]}; PL=${PP[$(( (i / 3) % 3 ))]}; U=G03/u$(printf %02d $i); mkdir -p G03
  GPU=$(pick_gpu); G="gpu-run -g $GPU -m 8 -c 4 -- python flipgpu.py"
  if [ $i -eq 0 ] || [ $i -eq 4 ] || [ $i -eq 8 ]; then SAMP=1; RT=138; RG=3000000; else SAMP=0; RT=137; RG=500; fi
  $G --starts starts_R.npz --p 3 --nwalk 262144 --steps 2000 --minutes 20 --tgt 23 --rank-cap 24 --cap $C --cap-plus $(( C + 5 )) \
     --pplus $PL --tmin 0.3 --tmax 1.5 --rec-thr $RT --rec-gap $RG --scramble 20000 --scramble-t 50 --scramble-cap $(( C + 10 )) \
     --seed $(( 2001 + i )) --nbest 2000 --out $U 2>&1 | tail -n 2 > $U.out; RC=${PIPESTATUS[0]}
  echo "u$i cap $C pplus $PL rec $RT gpu $GPU rc=$RC" >> G03_units.log
  if [ -f $U/summary.json ]; then NOK=$(( NOK + 1 )); else echo "u$i no summary (refused or killed); pause 300 s" >> G03_units.log; sleep 300; fi
  # hit banner and exact-check status from summary.json and records.jsonl, as well as gpu-run's exit status (passed through)
  HC=$(python hitcheck.py $U 137 2>&1) || HC="$HC HITCHECK_ERROR"; [ -n "$HC" ] && echo "u$i hitcheck: $HC" >> G03_units.log
  if echo "$HC" | grep -qE '^HIT|HITCHECK_ERROR|^BAD_SUMMARY'; then
    echo "!!! u$i: rank <= 22 or support <= 137, or the hit test failed ($HC): see $U/summary.json, best.jsonl, records.jsonl, scramble_best.jsonl" | tee -a G03_units.log; fi
  if echo "$HC" | grep -q '^VERIFY_FAILED' || grep -q 'EXACT CHECK FAILED' $U.out; then RC=2; fi
  if echo "$HC" | grep -qE '^HIT|^VERIFY_FAILED|HITCHECK_ERROR|^BAD_SUMMARY'; then echo "$HC" > $PERS/G03/$JD/HIT_u$(printf %02d $i); fi
  # checkpoint to the persistent folder first, then its census there; one census at a time (council round 3)
  CK=$PERS/G03/$JD/u$(printf %02d $i)_ckpt.npz
  [ -n "$LASTC" ] && wait $LASTC
  ( [ -f $U/ckpt.npz ] && mv -n $U/ckpt.npz $CK; [ -f $CK ] && nice -n 10 python ckpt_census.py $CK $U/ck 23 141 starts_R.npz 3 > $U/ck.log 2>&1; \
    [ "$SAMP" = 1 ] && [ -s $U/records.jsonl ] && nice -n 10 python rec_census.py $U/records.jsonl $U/rc > $U/rc.log 2>&1 ) &
  LASTC=$!
  if [ "$RC" = "2" ]; then echo "u$i failed its exact checks (rc 2); G03 stopped" | tee -a G03_units.log; break; fi
  i=$(( i + 1 ))
done
echo "G03 attempts: $i; with summary.json: $(ls G03/u*/summary.json 2>/dev/null | wc -l)" | tee -a G03_units.log
[ -n "$LASTC" ] && wait $LASTC   # censuses run one at a time, so only the last can still be running
wait $RECPID
wait $M6PID
cp $PERS/m6/results_stratum2.jsonl m6_results_stratum2.jsonl
echo "== units"; tail -n 45 G03_units.log
echo "== census per unit (mismatch current, best; off-known patterns; V rows written, 139 rows dropped; best by support)"
for d in G03/u*/ck; do python -c "import json,sys;c=json.load(open(sys.argv[1]+'/census.json'));o=json.load(open(sys.argv[1]+'/off_known.json'));print(sys.argv[1],c['current']['support_mismatch'],c['best']['support_mismatch'],len(o),c.get('off_known_states_written'),c.get('off_known_states_dropped_cap'),json.dumps(c['best']['by_support']))" $d 2>/dev/null || echo "$d missing"; done | tail -n 45
echo "== 138 records census (u00, u04, u08)"
for d in G03/u00/rc G03/u04/rc G03/u08/rc; do python -c "import json,sys;c=json.load(open(sys.argv[1]+'/census.json'));print(sys.argv[1],{k:c.get(k) for k in ['records','distinct_raw_patterns','records_on_R_pattern','raw_patterns_off_R','canonical_off_R']})" $d 2>/dev/null || echo "$d missing"; done
echo "== G01 and G02 recensus (<= 141): mismatch, off-known patterns, best_by_category hist"
for g in G01 G02; do python -c "import json,sys;c=json.load(open(sys.argv[1]+'/census.json'));o=json.load(open(sys.argv[1]+'/off_known.json'));print(sys.argv[1],c['current']['support_mismatch'],c['best']['support_mismatch'],len(o),c.get('off_known_states_written'),json.dumps({k:v['hist'] for k,v in c.get('best_by_category',{}).items()}))" ${g}_ck141 2>/dev/null || echo "${g}_ck141 missing"; done
echo "== m6"; tail -n 2 m6_sweep.log; wc -l m6_results_stratum2.jsonl
ls $PERS/G03/$JD/HIT_* 2>/dev/null
ls -l G01_ckpt.npz G02_ckpt.npz hits 2>/dev/null || true
