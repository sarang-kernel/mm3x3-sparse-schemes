source /ephemeral/sarang/env.sh
SP=$(python -c "import site;print(site.getsitepackages()[0])")
for d in $SP/nvidia/*; do if [ -f "$d/include/cuda_runtime.h" ]; then export CUDA_PATH=$d; break; fi; done
LIBS=$(ls -d $SP/nvidia/*/lib 2>/dev/null | tr '\n' ':'); export LD_LIBRARY_PATH="${LIBS}${LD_LIBRARY_PATH}"
set +e
sha256sum PREREG_phase12.md g04_cmd.sh flipgpu.py flipgpu_kernel.cu starts_strict_f2_v2.npz starts_school.npz sweep_m6.py \
  m6worker.py m6common.py gf3lns_span.py lns.py ours138_mod3.txt pi.txt m6_reps_unsettled.json m6_stratum2_order.json \
  ckpt_census.py rec_census.py hitcheck.py canon_maps.npy R_key.json known_keys.json
T0=$(date +%s); DEADLINE=$(( T0 + 13200 ))
PERS=/ephemeral/sarang/scratch/mm3x3_w3; JD=$(basename $PWD); mkdir -p $PERS/m6 $PERS/G04/$JD
SAT=/ephemeral/sarang/envs/satlib
# --- GPU choice and duty (user, 15 Nov 2026 ~17:15Z: free GPUs may be used when GPU 1 is full; duty above 0.5 when it
#     finishes the work sooner) ---
# pick_gpu: GPU 1 if it has at least 8 GB + 6 GB reserve + 2 GB margin free; else the GPU with the most free memory that
# has; else GPU 1 (gpu-run then refuses). Malformed or missing nvidia-smi output falls back to GPU 1 (code review loop X1).
pick_gpu() { timeout 60 nvidia-smi --query-gpu=index,memory.free --format=csv,noheader,nounits | tr -d ' ' | sort -t, -k2 -nr | \
  awk -F, -v n=16384 '$1 ~ /^[0-9]+$/ && $2 ~ /^[0-9]+$/ && $2+0 >= n { if (g == "") g = $1; if ($1 == 1) one = 1 } END { print (one ? 1 : (g == "" ? 1 : g)) }'; }
export GPU_DUTY=0.9
GPU=$(pick_gpu); echo "GPU $GPU GPU_DUTY $GPU_DUTY"; timeout 30 nvidia-smi --query-gpu=index,memory.used,memory.free,utilization.gpu --format=csv,noheader
G="gpu-run -g $GPU -m 8 -c 4 -- python flipgpu.py"
# --- control of the P = 2 build with the patched driver: schoolbook over F2, 3 minutes (G00 school2 settings) ---
$G --starts starts_school.npz --p 2 --nwalk 65536 --minutes 3 --tgt 23 --rank-cap 28 --cap 400 --cap-plus 400 --pplus 0 --tmin 0.5 --tmax 3 --rec-thr 139 --seed 13 --out ctl_school2 2>&1 | tail -n 3
python - <<'EOF' > ctl_school2.verdict
import json, os
s = json.load(open("ctl_school2/summary.json")); v = s["verify"]
ok = (v["current_valid"] == v["sample"] and v["current_support_consistent"] == v["sample"] and v["best_valid"] == v["best_written"]
      and v["records_valid"] == v["records"] and s["min_best_support"] is not None and s["min_best_support"] <= 141
      and os.path.exists("ctl_school2/progress.jsonl"))
if ok:
    last = json.loads(open("ctl_school2/progress.jsonl").read().strip().splitlines()[-1])
    ok = last.get("tag") == "final" and last.get("steps_per_walk") == s["steps_per_walk"]
