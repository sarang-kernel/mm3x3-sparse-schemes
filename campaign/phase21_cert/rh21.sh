#!/bin/bash
# rh21.sh -- the rehearsal of Phase 21 (PREREG_phase21.md Section 9; rows not credited; at most 80 CPU-h, counted in
# "used").  Runs in ../phase21_rehearsal (a copy made by make_cores21.sh), never in ../phase21_cores, with its own pool
# folder rh/cert and proof folder /ephemeral/sarang/p21rh.
#   1. make_cores21.sh ../phase21_rehearsal; its controls.json is phase21_cores's (the same files byte for byte: the copy
#      passes check_cores21.sh, code SHA-256 included); the pool's self-test into rh/cert; the set files of make_sets21.py
#      into rh/sets (the files the driver writes at its first start; rh/sets.sha256 is checked there): E21_RH.json (credited
#      Q3 ALL_REFUTED sets of s = 40 and 41) and E21_RH_TC.json (a credited Q3 UNSAT set of s = 42, at budget 138).
#   2. E21_RH (W 2, budget 137, CPU cap 50 h) and E21_RH_TC (W 1, budget 138, CPU cap 15 h) with run_q14.sh and
#      P21_CERT_PENDING=1, the pool (cert21.py pool, pool limit 2, cap 80 h less the other rehearsal CPU), and the re-solve
#      of the pilot formula of 3,8,11,13,20,22 (CaDiCaL with LRAT output, then lrat-check), at the same time; every 30 s the
#      resident memory of each shard tree and pool step is sampled into rh/mem.tsv.  END is written when the shards end.
#   3. rh/rehearsal21.json: E21_RH's rows pending and certified (joined ALL_REFUTED, tier III), E21_RH_TC SOLVED with a
#      valid support-138 scheme on R's pattern, the headers' code SHA-256, the pilot formula's proof SHA-256 equal to the
#      pilot's and verified, no support-137 row, the CPU (<= 80 h), the peak memory of a shard tree and of a pool step, and
#      W21 = min(80, floor(quarter of the node's memory / (1.5 x peak))); rh/w21 holds W21 (read by p21_driver.sh).
#      rh/pilot_cpu.json holds the re-solve's CPU (counted in "used").  Exit 0 if every check passes, 1 otherwise.
# Usage (from campaign/phase21_cert): bash rh21.sh   (one run; refuses to start if rh/ or ../phase21_rehearsal exists)
set -u
HERE=$(cd "$(dirname "$0")" && pwd -P)
RHD="$HERE/../phase21_rehearsal"
OUT="$HERE/rh"
PRF=/ephemeral/sarang/p21rh
TOOLS=/ephemeral/sarang/p20tools/bin
PILOT="$HERE/../phase20_strata/cert/work/3,8,11,13,20,22"
[ ! -e "$OUT" ] || { echo "$OUT exists"; exit 1; }
[ ! -e "$RHD" ] || { echo "$RHD exists"; exit 1; }
set +u; source "${P21_ENV:-/ephemeral/sarang/env.sh}"; set -u
export PYTHONPATH=${P21_PYTHONPATH:-/ephemeral/sarang/envs/satlib}
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 GOTO_NUM_THREADS=1
P14RUN=${P21_P14RUN:-/data/ruchita-v2/runs/P14_cores_20261121/campaign/phase14_cores}
mkdir -p "$OUT/sets" "$OUT/cert" "$PRF"
LOG="$OUT/rh21.log"
say() { echo "$(date -u +%FT%TZ) $*" | tee -a "$LOG"; }
bash "$HERE/make_cores21.sh" "$RHD" >> "$LOG" 2>&1 || { say "make_cores21.sh failed"; exit 1; }
RHD=$(cd "$RHD" && pwd -P)
cp -p "$HERE/../phase21_cores/controls.json" "$RHD/controls.json"
bash "$HERE/check_cores21.sh" "$RHD" >> "$LOG" 2>&1 || { say "the rehearsal copy fails check_cores21.sh"; exit 1; }
say "rehearsal copy $RHD: check_cores21.sh passed; controls.json $(sha256sum < "$RHD/controls.json" | cut -c1-64) (phase21_cores's)"
C=$HERE/..
python "$HERE/make_sets21.py" sets "$C/phase14_cores" "$C/phase17_cores" "$C/phase16_r6" "$C/phase17_closure" "$P14RUN/C2_Q3" \
  "$C/phase20_strata" "$OUT/sets" >> "$LOG" 2>&1 || { say "make_sets21.py failed"; exit 1; }
