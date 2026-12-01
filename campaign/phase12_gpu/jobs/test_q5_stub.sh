#!/bin/bash
# dry run of the Q5 scripts (q5_job.sh, b2_ladder_cmd.sh with the T range) with stub commands; scratch only, no GPU
set -u
SRC=$(cd "$(dirname "$0")" && pwd)
echo "source files (unmodified):"; /usr/bin/sha256sum "$SRC/b2_ladder_cmd.sh" "$SRC/q5_job.sh" "$0"
T=/ephemeral/sarang/scratch/mm3x3_test_q5; rm -rf $T; mkdir -p $T/stub/bin $T/keep/runs $T/keep/outputs $T/job
S=$T/stub; B=$S/bin
cat > $S/env.sh <<EOS
export PATH=$B:\$PATH
EOS
cat > $B/python <<'EOS'
#!/bin/bash
case "$1" in
  -c) case "$2" in *float*) exec /usr/bin/python3 "$@" ;; *) echo /nonexistent ;; esac ;;
  -) cat > /dev/null; echo "CONTROL_OK 139 {}" ;;
  flipgpu.py) shift; out=""; seed=""; cap=""; cp=""; pp=""; tmin=""; tmax=""
     while [ $# -gt 0 ]; do case "$1" in --out) out=$2;; --seed) seed=$2;; --cap) cap=$2;; --cap-plus) cp=$2;; --pplus) pp=$2;; --tmin) tmin=$2;; --tmax) tmax=$2;; esac; shift; done
     echo "call out=$out seed=$seed cap=$cap/$cp pplus=$pp T=$tmin-$tmax" >> $STUBLOG
     mkdir -p $out; echo '{}' > $out/summary.json; echo x > $out/ckpt.npz; exit 0 ;;
  hitcheck.py) exit 0 ;;
  *) exit 0 ;;
esac
EOS
cat > $B/gpu-run <<'EOS'
#!/bin/bash
while [ $# -gt 0 ] && [ "$1" != "--" ]; do shift; done; shift; exec "$@"
EOS
cat > $B/nvidia-smi <<'EOS'
#!/bin/bash
case "$*" in *memory.free*nounits*) echo "1, 60000";; *) echo "0 %, 100 MiB, 80000 MiB";; esac
EOS
printf '#!/bin/bash\nexit 0\n' > $B/sleep; chmod +x $B/*   # sha256sum is the real one
export STUBLOG=$S/calls.log PATH=$B:$PATH
cd $T/job
for f in PREREG_phase12.md PREREG_phase13.md R_key.json b2_stat.py canon_maps.npy ckpt_census.py flipgpu.py flipgpu_kernel.cu hitcheck.py known_keys.json rec_census.py starts_school.npz starts_strict_v2.npz; do echo x > $f; done
sed "s#source /ephemeral/sarang/env.sh#source $S/env.sh#" $SRC/b2_ladder_cmd.sh > b2_ladder_cmd.sh
sed "s#KEEP=/data/ruchita-v2#KEEP=$T/keep#" $SRC/q5_job.sh > q5_job.sh
res() { echo "CASE $1: exit $2 (want $3) $( [ "$2" = "$3" ] && echo PASS || echo FAIL )"; }
bash q5_job.sh 99 1 > /dev/null 2>&1; res "q5 99 1" $? 4
bash q5_job.sh 100 10 > /dev/null 2>&1; res "q5 100 10" $? 4
bash q5_job.sh 100 0 > /dev/null 2>&1; res "q5 100 0" $? 4
bash q5_job.sh 100 9 > q5_full.out 2>&1; res "q5 100 9" $? 0
echo "calls:"; grep -v ctl_school $STUBLOG
grep -c 'out=B2/r3_u10[0-8] seed=540[0-8] cap=165/170 pplus=0.0005 T=0.5-3.0' $STUBLOG | sed 's/^/matching unit calls: /'
for k in $(seq 100 108); do grep -q "out=B2/r3_u$k seed=$(( 5300 + k )) " $STUBLOG || echo "MISSING unit $k"; done
grep -q 'out=ctl_school' $STUBLOG && echo "control called"
ls $T/keep/runs; ls $T/keep/outputs
bash q5_job.sh 104 1 > /dev/null 2>&1; res "q5 104 1 again" $? 5
: > $STUBLOG; mkdir -p l3 && cd l3 && for f in ../*.md ../*.json ../*.py ../*.cu ../*.npz ../*.npy; do cp $f .; done; cp ../b2_ladder_cmd.sh .
bash b2_ladder_cmd.sh 3 0.002 165 1 0 > o1 2>&1; res "ladder 3 default T" $? 0; grep -c 'T=0.3-2.0' $STUBLOG | sed 's/^/default-T unit calls: /'
bash b2_ladder_cmd.sh 3 0.002 165 1 1 3.0 0.5 > o2 2>&1; res "ladder 3 T reversed" $? 4
bash b2_ladder_cmd.sh 3 0.002 165 1 1 0 3.0 > o3 2>&1; res "ladder 3 TMIN 0" $? 4
bash b2_ladder_cmd.sh 3 0.002 165 1 1 0.5 x > o4 2>&1; res "ladder 3 TMAX x" $? 4
bash b2_ladder_cmd.sh 3 0.002 165 1 1 -1 3 > o5 2>&1; res "ladder 3 TMIN -1" $? 4
bash b2_ladder_cmd.sh 2 0.002 165 1 1 0.5 3.0 > o6 2>&1; res "ladder 2 with T args" $? 4
bash b2_ladder_cmd.sh 3 0.002 165 1 2 0.5 > o7 2>&1; res "ladder 3 TMIN only" $? 4
bash b2_ladder_cmd.sh 3 0.002 165 1 2 0.5 3.0 extra > o8 2>&1; res "ladder 3 eight args" $? 4
bash b2_ladder_cmd.sh 3 0.002 165 1 2 '' '' > o9 2>&1; res "ladder 3 empty T" $? 4
: > $STUBLOG; bash b2_ladder_cmd.sh 1 > o10 2>&1; res "ladder 1" $? 0; grep -c 'T=0.3-2.0' $STUBLOG | sed 's/^/rung-1 unit calls at T 0.3-2.0: /'
: > $STUBLOG; bash b2_ladder_cmd.sh 2 0.002 > o11 2>&1; res "ladder 2" $? 0; grep -c 'T=0.3-2.0' $STUBLOG | sed 's/^/rung-2 unit calls at T 0.3-2.0: /'
echo "run_info.txt of the Q5 dry run:"; cat $T/keep/runs/P13Q5_*/run_info.txt
n=$(grep -cE '^[0-9a-f]{64}  ' $T/keep/runs/P13Q5_*/run_info.txt); echo "CASE run_info hash lines: $n (want 3) $( [ "$n" = 3 ] && echo PASS || echo FAIL )"
