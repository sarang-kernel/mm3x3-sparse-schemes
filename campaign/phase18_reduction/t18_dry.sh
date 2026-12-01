#!/bin/bash
# t18_dry.sh -- Phase 18 dry run (27 November 2026): the driver end to end on small inputs, in dev/dry.  Prints DRY18_OK on success.
set -u
cd "$(dirname "$0")"
PY=${PY:-/ephemeral/sarang/envs/qc/bin/python}
DR=$PWD/dev/dry
for f in fbp.c lib18.py q18.py t18_synth.py t18_dry.sh bfsdy12.c bin/fbp3 bin/fbp5 bin/fbp7 bin/bfsdy12; do echo "DIGEST $f $(sha256sum "$f" | cut -d' ' -f1)"; done
rm -rf "$DR"; mkdir -p "$DR"
fail=0
ok()  { echo "ok   $1"; }
bad() { echo "FAIL $1"; fail=1; }
q() { "$PY" - "$@" <<'EOF'
import json, sys
f, expr = sys.argv[1], sys.argv[2]
import os
rows = [json.loads(l) for l in open(f)] if os.path.exists(f) else []
print('1' if eval(expr) else '0')
EOF
}
run() { local tag=$1; shift; mkdir -p "$DR/$tag/res" "$DR/$tag/work"; env DRY18=1 RES18="$DR/$tag/res" WORK18="$DR/$tag/work" "$@" nice -n 19 "$PY" q18.py "${CMD[@]}" > "$DR/$tag/out.txt" 2>&1; }

