"""Build RESULT_phase4_trackA.md from runs/main/log.jsonl (every number computed here).  Usage: python make_result.py"""
import json, os, sys, time, collections
RUN = r"C:\Users\saran\Documents\mm3x3-sweeps\phase4\trackA"; MAIN = os.path.join(RUN, "runs", "main")
recs = [json.loads(l) for l in open(os.path.join(MAIN, "log.jsonl"))]
T0 = json.load(open(os.path.join(RUN, "T0.json")))["T0"]
by = {r["name"]: r for r in recs}
# backfill encoding sizes for killed (TIMEOUT) workers from a sibling record with the same (p, spec) or by re-encoding
sys.path.insert(0, os.path.join(RUN, "code")); import symsat
cache_p = os.path.join(RUN, "runs", "encsize_cache.json"); cache = json.load(open(cache_p)) if os.path.exists(cache_p) else {}
def speckey(r): return json.dumps([r["p"], r["spec"], r.get("full", False), r.get("sb", True)], sort_keys=True)
for r in recs:
    if r.get("nvars"): cache[speckey(r)] = {"nvars": r["nvars"], "nclauses": r["nclauses"], "n_identities": r["n_identities"], "n_generators": r.get("n_generators")}
for r in recs:
    if not r.get("nvars"):
        k = speckey(r)
        if k not in cache:
            orbits = symsat.make_orbits(r["spec"]); inst = symsat.Instance(r["p"], orbits, full=r.get("full", False), sb=r.get("sb", True))
            cache[k] = {"nvars": inst.nvars, "nclauses": len(inst.C), "n_identities": len(inst.reps), "n_generators": len(orbits)}
        r.update(cache[k])
json.dump(cache, open(cache_p, "w"))
notes = json.load(open(os.path.join(RUN, "notes.json"))) if os.path.exists(os.path.join(RUN, "notes.json")) else {}
def hms(s): return f"{int(s // 3600)}h{int(s % 3600 // 60):02d}m{int(s % 60):02d}s" if s >= 3600 else f"{int(s // 60)}m{int(s % 60):02d}s"
def size(r): return f"{r.get('nvars', '?')} vars / {r.get('nclauses', '?')} clauses / {r.get('n_identities', '?')} ids"
L = []
L.append("# RESULT — Phase 4, Track A: exact symmetric SAT search for rank-22 schemes over F_3 and F_5\n")
L.append(f"Generated {time.strftime('%Y-%m-%d %H:%M', time.localtime())} from `runs/main/log.jsonl` ({len(recs)} records); campaign clock started {time.strftime('%Y-%m-%d %H:%M', time.localtime(T0))}; document written at {hms(time.time() - T0)} after start.\n")
L.append("## Method\n")
L.append(notes.get("method", ""))
# ---- gates ------------------------------------------------------------------------------------------------------
L.append("\n## Pre-registered gates (run first)\n")
L.append("| gate | instance | encoding size | verdict | wall | note |\n|---|---|---|---|---|---|")
gate_rows = [("(a) unplanted find", "01_gateA_cyclic_f2_r23_p3", "cyclic f=2 (2 cubes + 7 orbits), rank 23, p=3, unplanted"),
             ("(a') planted BILR twofix (p=3, SB on)", "00_plant_twofix_p3_sb", "all 9 generators fixed to the twofix scheme (gauge-normalised mod 3)"),
             ("(a'') planted BILR twofix (p=5, SB on)", "00_plant_twofix_p5_sb", "all 9 generators fixed to the twofix scheme mod 5"),
             ("(a''') planted BILR lad, 2 orbits freed (p=5)", "00_plant_lad_p5_sb_free2", "f=5 cubes fixed, 4 of 6 orbits fixed"),
             ("(b) planted 138", "01_gateB_mirror_c4_s3_r23_p3_plant138", "mirror class 4 (the 138's mirror), s=3, 10 pairs, rank 23, p=3; all 13 generators fixed to the 138"),
             ("(b) unplanted find", "01_gateB_mirror_c4_s3_r23_p3_unplanted", "same class, nothing fixed"),
             ("(c) soundness: flipped target bit", "01_gateC_cyclic_f2_r23_p3_flip000", "cyclic f=2 rank 23 p=3 with T(0,0,0) flipped 1->0 (an orbit of size 1), nothing planted"),
             ("(c') soundness: flipped bit, 138 planted but 2 pairs freed", "01_gateC2_mirror_plant138_free2_flip", "mirror class 4 rank 23 p=3, T(0,0,0) flipped, 11 of 13 generators fixed")]
