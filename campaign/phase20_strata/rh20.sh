#!/bin/bash
# rh20.sh -- the rehearsal of Phase 20 (PREREG_phase20.md Section 9; rows not credited; at most 120 CPU-h, counted in
# "used").  Runs in ../phase20_rehearsal (a copy made by make_cores20.sh with its own controls), never in ../phase20_cores.
#   1. check_cores20.sh on the rehearsal copy; the set files of make_sets20.py written into rh/sets (the same files the
#      driver writes at its first start: E20_RH.json, five sets: the two costliest credited Q3 sets of S42, one V1 set of
#      the cegar class, a credited set with at least 400 Q3 patterns, the longest E17_T closure; E20_RH_TC.json, a TC set of
#      s = 42 at budget 138).
#   2. E20_RH_TC (W 1, budget 138, CPU cap 20 h) and E20_RH (W 5, budget 137, CPU cap 100 h) run at the same time with
#      run_q14.sh; every 30 s the resident memory of each worker's process tree (an "r14c.py run" process and its
#      descendants: the cegar and xcore children) is sampled into rh/mem.tsv.
#   3. rh/rehearsal20.json: the rows (status, cpu_s, cegar_s, time after the cegar step), the TC check (SOLVED with a valid
#      support-138 scheme on R's pattern), the longest E17_T closure's status against E17_T's, the code SHA-256 of the
#      headers against CODE20, the CPU used, the peak memory of a worker tree and W20 = min(64, floor(460 GiB / (1.5 x
#      peak))); rh/w20 holds W20 (read by p20_driver.sh; pinned).  Exit 0 if every check passes, 1 otherwise.
# Usage (from campaign/phase20_strata): bash rh20.sh   (one run; refuses to start if rh/ exists)
set -u
HERE=$(cd "$(dirname "$0")" && pwd -P)
RHD=$(cd "$HERE/../phase20_rehearsal" && pwd -P) || { echo "no ../phase20_rehearsal"; exit 1; }
OUT="$HERE/rh"
[ ! -e "$OUT" ] || { echo "$OUT exists"; exit 1; }
set +u; source "${P20_ENV:-/ephemeral/sarang/env.sh}"; set -u
export PYTHONPATH=${P20_PYTHONPATH:-/ephemeral/sarang/envs/satlib}
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 GOTO_NUM_THREADS=1
P14RUN=${P20_P14RUN:-/data/ruchita-v2/runs/P14_cores_20261121/campaign/phase14_cores}
mkdir -p "$OUT/sets"
LOG="$OUT/rh20.log"
say() { echo "$(date -u +%FT%TZ) $*" | tee -a "$LOG"; }
bash "$HERE/check_cores20.sh" "$RHD" >> "$LOG" 2>&1 || { say "the rehearsal copy fails check_cores20.sh"; exit 1; }
[ -f "$RHD/controls.json" ] || { say "the rehearsal copy has no controls.json"; exit 1; }
python "$HERE/make_sets20.py" "$HERE/../phase14_cores" "$HERE/../phase17_cores" "$HERE/../phase16_r6" "$HERE/../phase17_closure" \
  "$P14RUN/C2_Q3" "$OUT/sets" >> "$LOG" 2>&1 || { say "make_sets20.py failed"; exit 1; }