( cd "$OUT/sets" && sha256sum *.json > ../sets.sha256 )
export P21_CORES="$RHD" P21_QROOT="$RHD" P21_CERT_DIR="$OUT/cert" P21_PROOFS="$PRF"
python "$HERE/cert21.py" selftest >> "$LOG" 2>&1 || { say "the tools' self-test failed"; exit 1; }
echo 2 > "$OUT/cert/pool_limit"
capfiles() {  # cap.json (80 h) and other_used.json (the rehearsal's shard CPU and the pilot re-solve's) for the pool
  python - "$RHD" "$OUT" <<'EOF'
import glob, json, os, sys, time
rhd, out = sys.argv[1:3]
u = sum(json.load(open(f))["cpu_s"] for f in glob.glob(os.path.join(rhd, "E21_*", "cpu_*.json")))
p = os.path.join(out, "pilot_cpu.json")
u += json.load(open(p))["cpu_s"] if os.path.exists(p) else 0.0
for n, v in (("cap.json", {"cap_h": 80.0}), ("other_used.json", {"cpu_s": u, "at": time.time()})):
    json.dump(v, open(os.path.join(out, "cert", n + ".part"), "w")); os.replace(os.path.join(out, "cert", n + ".part"), os.path.join(out, "cert", n))
EOF
}
capfiles
python3 - "$RHD" "$OUT" "$PRF" <<'EOF' &
import os, sys, time
rhd, out, prf = sys.argv[1:4]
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
f = open(os.path.join(out, "mem.tsv"), "a")
while not os.path.exists(os.path.join(out, "SAMPLER_END")):
    P = procs(); kids = {}
    for p, (pp, r, c) in P.items():
        kids.setdefault(pp, []).append(p)
    t = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    for p, (pp, r, c) in P.items():
        kind = "shard" if ("r14c.py run" in c and rhd in c) else "pool" if ((out + "/cert/work") in c or (prf + "/") in c) else None
        if kind is None or (pp in P and kind == "pool" and ((out + "/cert/work") in P[pp][2] or (prf + "/") in P[pp][2])):
            continue
        st, tot, n = [p], 0, 0
        while st:
            q = st.pop(); tot += P[q][1] if q in P else 0; n += 1; st += kids.get(q, [])
        f.write("%s\t%s\t%d\t%d\t%d\t%s\n" % (t, kind, p, tot, n, c[:120])); f.flush()
    time.sleep(30)