for gname, key, desc in gate_rows:
    r = by.get(key)
    if r is None: L.append(f"| {gname} | {desc} | — | NOT RUN | — | |"); continue
    note = ""
    if r["status"] == "SAT": note = f"independent check: {r.get('brent_failures_indep')} Brent failures, {r.get('random_failures_indep')} random-matrix failures; support {r.get('support')}"
    L.append(f"| {gname} | {desc} | {size(r)} | **{r['status']}** | {hms(r['sec'])} | {note} |")
plant_s3 = [r for r in recs if r["name"].startswith("02_plant_s3")]
if plant_s3:
    L.append("\nS3 constructor check (standard algorithm, rank 27, is S3-invariant; planted and partially freed):\n")
    L.append("| instance | encoding size | verdict | wall | independent check |\n|---|---|---|---|---|")
    for r in sorted(plant_s3, key=lambda r: r["name"]):
        L.append(f"| {r['name']} | {size(r)} | {r['status']} | {hms(r['sec'])} | {str(r.get('brent_failures_indep')) + ' Brent failures' if r['status'] == 'SAT' else '—'} |")
L.append("\n" + notes.get("gates", ""))
# ---- rank 22 tables ---------------------------------------------------------------------------------------------
def is_main(r): return r["name"][:2].isdigit() and int(r["name"][:2]) >= 10 and not r.get("cube") and not r.get("planted") and not r.get("flip")
def table(cls, p, title, param_fn):
    rows = sorted([r for r in recs if is_main(r) and r["spec"]["class"] == cls and r["p"] == p], key=lambda r: (param_fn(r["spec"]), r["name"]))
    L.append(f"\n### {title}\n")
    if not rows: L.append("_No instance of this family was run within the budget._"); return rows
    L.append("| p | parameters | generators | encoding size | verdict | wall | cubes UNSAT / TIMEOUT / total |\n|---|---|---|---|---|---|---|")
    for r in rows:
        cubes = [c for c in recs if c.get("cube") and c["name"].startswith(r["name"] + "_cube")]
        up = {c["cube"]["pattern"] for c in cubes if c["status"] == "UNSAT"}; tp = {c["cube"]["pattern"] for c in cubes if c["status"] == "TIMEOUT"} - up; cs = sum(1 for c in cubes if c["status"] == "SAT")
        cubetxt = f"{len(up)} / {len(tp)} / 511" + (f" (+{cs} SAT)" if cs else "") if cubes else "—"
        verdict = r["status"]
        if verdict == "SAT": verdict += f" (indep. check: {r.get('brent_failures_indep')} failures; support {r.get('support')})"
        tag = " (re-run, 30 min)" if "rerun30" in r["name"] else " (re-run, glucose4)" if "glucose4" in r["name"] else ""
        L.append(f"| {r['p']} | {param_fn(r['spec'])}{tag} | {r.get('n_generators', '?')} | {size(r)} | **{verdict}** | {hms(r['sec'])} | {cubetxt} |")
    return rows
L.append("\n## Rank-22 instances\n")
L.append(notes.get("rank22_intro", ""))
cycf = lambda s: f"f={s['f']:2d} cubes, m={s['m']} orbits"
cyc = table("cyclic", 3, "(i) Z3-cyclic, p = 3", cycf) + table("cyclic", 5, "(i) Z3-cyclic, p = 5", cycf)
CLS = {0: "class 0 (size 9, roles fixed, 15 fixed coordinates)", 1: "class 1 (size 18, transpose-type, 3 fixed coordinates)", 2: "class 2 (size 27, roles fixed, 7 fixed coordinates)", 3: "class 3 (size 27, roles fixed, 3 fixed coordinates)", 4: "class 4 (size 54, transpose-type, 3 fixed coordinates; the 138's mirror)"}
mirf = lambda s: f"{CLS[s['cls']]}, s={s['s']} self-mapped, {s['pairs']} pairs"
mir = table("mirror", 3, "(ii) scaled-mirror involution, p = 3", mirf) + table("mirror", 5, "(ii) scaled-mirror involution, p = 5", mirf)
s3f = lambda s: f"(n1,n2,n3,n6)=({s['n1']:2d},{s['n2']:2d},{s['n3']},{s['n6']}), f={s['n1']+2*s['n2']:2d}, tau-class {s['tau']}"
s3 = table("s3", 3, "(iii) S3 orbit types, p = 3", s3f) + table("s3", 5, "(iii) S3 orbit types, p = 5", s3f)
# ---- counts -----------------------------------------------------------------------------------------------------
main = [r for r in recs if is_main(r)]
cubes = [r for r in recs if r.get("cube")]
cnt = collections.Counter(r["status"] for r in main)
L.append("\n## Counts\n")
L.append(f"- Rank-22 plain instance runs: {len(main)} ({len({json.dumps([r['p'], r['spec']], sort_keys=True) for r in main})} distinct (p, class parameters); the difference is re-runs of one instance) — " + ", ".join(f"{k}: {v}" for k, v in sorted(cnt.items())) + ".")
dec = {json.dumps([r['p'], r['spec']], sort_keys=True) for r in main if r['status'] == 'UNSAT'}
L.append(f"- Distinct (p, class parameters) decided UNSAT: {len(dec)}; distinct left TIMEOUT (open): {len({json.dumps([r['p'], r['spec']], sort_keys=True) for r in main}) - len(dec)}.")
L.append(f"- Cube-and-conquer cubes run: {len(cubes)} — " + (", ".join(f"{k}: {v}" for k, v in sorted(collections.Counter(r['status'] for r in cubes).items())) if cubes else "none") + ".")
tot = sum(r.get("sec", 0) for r in recs)
L.append(f"- Total solver wall time over all {len(recs)} records: {tot / 3600:.2f} worker-hours (each worker is one CPU core; up to 3 concurrent).")
L.append(f"- Planned instance families: cyclic 16 (8 f-values x 2 primes), mirror 50 (5 classes x 5 s-values x 2 primes), S3 400 (100 orbit types x 2 compatible-involution classes x 2 primes); not run within the budget are listed under deviations.")