print("CONTROL_OK" if ok else "CONTROL_FAILED", s["min_best_support"], json.dumps(v))
EOF
cat ctl_school2.verdict
if ! grep -q CONTROL_OK ctl_school2.verdict; then echo "F2 control failed; G04 not run"; exit 3; fi
# --- W3a beside: six-product stratum sweep continues (10 workers, nice 10; results persist in $PERS) ---
(
  export PYTHONPATH=$SAT
  nice -n 10 python sweep_m6.py 2 10 1800 $(( DEADLINE - 1800 )) cadical153 $PERS/m6/results_stratum2.jsonl > m6_sweep.log 2>&1
) &
M6PID=$!
# --- G04: the single F2 pilot (read on its own): G01's walk settings with the F2 start file without the immobile starts, except
#     plus probability 0.0005 (the G02 value) and record gap 2e7 (council round 3); 190 wall minutes at duty 0.9, about the
#     registered busy depth of 330 minutes at duty 0.5 (code review loop X1); one retry after 300 s, afresh with seed 301, if G04
#     wrote no checkpoint (refusal or failure in its first 10 minutes); the first try's files are kept as G04_try1 ---
for TRY in 1 2; do
  GPU=$(pick_gpu); G="gpu-run -g $GPU -m 8 -c 4 -- python flipgpu.py"
  echo "G04 try $TRY on GPU $GPU: $(timeout 30 nvidia-smi -i $GPU --query-gpu=utilization.gpu,memory.used,memory.free --format=csv,noheader 2>&1)"
  $G --starts starts_strict_f2_v2.npz --p 2 --nwalk 262144 --steps 2000 --minutes 190 --tgt 23 --rank-cap 24 --cap 155 --cap-plus 160 --pplus 0.0005 --tmin 0.3 --tmax 2.0 --rec-thr 138 --rec-gap 20000000 --seed 301 --nbest 2000 --out G04 2>&1 | tail -n 6 | tee G04.out; echo "rc_G04=${PIPESTATUS[0]}"
  if [ -f G04/ckpt.npz ] || [ -f G04/summary.json ]; then break; fi
  [ $TRY -eq 1 ] && { echo "G04 wrote no checkpoint (refused, or failed in its first 10 minutes); first try kept as G04_try1; pause 300 s and retry once"; [ -d G04 ] && mv G04 G04_try1; sleep 300; }
done
# hit banner and exact-check status from summary.json and records.jsonl (F2 test: rank < 23 or support <= 138)
HC=$(python hitcheck.py G04 138 2>&1) || HC="$HC HITCHECK_ERROR"; echo "G04 hitcheck: $HC"
if echo "$HC" | grep -qE '^HIT|HITCHECK_ERROR|^BAD_SUMMARY'; then echo "!!! G04: rank <= 22 or support <= 138 over F2, or the hit test failed: see G04/summary.json, best.jsonl, records.jsonl"; fi
if echo "$HC" | grep -q '^VERIFY_FAILED' || grep -q 'EXACT CHECK FAILED' G04.out; then echo "!!! G04 failed its exact checks"; fi
if echo "$HC" | grep -qE '^HIT|^VERIFY_FAILED|HITCHECK_ERROR|^BAD_SUMMARY'; then echo "$HC" > $PERS/G04/$JD/HIT_G04; fi
[ -f G04/ckpt.npz ] || { touch STOP; echo "G04 failed early; sweep stopped (results persist in $PERS)"; }
[ -f G04/ckpt.npz ] && cp -n G04/ckpt.npz $PERS/G04/$JD/ckpt.npz
[ -f G04/ckpt.npz ] && nice -n 10 python ckpt_census.py G04/ckpt.npz G04/ck 23 141 starts_strict_f2_v2.npz 2 | tail -n 2
wait $M6PID
cp $PERS/m6/results_stratum2.jsonl m6_results_stratum2.jsonl
echo "== census"; python -c "import json;c=json.load(open('G04/ck/census.json'));print(c['current']['support_mismatch'],c['best']['support_mismatch'],json.dumps(c.get('best_by_category')))" 2>&1 | tail -n 3
echo "== m6"; tail -n 2 m6_sweep.log; wc -l m6_results_stratum2.jsonl
ls -lh G04 G04/ck G04_try1 hits 2>/dev/null || true