( cd "$OUT/sets" && sha256sum *.json > ../sets.sha256 )
sampler() {  # every 30 s: one line per worker tree: time, worker pid, summed RSS (KiB) of the tree, processes in the tree
  while true; do
    ps -ww -u "$(id -u)" -o pid=,ppid=,rss=,args= | python3 -c '
import os, sys, time
rhd = sys.argv[1]; P = {}
for l in sys.stdin:
    f = l.split(None, 3)
    if len(f) < 4:
        continue
    P[int(f[0])] = (int(f[1]), int(f[2]), f[3])
def cwd(p):
    try:
        return os.path.realpath("/proc/%d/cwd" % p)
    except OSError:
        return ""
roots = [p for p, (pp, r, a) in P.items() if "r14c.py run" in a and cwd(p).startswith(rhd)]
kids = {}
for p, (pp, r, a) in P.items():
    kids.setdefault(pp, []).append(p)
t = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
for w in roots:
    st, tot, n = [w], 0, 0
    while st:
        p = st.pop(); tot += P[p][1]; n += 1; st += kids.get(p, [])
    print("%s\t%d\t%d\t%d" % (t, w, tot, n))
' "$RHD" >> "$OUT/mem.tsv"
    sleep 30
  done
}
sampler & spid=$!
trap 'kill "$spid" 2> /dev/null' EXIT
say "start: E20_RH_TC (W 1, budget 138, cap 20 h) and E20_RH (W 5, budget 137, cap 100 h) in $RHD"
( cd "$RHD" && bash run_q14.sh E20_RH_TC R 6 138 1 5000 - 226 20 "$OUT/sets/E20_RH_TC.json" ) > "$OUT/run_tc.out" 2>&1 & p1=$!
( cd "$RHD" && bash run_q14.sh E20_RH R 6 137 5 5000 - 225 100 "$OUT/sets/E20_RH.json" ) > "$OUT/run_rh.out" 2>&1 & p2=$!
wait $p1; r1=$?; wait $p2; r2=$?
kill "$spid" 2> /dev/null; trap - EXIT
say "run_q14.sh exits: E20_RH_TC $r1, E20_RH $r2"
python - "$HERE" "$RHD" "$OUT" "$r1" "$r2" <<'EOF' | tee -a "$LOG"
import glob, json, math, os, sys
here, rhd, out, r1, r2 = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5])
sys.path.insert(0, here)
import summarize20 as S
m = json.load(open(os.path.join(out, "sets", "manifest20.json")))
res = dict(exits=dict(E20_RH_TC=r1, E20_RH=r2), checks={}, rows={})
cpu = 0.0
for name in ("E20_RH_TC", "E20_RH"):
    q = os.path.join(rhd, name)
    cpu += sum(json.load(open(f))["cpu_s"] for f in glob.glob(os.path.join(q, "cpu_*.json")))
    hdrs, by, _ = S.S14.final_rows(q)
    res["checks"][name + "_code_sha256"] = bool(hdrs) and all(h.get("code_sha256") == S.CODE20 for h in hdrs)
    res["checks"][name + "_all_sets_have_rows"] = sorted(map(list, by)) == sorted(json.load(open(os.path.join(out, "sets", name + ".json"))))
    for F, r in sorted(by.items()):
        res["rows"][S.key(F)] = dict(qdir=name, status=r["status"], reason=S.S17.reason_of(r), cpu_s=r.get("cpu_s"), cegar_s=r.get("cegar_s"),
                                    after_cegar_s=S.time_after_cegar(r), classes=S.classes_of(r), patterns=r.get("patterns"),
                                    kinds=[list(k) for k in S.S16.solved_kinds(r)] if r["status"] == "SOLVED" else [])
tc = [v for v in res["rows"].values() if v["qdir"] == "E20_RH_TC"]
res["checks"]["tc_solved_R_138"] = len(tc) == 1 and any(k[0] == "R" and k[1] == 138 and k[2] for k in tc[0]["kinds"])
res["checks"]["no_support_137"] = not any(k[1] <= 137 and k[2] for v in res["rows"].values() for k in v["kinds"])
if not res["checks"]["no_support_137"] or glob.glob(os.path.join(rhd, "E20_RH", "HIT_*.json")):
    json.dump(res["rows"], open(os.path.join(out, "ALERT_RH_HIT.json"), "w"), indent=1)     # a hit in the rehearsal: alert
    print("ALERT: a SOLVED row of support <= 137 or a HIT file in the rehearsal (rh/ALERT_RH_HIT.json)")
lf = S.key(m["rehearsal"]["e17t_longest"])
e17t = S.S14.final_rows(os.path.join(here, "..", "phase17_cores", "E17_T"))[1]
want = e17t[S.unkey(lf)]["status"]
assert want == m["rehearsal"]["e17t_longest_status"], (want, m["rehearsal"]["e17t_longest_status"])
got = res["rows"].get(lf, {}).get("status")
res["checks"]["longest_E17_T_closure_status"] = got == want
res["longest_E17_T_closure"] = dict(freed=lf, phase17=want, rehearsal=got)
res["cpu_h"] = round(cpu / 3600, 2)
res["checks"]["cpu_within_120_h"] = res["cpu_h"] <= 120.0
peak = 0
for l in open(os.path.join(out, "mem.tsv")) if os.path.exists(os.path.join(out, "mem.tsv")) else []:
    f = l.split("\t")
    peak = max(peak, int(f[2]))
res["peak_worker_tree_rss_gib"] = round(peak / 2 ** 20, 2)
res["w20"] = min(64, int(460 / (1.5 * peak / 2 ** 20))) if peak else 64
res["checks"]["memory_sampled"] = peak > 0
res["ok"] = all(res["checks"].values()) and r1 == 0 and r2 == 0
json.dump(res, open(os.path.join(out, "rehearsal20.json"), "w"), indent=1)
open(os.path.join(out, "w20"), "w").write("%d\n" % res["w20"])
print(json.dumps(dict(ok=res["ok"], checks=res["checks"], cpu_h=res["cpu_h"], peak_gib=res["peak_worker_tree_rss_gib"], w20=res["w20"])))
sys.exit(0 if res["ok"] else 1)
EOF