EOF
spid=$!
trap 'touch "$OUT/SAMPLER_END"; kill "$spid" 2> /dev/null' EXIT
nohup setsid python "$HERE/cert21.py" pool >> "$OUT/cert/pool.out" 2>&1 < /dev/null & ppid=$!
say "start: E21_RH (W 2, budget 137, cap 50 h), E21_RH_TC (W 1, budget 138, cap 15 h), the pool (pid $ppid) and the pilot re-solve"
( cd "$RHD" && P21_CERT_PENDING=1 bash run_q14.sh E21_RH R 6 137 2 5000 - 233 50 "$OUT/sets/E21_RH.json" ) > "$OUT/run_rh.out" 2>&1 & p1=$!
( cd "$RHD" && P21_CERT_PENDING=1 bash run_q14.sh E21_RH_TC R 6 138 1 5000 - 234 15 "$OUT/sets/E21_RH_TC.json" ) > "$OUT/run_tc.out" 2>&1 & p2=$!
( python - "$PILOT" "$PRF" "$OUT" "$TOOLS" <<'EOF'
import json, os, resource, subprocess, sys, time, hashlib
pilot, prf, out, tools = sys.argv[1:5]
def run(argv, log):
    t0 = time.time(); r0 = resource.getrusage(resource.RUSAGE_CHILDREN)
    rc = subprocess.run(["nice", "-n", "19"] + argv, stdout=open(log, "w"), stderr=subprocess.STDOUT).returncode
    r1 = resource.getrusage(resource.RUSAGE_CHILDREN)
    return rc, r1.ru_utime + r1.ru_stime - r0.ru_utime - r0.ru_stime, round(time.time() - t0, 1), r1.ru_maxrss
pr = os.path.join(prf, "pilot_3_8_11_13_20_22.lrat")
rc1, c1, w1, m1 = run([os.path.join(tools, "cadical"), "--lrat=true", "--binary=false", "-q", os.path.join(pilot, "formula.cnf"), pr], os.path.join(out, "pilot_solve.log"))
h = hashlib.sha256()
with open(pr, "rb") as f:
    for b in iter(lambda: f.read(1 << 24), b""):
        h.update(b)
size = os.path.getsize(pr)
rc2, c2, w2, m2 = run([os.path.join(tools, "lrat-check"), os.path.join(pilot, "formula.cnf"), pr], os.path.join(out, "pilot_check.log"))
verified = any(l.strip() == "c VERIFIED" for l in open(os.path.join(out, "pilot_check.log")))
os.remove(pr)
want = open(os.path.join(pilot, "digest.log")).read().split()[0]
json.dump(dict(cpu_s=round(c1 + c2, 1), solve=dict(rc=rc1, cpu_s=round(c1, 1), wall_s=w1), check=dict(rc=rc2, cpu_s=round(c2, 1), wall_s=w2, verified=verified),
               proof_sha256=h.hexdigest(), pilot_sha256=want, equal=h.hexdigest() == want, proof_bytes=size, maxrss_kb=max(m1, m2)),
          open(os.path.join(out, "pilot_cpu.json"), "w"), indent=1)
EOF
) > "$OUT/pilot.out" 2>&1 & p3=$!
while kill -0 $p1 2> /dev/null || kill -0 $p2 2> /dev/null; do sleep 300; capfiles; done
wait $p1; r1=$?; wait $p2; r2=$?
say "run_q14.sh exits: E21_RH $r1, E21_RH_TC $r2; waiting for the pool and the pilot re-solve"
wait $p3; r3=$?
capfiles; date -u +%FT%TZ > "$OUT/cert/END"
while kill -0 $ppid 2> /dev/null; do sleep 60; capfiles; done
touch "$OUT/SAMPLER_END"; kill "$spid" 2> /dev/null; trap - EXIT
say "the pool ended; the pilot re-solve exit $r3"
python - "$HERE" "$RHD" "$OUT" "$r1" "$r2" <<'EOF' | tee -a "$LOG"
import glob, json, os, sys
here, rhd, out, r1, r2 = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5])
sys.path.insert(0, here)
import summarize21 as S
import cert21 as C21
res = dict(exits=dict(E21_RH=r1, E21_RH_TC=r2), checks={}, rows={})
recs = S.records(os.path.join(out, "cert"))
dig = S.Digests(os.path.join(out, "cert"), rhd)
shard = 0.0
for name in ("E21_RH", "E21_RH_TC"):
    q = os.path.join(rhd, name)
    shard += sum(json.load(open(f))["cpu_s"] for f in glob.glob(os.path.join(q, "cpu_*.json")))
    hdrs, by = S.finals(q)
    res["checks"][name + "_code_sha256"] = bool(hdrs) and all(h.get("code_sha256") == S.CODE21 for h in hdrs)
    res["checks"][name + "_all_sets_have_rows"] = sorted(map(list, by)) == sorted(json.load(open(os.path.join(out, "sets", name + ".json"))))
    for F, (r, h) in sorted(by.items()):
        j = S.join_row(name, F, r, h, recs, dig, hdrs[0]["budget"] if hdrs else None, "R")
        res["rows"][S.key(F)] = dict(qdir=name, status=r["status"], reason=r.get("reason"), joined=j["status"], tier=j["tier"], cpu_s=r.get("cpu_s"),
                                    pool_cpu_s=j["pool_cpu_s"], cores=r.get("cores"), residual=r.get("residual"), switch=r.get("p21_switch"),
                                    kinds=[list(k) for k in S.S16.solved_kinds(r)] if r["status"] == "SOLVED" else [])
