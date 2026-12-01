source /ephemeral/sarang/env.sh
SP=$(python -c "import site;print(site.getsitepackages()[0])")
for d in $SP/nvidia/*; do if [ -f "$d/include/cuda_runtime.h" ]; then export CUDA_PATH=$d; break; fi; done
LIBS=$(ls -d $SP/nvidia/*/lib 2>/dev/null | tr '\n' ':'); export LD_LIBRARY_PATH="${LIBS}${LD_LIBRARY_PATH}"
sha256sum flipgpu.py flipgpu_kernel.cu starts_strict.npz bfsdy12.c smirnov_dy.txt sweep_m6.py m6worker.py m6common.py \
  gf3lns_span.py lns.py ours138_mod3.txt pi.txt control_assume.py m6_reps_unsettled.json m6_stratum2_order.json \
  ckpt_census.py rec_census.py canon_maps.npy R_key.json known_keys.json
set +e
PERS=/ephemeral/sarang/scratch/mm3x3_w3; mkdir -p $PERS/m6
DEADLINE=$(( $(date +%s) + 42000 ))
SAT=/ephemeral/sarang/envs/satlib
# --- G01 recovery: its outputs were not copied back (sign-in expired); bring them into this job and redo its census ---
G01D=/ephemeral/sarang/scratch/<toolhome>/jobs/16b8d958-fefc-4615-9a7b-a37d7415c922/G01
mkdir -p G01 && cp $G01D/summary.json $G01D/best.jsonl $G01D/records.jsonl G01/ 2>&1 | tail -n 3
ls -l $G01D | head -20
( [ -f $G01D/ckpt.npz ] && nice -n 10 python ckpt_census.py $G01D/ckpt.npz G01/ck_fixed 23 139 starts_strict.npz > G01_ck_fixed.log 2>&1 ) &
G01CK=$!
# --- W3a: six-product rebuilds, stratum of 2 span-restricted slots (10 workers, nice 10) ---
if [ ! -d $SAT/pysat ]; then pip install --quiet --target $SAT python-sat 2>&1 | tail -n 3; fi
PYTHONPATH=$SAT python -c "from pysat.solvers import Solver; s=Solver(name='cadical153', bootstrap_with=[[1],[-1,2]]); print('pysat ok', s.solve(), s.get_model())" && (
  export PYTHONPATH=$SAT
  nice -n 10 timeout 1800 python m6worker.py "1,11,13,18,22" 137 cadical153 > m6_ctl_m5_unsat.out 2>&1
  nice -n 10 timeout 1800 python control_assume.py "0,1,2,18,19,20" 138 > m6_ctl_assume.out 2>&1
  if grep -q '"status": "UNSAT"' m6_ctl_m5_unsat.out && grep -q '"ok": true' m6_ctl_assume.out; then
    nice -n 10 python sweep_m6.py 2 10 1800 $(( DEADLINE - 1800 )) cadical153 $PERS/m6/results_stratum2.jsonl > m6_sweep.log 2>&1
  else echo "m6 controls failed; sweep not started" > m6_sweep.log; fi
) &
M6PID=$!
# --- W3b: Smirnov's flip component over Z[1/2]: control at cap 144, then cap 145 sized to finish by the deadline ---
BFS=$PWD/bfsdy12   # absolute path holds this job's uuid, so a kill by command line can only match this job's BFS
gcc -O2 -march=native -DHBITS=27 -o bfsdy12 bfsdy12.c -lm && (
  export DEN=8 CAPN=64 DUMP=138
  mkdir -p smir144 smir145
  [ -f STOP ] || nice -n 10 timeout 7200 "$BFS" smirnov_dy.txt smir144 144 3000000 > smir144.log 2>&1
  if [ ! -f STOP ] && grep -q 'CLOSED size 900515 edges 12334474 ' smir144.log; then
    T144=$(grep -o 'time [0-9]*s' smir144.log | tail -n 1 | grep -o '[0-9]*'); [ -z "$T144" ] || [ "$T144" -lt 1 ] && T144=1
    REM=$(( DEADLINE - $(date +%s) )); MAXS=$(( REM * 900515 / T144 * 8 / 10 )); [ $MAXS -gt 40000000 ] && MAXS=40000000
    echo "cap144 control ok in ${T144}s; cap 145 MAXS=$MAXS" | tee smir145.plan
    nice -n 10 timeout $(( REM - 300 )) "$BFS" smirnov_dy.txt smir145 145 $MAXS > smir145.log 2>&1
    echo "rc_smir145=$?" >> smir145.log
  elif [ -f STOP ]; then echo "stopped (G02 failed early); cap 145 not run" | tee smir145.plan
  else echo "cap144 control did not reproduce 900515/12334474; cap 145 not run" | tee smir145.plan; fi
) &
BFSPID=$!
# --- G02: scored GPU run (pre-registered, PREREG_phase12.md) ---
gpu-run -g 1 -m 8 -c 4 -- python flipgpu.py --starts starts_strict.npz --p 3 --nwalk 262144 --steps 2000 --minutes 700 --tgt 23 --rank-cap 24 --cap 165 --cap-plus 170 --pplus 0.0005 --tmin 0.5 --tmax 3.0 --rec-thr 138 --rec-gap 500 --seed 102 --out G02 2>&1 | tail -n 6; RCG=${PIPESTATUS[0]}; echo "rc_G02=$RCG"
if [ ! -f G02/ckpt.npz ]; then   # G02 did not get past its first 10 minutes: free the job for a resubmission
  touch STOP; pkill -f "$BFS smirnov_dy" 2>/dev/null; sleep 5; pkill -f "$BFS smirnov_dy" 2>/dev/null; echo "G02 failed early; W3 stopped (sweep results persist in $PERS)"
fi
[ -f G02/ckpt.npz ] && nice -n 10 python ckpt_census.py G02/ckpt.npz G02/ck 23 139 starts_strict.npz | tail -n 2
wait $M6PID; wait $BFSPID; wait $G01CK
cp $PERS/m6/results_stratum2.jsonl m6_results_stratum2.jsonl
echo "== G01 census (fixed categories)"; tail -n 2 G01_ck_fixed.log
echo "== m6"; tail -n 2 m6_ctl_m5_unsat.out m6_ctl_assume.out m6_sweep.log; wc -l m6_results_stratum2.jsonl
echo "== smirnov"; tail -n 3 smir144.log; cat smir145.plan; tail -n 4 smir145.log; ls -l smir145
ls -lh G01 G01/ck_fixed G02 G02/ck hits 2>/dev/null || true
