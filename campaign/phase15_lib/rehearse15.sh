#!/bin/bash
# rehearse15.sh -- rehearsal of the yield path of p15_driver.sh (Phase 15, not scored): one question at W = 8 (B3 setting on
# L141), a yield STOP written by hand after 100 samples of the shard count (41 s after the start in the run of 22 November),
# the STOP renamed and the question run again to completion; the samples (p15_driver.sh's workers() and a plain pgrep, one
# pair every 0.2 s plus the sampling time) are taken during the first pass.  This header was corrected after that run;
# the commands are unchanged (SHA-256 of the file as run: d55dde3e7b5246707ff8681a91a5e461cdb16335751a166fdbfc21336c557240).
set -u
HERE=$(cd "$(dirname "$0")" && pwd -P)
P14D=$(cd "$HERE/../phase14_cores" && pwd -P)
cd "$P14D"
set +u; source /ephemeral/sarang/env.sh > /dev/null 2>&1; set -u
export PYTHONPATH=/ephemeral/sarang/envs/satlib PATH=/ephemeral/sarang/envs/qc/bin:$PATH
eval "$(sed -n '/^workers() {/,/^}/p' "$HERE/p15_driver.sh")"
Q=rehearse15_B3_L141
OUT="$HERE/results/dev/rehearse15.out"
echo "start $(date -u +%FT%TZ)" > "$OUT"
bash run_q14.sh $Q L141 3 138 8 1000 - 81 20 > "$HERE/results/dev/rehearse15_pass1.log" 2>&1 &
rp=$!
for i in $(seq 100); do echo "$(workers) $(pgrep -u "$(id -u)" -fc '(r14x|r14c)\.py run ' || true)"; sleep 0.2; done | sort | uniq -c > "$HERE/results/dev/rehearse15_counts.txt"
echo "yield: rehearsal" > "$Q/STOP"; echo "STOP written $(date -u +%FT%TZ)" >> "$OUT"
wait $rp; echo "pass 1 rc=$? $(date -u +%FT%TZ)" >> "$OUT"
python - "$Q" >> "$OUT" <<'EOF'
import json, glob, sys, collections
rows = [json.loads(l) for f in glob.glob(sys.argv[1] + "/shard_*.jsonl") for l in open(f) if l.strip() and '"freed"' in l]
print("after pass 1:", dict(collections.Counter(r["status"] for r in rows)))
EOF
mv "$Q/STOP" "$Q/STOP.yield.$(date -u +%Y%m%dT%H%M%SZ)"
bash run_q14.sh $Q L141 3 138 8 1000 - 81 20 > "$HERE/results/dev/rehearse15_pass2.log" 2>&1; echo "pass 2 rc=$? $(date -u +%FT%TZ)" >> "$OUT"
python - "$Q" "$P14D/../phase13_patterns" >> "$OUT" <<'EOF'
import sys
sys.path.insert(0, sys.argv[2])
import summarize13 as S
s = S.summarize(sys.argv[1])
print("after pass 2: complete", s["complete"], "status", s["all"]["status"], "missing", s["missing_count"], "conflicts", s["conflicting_duplicates"], "cpu_h", s["cpu_h_shards"])
EOF
echo "end $(date -u +%FT%TZ)" >> "$OUT"