dig.save()
rh = [v for v in res["rows"].values() if v["qdir"] == "E21_RH"]
res["checks"]["rh_pending_and_certified"] = len(rh) == 2 and all(v["reason"] == "certificate_pending" and v["joined"] == "ALL_REFUTED"
                                                                 and v["tier"] == S.TIER_III and v["switch"] for v in rh)
tc = [v for v in res["rows"].values() if v["qdir"] == "E21_RH_TC"]
res["checks"]["tc_solved_R_138"] = len(tc) == 1 and any(k[0] == "R" and k[1] == 138 and k[2] for k in tc[0]["kinds"])
res["checks"]["no_support_137"] = not any(k[1] <= 137 and k[2] for v in res["rows"].values() for k in v["kinds"])
if not res["checks"]["no_support_137"] or glob.glob(os.path.join(rhd, "E21_RH", "HIT_*.json")):
    json.dump(res["rows"], open(os.path.join(out, "ALERT_RH_HIT.json"), "w"), indent=1)
    print("ALERT: a SOLVED row of support <= 137 or a HIT file in the rehearsal (rh/ALERT_RH_HIT.json)")
pc = json.load(open(os.path.join(out, "pilot_cpu.json"))) if os.path.exists(os.path.join(out, "pilot_cpu.json")) else {}
res["pilot_resolve"] = pc
res["checks"]["pilot_proof_bit_for_bit_and_verified"] = bool(pc.get("equal")) and bool((pc.get("check") or {}).get("verified"))
pool = json.load(open(os.path.join(out, "cert", "cpu.json")))["cpu_s"] if os.path.exists(os.path.join(out, "cert", "cpu.json")) else 0.0
res["records"] = [dict(job=r["job"], outcome=r["outcome"], attempt=r["attempt"], cpu_s=r["cpu_s"], rss_kb=r.get("rss_kb"), proof_size=r.get("proof_size"))
                  for r in (json.loads(l) for l in open(os.path.join(out, "cert", "xcert.jsonl")))] if os.path.exists(os.path.join(out, "cert", "xcert.jsonl")) else []
res["checks"]["no_pool_halt"] = not os.path.exists(os.path.join(out, "cert", "POOL_HALT"))
res["cpu_h"] = dict(shards=round(shard / 3600, 2), pool=round(pool / 3600, 2), pilot=round((pc.get("cpu_s") or 0) / 3600, 2))
res["cpu_h"]["total"] = round(sum(res["cpu_h"].values()), 2)
res["checks"]["cpu_within_80_h"] = res["cpu_h"]["total"] <= 80.0
peak = {"shard": 0, "pool": 0}
for l in open(os.path.join(out, "mem.tsv")) if os.path.exists(os.path.join(out, "mem.tsv")) else []:
    f = l.split("\t")
    peak[f[1]] = max(peak[f[1]], int(f[3]))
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
res["checks"]["memory_sampled"] = peak["shard"] > 0
res["ok"] = all(res["checks"].values()) and r1 == 0 and r2 == 0
json.dump(res, open(os.path.join(out, "rehearsal21.json"), "w"), indent=1)
open(os.path.join(out, "w21"), "w").write("%d\n" % res["w21"])
print(json.dumps(dict(ok=res["ok"], checks=res["checks"], cpu_h=res["cpu_h"], peak=res["peak_rss_gib"], w21=res["w21"])))
sys.exit(0 if res["ok"] else 1)
EOF
