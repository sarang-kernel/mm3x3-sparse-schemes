#!/bin/bash
# run_q.sh -- start one Phase 13 question as W shard processes of r14x.py (PREREG_phase13.md, "Compute").
# Usage: bash run_q.sh QNAME SCHEME K BUDGET W CAP DEADLINE_UNIX|- ORDER_SEED|none CPU_CAP_H|- [SETS.json]
# Refuses to start unless controls.json (written by "python r14x.py control controls.json" next to this script) has
# all_ok true and the code SHA-256 of the current instrument, and unless it can take the lock of QNAME.  Shards run at
# nice 19; logs are appended; a monitor writes QNAME/STOP when the summed CPU reaches CPU_CAP_H.  Every shard's exit
# code is logged; returns 1 if any shard failed.
set -u
[ $# -ge 9 ] || { echo "usage: run_q.sh QNAME SCHEME K BUDGET W CAP DEADLINE|- SEED|none CPU_CAP_H|- [SETS.json]"; exit 2; }
Q=$1; SCHEME=$2; K=$3; BUDGET=$4; W=$5; CAP=$6; DL=$7; SEED=$8; CPUCAP=$9; SETS=${10:-}
HERE=$(cd "$(dirname "$0")" && pwd)
PY=$(command -v python)
PYREAL=$(readlink -f "$PY")
cd "$HERE"
CODESHA=$($PY -c "import r14x; print(r14x.code_sha())") || exit 3
$PY - "$HERE/controls.json" "$CODESHA" "$PYREAL" <<'EOF' || { echo "controls missing, failed or stale; run: python r14x.py control controls.json"; exit 3; }
import json, platform, sys
import sympy, pysat
c = json.load(open(sys.argv[1]))
v = {"python": platform.python_version(), "sympy": sympy.__version__, "pysat": getattr(pysat, "__version__", "?")}
sys.exit(0 if c.get("all_ok") and c.get("code_sha256") == sys.argv[2] and c.get("python") == sys.argv[3] and c.get("versions") == v else 1)
EOF
mkdir -p "$HERE/$Q"
exec 9> "$HERE/$Q/.lock"
flock -n 9 || { echo "question $Q is already running"; exit 4; }
echo "$(date -u +%FT%TZ) start $Q scheme=$SCHEME K=$K budget=$BUDGET W=$W cap=$CAP deadline=$DL seed=$SEED cpu_cap_h=$CPUCAP sets=$SETS code=$CODESHA python=$PY" >> "$HERE/$Q/run.log"
pids=()
for ((i=0; i<W; i++)); do
  nice -n 19 $PY "$HERE/r14x.py" run "$HERE/$Q" "$SCHEME" "$K" "$BUDGET" "$i" "$W" "$CAP" "$DL" "$SEED" $SETS >> "$HERE/$Q/shard_$i.log" 2>&1 &
  pids+=($!)
done
if [ "$CPUCAP" != "-" ]; then
  ( alive() { for p in "${pids[@]}"; do kill -0 "$p" 2>/dev/null && return 0; done; return 1; }
    while alive; do for _ in $(seq 60); do sleep 10; alive || break; done; alive || break; nice -n 19 $PY "$HERE/summarize13.py" "$HERE/$Q" --monitor "$CPUCAP" >> "$HERE/$Q/monitor.log" 2>&1 || { echo "$(date -u +%FT%TZ) monitor failed; STOP written" >> "$HERE/$Q/run.log"; echo "monitor failed" > "$HERE/$Q/STOP"; }; done ) &
fi
fail=0
for i in "${!pids[@]}"; do
  wait "${pids[$i]}"; rc=$?
  echo "$(date -u +%FT%TZ) shard $i exit $rc" >> "$HERE/$Q/run.log"
  [ $rc -eq 0 ] || fail=1
done
wait
echo "$(date -u +%FT%TZ) end $Q fail=$fail" >> "$HERE/$Q/run.log"
exit $fail
