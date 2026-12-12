#!/bin/bash
# rh21b.sh -- the rehearsal's second run (PREREG_phase21.md Section 9; rows not credited; its CPU counts in "used").  rh21.sh's
# run passed every check but the pilot re-solve: its proof went to the pool's proof folder, and the pool's start-up kill of
# processes naming that folder ended the solve (rh/pilot_cpu.json, rc -9).  This run, after the code review:
#   1. the pool (cert21.py pool, pool limit 2, cap 80 h less the other rehearsal CPU) again on the rows of rh21.sh's run in
#      ../phase21_rehearsal, with the reviewed cert21.py and summarize21.py, in rh/cert_b with proof folder
#      /ephemeral/sarang/p21rh_b; the pool's self-test into rh/cert_b;
#   2. at the same time the re-solve of the pilot formula of 3,8,11,13,20,22 (CaDiCaL with LRAT output, then lrat-check) with
#      its proof in /ephemeral/sarang/p21rh_pilot, a folder that no pool names; every 30 s the resident memory of each pool
#      step and of the re-solve is sampled into rh/mem_b.tsv; END is written when the re-solve has ended and no row of
#      E21_RH waits for its job (summarize21.py pending);
#   3. rh/rehearsal21b.json: rh21.sh's checks again (the shard rows, their CPU and their peak memory from the first run; the
#      pool's jobs, the re-solve and their peak memory from this run; the CPU of both runs <= 80 h), and rh/w21 again.
# The first run's files stay.  Exit 0 if every check passes, 1 otherwise.
# Usage (from campaign/phase21_cert): bash rh21b.sh   (refuses to start without rh/rehearsal21.json, with rh/cert_b, or while a
# pool runs)
set -u
HERE=$(cd "$(dirname "$0")" && pwd -P)
RHD="$HERE/../phase21_rehearsal"
OUT="$HERE/rh"
PRF=/ephemeral/sarang/p21rh_b
PILOTPRF=/ephemeral/sarang/p21rh_pilot
TOOLS=/ephemeral/sarang/p20tools/bin
PILOT="$HERE/../phase20_strata/cert/work/3,8,11,13,20,22"
[ -f "$OUT/rehearsal21.json" ] || { echo "no first run (rh/rehearsal21.json)"; exit 1; }
[ -f "$PILOT/formula.cnf" ] && [ -f "$PILOT/digest.log" ] || { echo "the pilot's formula.cnf or digest.log is missing"; exit 1; }
[ ! -e "$OUT/cert_b" ] || { echo "$OUT/cert_b exists"; exit 1; }
! pgrep -u "$(id -u)" -f "cert21\.py pool" > /dev/null || { echo "a pool runs"; exit 1; }
set +u; source "${P21_ENV:-/ephemeral/sarang/env.sh}"; set -u
export PYTHONPATH=${P21_PYTHONPATH:-/ephemeral/sarang/envs/satlib}
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 GOTO_NUM_THREADS=1
RHD=$(cd "$RHD" && pwd -P)
mkdir -p "$OUT/cert_b" "$PRF" "$PILOTPRF"
LOG="$OUT/rh21b.log"
say() { echo "$(date -u +%FT%TZ) $*" | tee -a "$LOG"; }
bash "$HERE/check_cores21.sh" "$RHD" >> "$LOG" 2>&1 || { say "the rehearsal copy fails check_cores21.sh"; exit 1; }
say "rehearsal copy $RHD: check_cores21.sh passed; cert21.py $(sha256sum < "$HERE/cert21.py" | cut -c1-64), summarize21.py $(sha256sum < "$HERE/summarize21.py" | cut -c1-64)"
export P21_CORES="$RHD" P21_QROOT="$RHD" P21_CERT_DIR="$OUT/cert_b" P21_PROOFS="$PRF"
python "$HERE/cert21.py" selftest >> "$LOG" 2>&1 || { say "the tools' self-test failed"; exit 1; }
echo 2 > "$OUT/cert_b/pool_limit"
capfiles() {  # cap.json (80 h) and other_used.json (the rehearsal's shard CPU, the first pool's and the re-solves') for the pool
  python - "$RHD" "$OUT" <<'EOF'
import glob, json, os, sys, time
rhd, out = sys.argv[1:3]
u = sum(json.load(open(f))["cpu_s"] for f in glob.glob(os.path.join(rhd, "E21_*", "cpu_*.json")))
u += sum(json.load(open(f))["cpu_s"] for f in glob.glob(os.path.join(out, "pilot_cpu*.json")))
p = os.path.join(out, "cert", "cpu.json")
u += json.load(open(p))["cpu_s"] if os.path.exists(p) else 0.0
for n, v in (("cap.json", {"cap_h": 80.0}), ("other_used.json", {"cpu_s": u, "at": time.time()})):
    json.dump(v, open(os.path.join(out, "cert_b", n + ".part"), "w")); os.replace(os.path.join(out, "cert_b", n + ".part"), os.path.join(out, "cert_b", n))
EOF
}
capfiles
python3 - "$OUT" "$PRF" "$PILOTPRF" <<'EOF' &
import os, sys, time
out, prf, pprf = sys.argv[1:4]
def procs():
    P = {}
    for p in os.listdir("/proc"):
        if p.isdigit():
            try:
                st = open("/proc/%s/stat" % p).read().rsplit(")", 1)[1].split()
                cmd = open("/proc/%s/cmdline" % p, "rb").read().replace(b"\0", b" ").decode("utf-8", "replace")
                P[int(p)] = (int(st[1]), int(st[21]) * os.sysconf("SC_PAGE_SIZE") // 1024, cmd)
            except (OSError, IndexError, ValueError):
                pass
    return P
mark = lambda c: "pool" if ((out + "/cert_b/work") in c or (prf + "/") in c) else "pilot" if (pprf + "/") in c else None
f = open(os.path.join(out, "mem_b.tsv"), "a")
while not os.path.exists(os.path.join(out, "SAMPLER_END_B")):
    P = procs(); kids = {}
    for p, (pp, r, c) in P.items():
        kids.setdefault(pp, []).append(p)
    t = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    for p, (pp, r, c) in P.items():
        kind = mark(c)
        if kind is None or (pp in P and mark(P[pp][2]) == kind):
            continue
        st, tot, n = [p], 0, 0
        while st:
            q = st.pop(); tot += P[q][1] if q in P else 0; n += 1; st += kids.get(q, [])
        f.write("%s\t%s\t%d\t%d\t%d\t%s\n" % (t, kind, p, tot, n, c[:120])); f.flush()
    time.sleep(30)
EOF
spid=$!
trap 'touch "$OUT/SAMPLER_END_B"; kill "$spid" 2> /dev/null' EXIT
nohup setsid python "$HERE/cert21.py" pool >> "$OUT/cert_b/pool.out" 2>&1 < /dev/null & ppid=$!
say "start: the pool (pid $ppid) on the rows of E21_RH and E21_RH_TC, and the pilot re-solve (proof in $PILOTPRF)"
( exec python - "$PILOT" "$PILOTPRF" "$OUT" "$TOOLS" <<'EOF'
import ctypes, json, os, resource, signal, subprocess, sys, time, hashlib
pilot, prf, out, tools = sys.argv[1:5]
pr = os.path.join(prf, "pilot_3_8_11_13_20_22.lrat")
def bye(*_):                                               # interrupted: no proof is left behind (the tools die with us)
    if os.path.exists(pr):
        os.remove(pr)
    sys.exit(143)
signal.signal(signal.SIGTERM, bye); signal.signal(signal.SIGHUP, bye); signal.signal(signal.SIGINT, bye)
def pre():                                                 # 24 CPU-h, 64 GB, killed with this process
    resource.setrlimit(resource.RLIMIT_CPU, (24 * 3600, 24 * 3600))
    resource.setrlimit(resource.RLIMIT_AS, (64 << 30, 64 << 30))
    ctypes.CDLL("libc.so.6").prctl(1, signal.SIGKILL)
def run(argv, log):
    t0 = time.time(); r0 = resource.getrusage(resource.RUSAGE_CHILDREN)
    rc = subprocess.run(["nice", "-n", "19"] + argv, stdout=open(log, "w"), stderr=subprocess.STDOUT, preexec_fn=pre).returncode
    r1 = resource.getrusage(resource.RUSAGE_CHILDREN)
    return rc, r1.ru_utime + r1.ru_stime - r0.ru_utime - r0.ru_stime, round(time.time() - t0, 1), r1.ru_maxrss
rc1, c1, w1, m1 = run([os.path.join(tools, "cadical"), "--lrat=true", "--binary=false", "-q", os.path.join(pilot, "formula.cnf"), pr], os.path.join(out, "pilot_b_solve.log"))
h = hashlib.sha256()
open(pr, "ab").close()                                     # a solve that wrote nothing gives an empty proof (not equal)
with open(pr, "rb") as f:
    for b in iter(lambda: f.read(1 << 24), b""):
        h.update(b)
size = os.path.getsize(pr)
rc2, c2, w2, m2 = run([os.path.join(tools, "lrat-check"), os.path.join(pilot, "formula.cnf"), pr], os.path.join(out, "pilot_b_check.log"))
verified = any(l.strip() == "c VERIFIED" for l in open(os.path.join(out, "pilot_b_check.log")))
os.remove(pr)
want = open(os.path.join(pilot, "digest.log")).read().split()[0]
json.dump(dict(cpu_s=round(c1 + c2, 1), solve=dict(rc=rc1, cpu_s=round(c1, 1), wall_s=w1), check=dict(rc=rc2, cpu_s=round(c2, 1), wall_s=w2, verified=verified),
               proof_sha256=h.hexdigest(), pilot_sha256=want, equal=h.hexdigest() == want, proof_bytes=size, maxrss_kb=max(m1, m2)),
          open(os.path.join(out, "pilot_cpu_b.json.part"), "w"), indent=1)
os.replace(os.path.join(out, "pilot_cpu_b.json.part"), os.path.join(out, "pilot_cpu_b.json"))
EOF
) > "$OUT/pilot_b.out" 2>&1 & p3=$!
trap 'touch "$OUT/SAMPLER_END_B"; kill "$spid" "$p3" 2> /dev/null' EXIT
k=0
while true; do
  sleep 60; capfiles
  kill -0 $p3 2> /dev/null && continue
  n=$(python "$HERE/summarize21.py" pending "$RHD" "$OUT/cert_b" E21_RH E21_RH_TC 2>> "$LOG" | tail -1)
  [ "$n" = 0 ] && break
  kill -0 $ppid 2> /dev/null || { say "the pool exited with $n rows waiting"; break; }
  k=$(( k + 1 )); [ $k -ge 360 ] && { say "6 h after the re-solve: $n rows still wait; END"; break; }
done
wait $p3; r3=$?
capfiles; date -u +%FT%TZ > "$OUT/cert_b/END"
while kill -0 $ppid 2> /dev/null; do sleep 30; capfiles; done
touch "$OUT/SAMPLER_END_B"; kill "$spid" 2> /dev/null; trap - EXIT
say "the pool ended; the pilot re-solve exit $r3"
python - "$HERE" "$RHD" "$OUT" <<'EOF' | tee -a "$LOG"
import glob, json, os, sys
here, rhd, out = sys.argv[1:4]
sys.path.insert(0, here)
import summarize21 as S
first = json.load(open(os.path.join(out, "rehearsal21.json")))
cb = os.path.join(out, "cert_b")
res = dict(first_run=dict(exits=first["exits"], checks=first["checks"], cpu_h=first["cpu_h"]), checks={}, rows={})
recs = S.records(cb)
tools = json.load(open(os.path.join(cb, "selftest.json")))["tools"]
dig = S.Digests(cb, rhd)
shard = 0.0
for name in ("E21_RH", "E21_RH_TC"):
    q = os.path.join(rhd, name)
    shard += sum(json.load(open(f))["cpu_s"] for f in glob.glob(os.path.join(q, "cpu_*.json")))
    hdrs, by = S.finals(q)
    res["checks"][name + "_code_sha256"] = bool(hdrs) and all(h.get("code_sha256") == S.CODE21 for h in hdrs)
    res["checks"][name + "_all_sets_have_rows"] = sorted(map(list, by)) == sorted(json.load(open(os.path.join(out, "sets", name + ".json"))))
    for F, (r, h) in sorted(by.items()):
        j = S.join_row(name, F, r, h, recs, dig, hdrs[0]["budget"] if hdrs else None, "R", tools)
        res["rows"][S.key(F)] = dict(qdir=name, status=r["status"], reason=r.get("reason"), joined=j["status"], joined_reason=j["reason"], tier=j["tier"],
                                    cpu_s=r.get("cpu_s"), pool_cpu_s=j["pool_cpu_s"], cores=r.get("cores"), residual=r.get("residual"),
                                    switch=r.get("p21_switch"), kinds=[list(k) for k in S.S16.solved_kinds(r)] if r["status"] == "SOLVED" else [])
dig.save()
rh = [v for v in res["rows"].values() if v["qdir"] == "E21_RH"]
res["checks"]["rh_pending_and_certified"] = len(rh) == 2 and all(v["reason"] == "certificate_pending" and v["joined"] == "ALL_REFUTED"
                                                                 and v["tier"] == S.TIER_III and v["switch"] for v in rh)
tc = [v for v in res["rows"].values() if v["qdir"] == "E21_RH_TC"]
res["checks"]["tc_solved_R_138"] = len(tc) == 1 and any(k[0] == "R" and k[1] == 138 and k[2] for k in tc[0]["kinds"])
res["checks"]["no_support_137"] = not any(k[1] <= 137 and k[2] for v in res["rows"].values() for k in v["kinds"])
if not res["checks"]["no_support_137"] or glob.glob(os.path.join(rhd, "E21_RH", "HIT_*.json")):
    json.dump(res["rows"], open(os.path.join(out, "ALERT_RH_HIT_B.json"), "w"), indent=1)
    print("ALERT: a SOLVED row of support <= 137 or a HIT file in the rehearsal (rh/ALERT_RH_HIT_B.json)")
pc = json.load(open(os.path.join(out, "pilot_cpu_b.json"))) if os.path.exists(os.path.join(out, "pilot_cpu_b.json")) else {}
res["pilot_resolve"] = pc
res["checks"]["pilot_proof_bit_for_bit_and_verified"] = bool(pc.get("equal")) and bool((pc.get("check") or {}).get("verified"))
pool_a = json.load(open(os.path.join(out, "cert", "cpu.json")))["cpu_s"] if os.path.exists(os.path.join(out, "cert", "cpu.json")) else 0.0
pool_b = json.load(open(os.path.join(cb, "cpu.json")))["cpu_s"] if os.path.exists(os.path.join(cb, "cpu.json")) else 0.0
pilot_a = json.load(open(os.path.join(out, "pilot_cpu.json")))["cpu_s"] if os.path.exists(os.path.join(out, "pilot_cpu.json")) else 0.0
res["records"] = [dict(job=r["job"], outcome=r["outcome"], attempt=r["attempt"], cpu_s=r["cpu_s"], rss_kb=r.get("rss_kb"), proof_size=r.get("proof_size"))
                  for r in (json.loads(l) for l in open(os.path.join(cb, "xcert.jsonl")))] if os.path.exists(os.path.join(cb, "xcert.jsonl")) else []
res["checks"]["no_pool_halt"] = not os.path.exists(os.path.join(cb, "POOL_HALT"))
lastrec = {}
for r in res["records"]:
    lastrec[r["job"]] = r
res["checks"]["pool_jobs_checked"] = len(lastrec) == 2 and all(r["outcome"] == "checked" for r in lastrec.values())
res["cpu_h"] = dict(shards=round(shard / 3600, 2), pool_first=round(pool_a / 3600, 2), pool=round(pool_b / 3600, 2),
                    pilot_first=round(pilot_a / 3600, 2), pilot=round((pc.get("cpu_s") or 0) / 3600, 2))
res["cpu_h"]["total"] = round(sum(res["cpu_h"].values()), 2)
res["checks"]["cpu_within_80_h"] = res["cpu_h"]["total"] <= 80.0
peak = {"shard": 0, "pool": 0}
for fn, kinds in (("mem.tsv", ("shard",)), ("mem_b.tsv", ("pool", "pilot"))):
    p = os.path.join(out, fn)
    for l in open(p) if os.path.exists(p) else []:
        f = l.split("\t")
        if f[1] in kinds:
            k = "shard" if f[1] == "shard" else "pool"
            peak[k] = max(peak[k], int(f[3]))
for r in res["records"]:
    for v in (r.get("rss_kb") or {}).values():
        peak["pool"] = max(peak["pool"], v or 0)
peak["pool"] = max(peak["pool"], pc.get("maxrss_kb") or 0)
res["peak_rss_gib"] = {k: round(v / 2 ** 20, 3) for k, v in peak.items()}
memtotal = next(int(l.split()[1]) for l in open("/proc/meminfo") if l.startswith("MemTotal:"))
quarter = memtotal / 4 / 2 ** 20
res["memory"] = dict(memtotal_gib=round(memtotal / 2 ** 20, 1), quarter_gib=round(quarter, 1))
p = max(peak.values())
res["w21"] = min(80, int(quarter / (1.5 * p / 2 ** 20))) if p else 80
res["checks"]["memory_sampled"] = peak["shard"] > 0 and peak["pool"] > 0
fe = first["exits"]
res["ok"] = all(res["checks"].values()) and fe["E21_RH"] == 0 and fe["E21_RH_TC"] == 0
json.dump(res, open(os.path.join(out, "rehearsal21b.json"), "w"), indent=1)
open(os.path.join(out, "w21"), "w").write("%d\n" % res["w21"])
print(json.dumps(dict(ok=res["ok"], checks=res["checks"], cpu_h=res["cpu_h"], peak=res["peak_rss_gib"], w21=res["w21"])))
sys.exit(0 if res["ok"] else 1)
EOF