# ---- theorem list (computed) --------------------------------------------------------------------------------------
L.append("\n## What the UNSAT verdicts prove (computed from the log)\n")
uns = [r for r in main if r["status"] == "UNSAT"]
def describe(r):
    s = r["spec"]
    if s["class"] == "cyclic": return f"Z3-cyclic with f = {s['f']} fixed products ({s['m']} orbits)"
    if s["class"] == "mirror": return f"involution class {s['cls']}, s = {s['s']} self-mapped products"
    return f"S3 (tau-class {s['tau']}), orbit type (n1,n2,n3,n6) = ({s['n1']},{s['n2']},{s['n3']},{s['n6']})"
for p in (3, 5):
    rows = sorted([r for r in uns if r["p"] == p], key=lambda r: r["name"])
    L.append(f"**p = {p}: {len(rows)} UNSAT instances.** Each is the statement: no rank-22 bilinear scheme for 3x3 matrix multiplication over F_{p} is invariant under the stated symmetry group with the stated orbit structure.")
    for r in rows: L.append(f"- {describe(r)} — UNSAT in {hms(r['sec'])}" + (f"; cube-and-conquer" if r.get('cube') else ""))
# cube-and-conquer completions: an instance is UNSAT by cubes only if all 511 cubes are UNSAT
for r in main:
    cubes = [c for c in recs if c.get("cube") and c["name"].startswith(r["name"] + "_cube")]
    if cubes:
        pats = {c["cube"]["pattern"] for c in cubes if c["status"] == "UNSAT"}
        allp = {c["cube"]["pattern"] for c in cubes}; tpats = {c["cube"]["pattern"] for c in cubes if c["status"] == "TIMEOUT"} - pats
        L.append(f"- cube-and-conquer on {describe(r)} (p = {r['p']}): {len(pats)} of 511 cubes UNSAT, {len(tpats)} cubes still TIMEOUT (after re-runs), {511 - len(allp)} not run, {len(cubes)} cube runs in total; verdict by cubes: **{'UNSAT (complete)' if len(pats) == 511 else 'OPEN (incomplete)'}**; mean cube time {sum(c['sec'] for c in cubes)/len(cubes):.1f} s, max {max(c['sec'] for c in cubes):.0f} s.")
# implied S3 exclusions: an S3 type with n1+2n2 = f is implied by cyclic f UNSAT at the same p
cyc_unsat = {(r["p"], r["spec"]["f"]) for r in uns if r["spec"]["class"] == "cyclic"}
L.append("\nImplied: every S3-symmetric scheme is Z3-cyclic with f = n1 + 2 n2 fixed products, so the cyclic UNSATs above exclude all S3 orbit types with n1 + 2 n2 in " + str(sorted({f for p_, f in cyc_unsat if p_ == 3})) + " at p = 3 and in " + str(sorted({f for p_, f in cyc_unsat if p_ == 5})) + " at p = 5 without running them.")

L.append("\n" + notes.get("reading", ""))
open(os.path.join(RUN, "RESULT_phase4_trackA.md"), "w", encoding="utf-8").write("\n".join(L))
print("written", len(L), "lines;", len(recs), "records")