# 1 Q1 on three starts: closed, agreement, full closure check
CMD=(q1 3); run a
[ "$(q "$DR/a/res/q18_q1.jsonl" "len(rows)==3 and all(r['status']=='CLOSED' and r['agree'] is True and r['closure_check']['ok'] for r in rows)")" = 1 ] && ok "q1: 3 starts closed, agree, closure check ok" || bad "q1 rows"
[ "$(q "$DR/a/res/q18_q1.jsonl" "{r['start']:r['list_size'] for r in rows}=={'R':972,'Smirnov':26244,'c62_A_variantA':972}")" = 1 ] && ok "q1: sizes 972, 26,244, 972" || bad "q1 sizes"
# 2 resume: a second run adds no row
CMD=(q1 3); run a
[ "$(q "$DR/a/res/q18_q1.jsonl" "len(rows)==3")" = 1 ] && ok "q1: resume adds no row" || bad "q1 resume"
# 2b the in-flight reserve waits instead of stopping: RESERVE18=20 lets two Q1 tasks fit the 50 CPU-h Q1 cap; with W=3 the third waits
CMD=(q1 3); run h RESERVE18=20
[ "$(q "$DR/h/res/q18_q1.jsonl" "len(rows)==3 and all(r['status']=='CLOSED' for r in rows)")" = 1 ] && ! grep -q 'cap reached' "$DR/h/res/q18.log" && grep -q 'q1: reserve test failed with 2 in flight; waiting' "$DR/h/res/q18.log" && ok "q1: a task beyond the reserve waits and runs (3 rows, no cap stop)" || bad "q1 reserve wait"
# 3 dumps: one dump, regression 25,411, check ok, dump removed after the check
CMD=(dumps 1); run a
[ "$(q "$DR/a/res/q18_dumps.jsonl" "len(rows)==1 and rows[0]['size']==25411 and rows[0]['regression_ok'] and rows[0]['dump_check']['ok'] and rows[0]['dump_complete']")" = 1 ] && ok "dumps: R den 8 cap 144 = 25,411, all images in the component" || bad "dumps"
[ ! -e "$DR/a/work/dump_R_den8_cap144/dump.txt" ] && ok "dumps: dump file removed after a passing check" || bad "dump file kept"
# 4 Q2 on 40 starts with small limits: every start has a row; members skipped; cpu accounted
CMD=(q2 4); run a
[ "$(q "$DR/a/res/q18_q2_prep.jsonl" "len(rows)==41")" = 1 ] && ok "q2: 41 starts prepared (40 and a flip neighbour of R)" || bad "q2 prep"
[ "$(q "$DR/a/res/q18_q2.jsonl" "len({r['id'] for r in rows})==41 and all(r['status'] in ('CLOSED','TRUNCATED','TIMEOUT','MEMBER','NO_STATEMENT','IMAGE_BELOW_138') for r in rows)")" = 1 ] && ok "q2: 41 starts with a row, statuses valid" || bad "q2 rows"
[ "$(q "$DR/a/res/q18_q2.jsonl" "all(r['min_support']>=r['image_support']-40 for r in rows if r['status']=='CLOSED')")" = 1 ] && ok "q2: closed rows carry minimum supports" || bad "q2 min support"
[ -s "$DR/a/res/cpu18.json" ] && ok "cpu accounted" || bad "cpu file"
RD=$("$PY" -c "import json; print([json.loads(l)['list_sha256'] for l in open('$DR/a/res/q18_q1.jsonl') if json.loads(l)['task']=='q1_R_p3'][0])")
[ "$(q "$DR/a/res/q18_q2.jsonl" "any(r['status']=='MEMBER' and r['id']=='dry/R_flip' and [json.loads(l)['list_sha256'] for l in open('$DR/a/res/q18_q1.jsonl') if json.loads(l)['task']==r['component']]==['$RD'] for r in rows)")" = 1 ] && ok "q2: the flip neighbour of R is a MEMBER of a Q1 component equal to R's" || bad "q2 member"
[ "$(q "$DR/a/res/q18_q2.jsonl" "any(r.get('stage')==2 and r['cap']==r['image_support']+4 for r in rows)")" = 1 ] && ok "q2: stage 2 ran capped rows" || bad "q2 stage 2"
grep -q 'stage 2 projection' "$DR/a/res/q18.log" && ok "q2: stage 2 projection logged" || bad "q2 projection"
CMD=(q2check 2); run a
[ "$(q "$DR/a/res/q18_q2check.jsonl" "len(rows)==2 and all(r['status']=='CLOSED' and r['same_size'] and r['hashes_equal'] and r['closure_check']['ok'] and r.get('python_agree', True) for r in rows)")" = 1 ] && ok "q2check: 2 sampled components re-run and checked" || bad "q2check"
"$PY" -c "import json; d=json.load(open('$DR/a/res/cpu18.json')); assert set(d['by'])>={'q1','dumps','q2','q2check','driver'}, d" && ok "cpu accounted per question" || bad "cpu per question"
n1=$(wc -l < "$DR/a/res/q18_q2.jsonl")
CMD=(q2 4); run a
n2=$(wc -l < "$DR/a/res/q18_q2.jsonl")
[ "$n1" = "$n2" ] && ok "q2: resume adds no row" || bad "q2 resume ($n1 -> $n2)"
# 5 lead rule in Q2: with LEAD18=139 the flip neighbour of R (support >= 140, component of R without Q1's skip) reaches 138 or 139:
#   a LEAD file is written and no further start is submitted
CMD=(q2 2); run b LEAD18=139
[ -n "$(ls "$DR/b/res" | grep '^LEAD_')" ] && ok "q2: lead file written" || bad "q2 lead"
[ "$(q "$DR/b/res/q18_q2.jsonl" "any(r.get('status')=='LEAD' and r['id']=='dry/R_flip' for r in rows) and not any(r.get('stage')==2 for r in rows)")" = 1 ] && ok "q2: lead on the flip neighbour, census stopped" || bad "q2 lead stop"
# 6 cap gate: CAP18_H=0 starts no census task
CMD=(q2 2); run c CAP18_H=0
[ "$(q "$DR/c/res/q18_q2.jsonl" "all(r['status'] in ('MEMBER','NO_STATEMENT') for r in rows)")" = 1 ] && grep -q 'cap reached' "$DR/c/res/q18.log" && ok "q2: cap gate (nothing in flight: stop)" || bad "q2 cap gate"
# 7 STOP file: no task starts
mkdir -p "$DR/d/res"; touch "$DR/d/res/STOP"
CMD=(q2 2); run d
[ "$(q "$DR/d/res/q18_q2.jsonl" "all(r['status'] in ('MEMBER','NO_STATEMENT') for r in rows)")" = 1 ] && ok "q2: STOP file honoured" || bad "q2 STOP"
# 8a a failed regression writes HALT and stops further Q1 submissions (W=1)
CMD=(q1 1); run f BREAK18=regression
[ -e "$DR/f/res/HALT" ] && [ "$(q "$DR/f/res/q18_q1.jsonl" "len(rows)==1 and rows[0]['task']=='q1_R_p3' and rows[0]['regression_ok'] is False")" = 1 ] && ok "q1: failed regression -> HALT, no further task" || bad "q1 regression HALT"
# 8b the lock: a second command while one runs exits with code 3
mkdir -p "$DR/g/res" "$DR/g/work"
env DRY18=1 RES18="$DR/g/res" WORK18="$DR/g/work" "$PY" q18.py q1 1 > /dev/null 2>&1 &
bgpid=$!; sleep 3
env DRY18=1 RES18="$DR/g/res" WORK18="$DR/g/work" "$PY" q18.py q1 1 > /dev/null 2>&1; rc=$?
[ $rc = 3 ] && ok "lock: a concurrent command exits 3" || bad "lock (rc $rc)"
pkill -TERM -P "$bgpid" 2>/dev/null; kill "$bgpid" 2>/dev/null; wait "$bgpid" 2>/dev/null
sleep 1; pkill -f "[b]in/fbp3 $DR/g/" 2>/dev/null
# 8 HALT on a failed Q1 check: a corrupt binary path makes fbp fail -> ERROR row, no HALT needed; a planted HALT stops Q1 submissions
mkdir -p "$DR/e/res"; echo planted > "$DR/e/res/HALT"
CMD=(q1 2); run e
[ ! -s "$DR/e/res/q18_q1.jsonl" ] && ok "q1: HALT file stops submissions" || bad "q1 HALT"
if [ $fail = 0 ]; then echo DRY18_OK; else echo DRY18_FAIL; fi
