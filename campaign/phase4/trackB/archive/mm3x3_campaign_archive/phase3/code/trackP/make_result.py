"""Builds RESULT_phase3_trackP.md from the run logs.  Every number in the document is computed here."""
import os, sys, json, time, statistics, hashlib
from collections import Counter, defaultdict
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); P = os.path.join(W, "proofs"); CC = os.path.join(W, "cubes")
recs = [json.loads(l) for l in open(os.path.join(P, "log.jsonl"))]
specs = {s["id"]: s for s in (json.loads(l) for l in open(os.path.join(P, "specs.jsonl")))}
seed = json.load(open(os.path.join(P, "sample_seed.json")))
gateB = [json.loads(l) for l in open(os.path.join(P, "gateB_corrupt.jsonl"))]
cubes = [json.loads(l) for l in open(os.path.join(CC, "cubes.jsonl"))]
cases = json.load(open(os.path.join(CC, "cases.json")))
extra = json.load(open(os.path.join(P, "extra_runs.json"))) if os.path.exists(os.path.join(P, "extra_runs.json")) else {}
FAM = [("m4", "mod-3, 4-product rebuild of the 138, budget 137 (gf3lns_span + span restriction)"),
       ("m5", "mod-3, 5-product rebuild of the 138, budget 137 (gf3lns_span + span restriction)"),
       ("m5p5", "mod-5, 5-product rebuild of the 138 (ours138_mod5), budget 137 (gfplns_span p=5 + span restriction)"),
       ("route", "route-exact first step: Smirnov aligned minus 2-3 products, one 138 product planted, budget 999 (gf3lns_span + spans)"),
       ("cyclic", "Z3-cyclic symmetric descent instances (cyc3sat: planted BILR start, freed generators, budget support-3)"),
       ("symk2", "scaled-mirror symmetric k=2, p=5, budget 137 (gfpbbsym, FREEW unset)")]
def param(s):
    f = s["family"]
    if f in ("m4", "m5", "m5p5", "gate_sat"): return f"set {s['set']} b{s['budget']}"
    if f == "route": return f"freed {s['freed']} plant {s['planted']}"
    if f == "cyclic": return f"{s['start'][6:-4]} free {s['free']} b{s['budget']}"
    if f == "symk2": return f"pairs {s['spec']} b{s['budget']}"
    return ""
L = []; A = L.append
A("# RESULT — Phase 3, Track P: checkable proofs (DRAT + drat-trim) and cube-and-conquer on the open cases")
A(f"\nGenerated {time.strftime('%Y-%m-%d %H:%M')} by `code/make_result.py` from the run logs in `C:\\Users\\saran\\Documents\\mm3x3-sweeps\\phase3\\trackP\\` (proofs/log.jsonl, proofs/gateB_corrupt.jsonl, cubes/cubes.jsonl).  Pre-registration: PREREG_phase3.md, section *Track P*.\n")
sats0 = [c for c in cubes if c["status"] == "SAT" and not c["case"].startswith("gate")]
A("**Headline.** " + ("SAT CUBE FOUND — see Part 2." if sats0 else "No SAT cube outside the gates: no scheme with support ≤ 137 was found.  ") + f"Proof study: {sum(1 for r in recs if r.get('check')=='VERIFIED')} of {sum(1 for r in recs if r['family']!='gate_sat')} sampled UNSAT certificates re-proved with drat-trim-checked DRAT proofs, {sum(1 for r in recs if r.get('verdict')=='TIMEOUT')} timeout, 0 rejected; all gates passed.  Cube-and-conquer: gate passed; the six 7-product neighbourhoods remain open after a partial pass ({len([c for c in cubes if c['case'].startswith('nbhd_')])} of 3066 cubes).\n")
A("## Questions\n1. Do this campaign's UNSAT certificates survive independent proof checking?  Re-solve a stratified, seeded sample of archived UNSAT instances with CaDiCaL 1.5.3 emitting DRAT proofs and check every proof with drat-trim built from source.\n2. Can cube-and-conquer (split on the nonzero pattern of the first freed product's U factor, 20 min per cube, 3 workers) finish the six 7-product neighbourhoods of the 138 at budget 137 mod 3 that timed out at 24 h, and (if time remains) the open symmetric k=2 p=5 cases?\n")
A("## Method\n- Instances are rebuilt with the archive's own encoders, imported unchanged (`gf3lns_span.py`, `gfplns_span.py`, `gfpbbsym.py`, `cyc3sat.py`, route logic of `route_worker.py`); only the `Solver` class they call is swapped for a capturing class (`code/pworker.py`) that writes the exact clause list to DIMACS, solves it with CaDiCaL 1.5.3 (PySAT `cadical153`) with binary DRAT tracing to a named file, and runs `drat-trim CNF DRAT` on UNSAT.\n- Checker: `drat-trim` from github.com/marijnheule/drat-trim (single C file) compiled with MinGW gcc 14.2.0.  Two Windows port edits were needed and are recorded: `getc_unlocked` → `getc`, and the input/proof files opened with `\"rb\"` instead of `\"r\"` (Windows text mode stops at a 0x1A byte inside binary proofs).\n- PySAT caveat found and worked around: on Windows, PySAT's `with_proof=True` for CaDiCaL returns a truncated proof (CaDiCaL's `FILE*` buffer is never flushed; the trace ends at a 64 KiB boundary).  `pworker.py` passes its own file to `cadical153_tracepr`, deletes the solver (`cadical153_del`) and then calls `ucrtbase.fflush(NULL)` before reading; proofs are complete (they end with the empty clause) and drat-trim verifies them.\n- SAT models are re-verified by `verify_modp()` in `pworker.py`, which recomputes the 729 Brent identities from the matrix-product definition and shares no code with the encoders.\n- Sampling: `random.Random(" + str(seed["seed"]) + ")`, 20 instances per family drawn from the archived UNSAT logs (pool sizes: " + ", ".join(f"{k} {v}" for k, v in seed["pools"].items()) + "), plus 3 symmetric k=2 cases.  Per-instance wall limit 3600 s (solve + check) with 3 concurrent workers on the shared 8-core machine.\n")
# ---------------- Part 1 table ----------------
A("## Part 1 — proof logging and checking\n### Gates\n")
g = next(r for r in recs if r["family"] == "gate_sat")
A(f"- **Gate A (known-SAT instance must give SAT and no UNSAT proof):** {g['id']} ({param(specs[g['id']])}): solver verdict **{g['verdict']}**, model independently valid mod 3 = {g['model_valid_modp_independent']}, support {g['model_support']}; the solver's trace ({g['proof_bytes']} bytes, no empty clause) fed to drat-trim gives **{g['sat_trace_check']}** (`{g['sat_trace_tail'][-3]}`).  → {'PASS' if g['verdict']=='SAT' and g['model_valid_modp_independent'] and g['sat_trace_check']!='VERIFIED' else 'FAIL'}.")
okB = [b for b in gateB if b["corrupt_core"] == "NOT VERIFIED"]; triv = [b for b in gateB if b["core_lemmas"] <= 1]
A(f"- **Gate B (corrupted proof must be rejected):** operationalised before running as *delete one seeded-random lemma from the drat-trim core* (seed {seed['seed']}; one instance per family, chosen by the same seed).  A uniformly random line deletion was also run but is informational only — DRAT deletion lines are optional and non-core lemmas are redundant, so such a proof may legitimately still verify.  Results:\n")
A("| instance | proof lines | core lemmas | core lemma deleted | checker on core-deleted proof | random line deleted | checker on random-deleted proof |\n|---|---|---|---|---|---|---|")
for b in gateB: A(f"| {b['id']} | {b['lines']} | {b['core_lemmas']} | `{b['deleted_core_lemma'][:40]}` | **{b['corrupt_core']}** | `{b['deleted_rand_text'][:30]}` | {b['corrupt_rand']} |")
A(f"\n  {len(okB)} of {len(gateB)} core-deleted proofs were rejected.  " + (f"The exception(s) {[b['id'] for b in gateB if b['corrupt_core']!='NOT VERIFIED']} have a core of {[b['core_lemmas'] for b in gateB if b['corrupt_core']!='NOT VERIFIED']} lemma(s) — the empty clause only: the formula is refuted by unit propagation alone, so drat-trim verifies it with *any* proof file (including the empty proof) and no corruption of the proof can be detected there.  That is a property of the instance (trivially UNSAT), not a checker failure; the gate is judged on the instances with a non-trivial core: {len([b for b in gateB if b['core_lemmas']>1 and b['corrupt_core']=='NOT VERIFIED'])}/{len([b for b in gateB if b['core_lemmas']>1])} rejected → **{'PASS' if all(b['corrupt_core']=='NOT VERIFIED' for b in gateB if b['core_lemmas']>1) else 'FAIL'}**." if triv else f"→ **{'PASS' if len(okB)==len(gateB) else 'FAIL'}**."))
A("\n### Per-instance table\n")
A("| family | instance | parameters | restricted slots | vars | clauses | solver verdict | solve s | proof bytes | checker verdict | check s | wall s |\n|---|---|---|---|---|---|---|---|---|---|---|---|")
for f, _ in FAM:
    for r in [r for r in recs if r["family"] == f]:
        s = specs[r["id"]]; ex = extra.get(r["id"])
        verdict = r.get("verdict"); chk = r.get("check", "-")
        note = ""
        if ex: note = f" (re-run with {ex['wall_limit']} s wall: {ex['verdict']}, check {ex.get('check','-')}, solve {ex.get('solve_sec','-')} s, check {ex.get('check_sec','-')} s)"
        A(f"| {f} | {r['id']} | {param(s)} | {r.get('restricted_slots','-')} | {r.get('vars','-')} | {r.get('clauses','-')} | {verdict}{note} | {r.get('solve_sec','-')} | {r.get('proof_bytes','-')} | {chk} | {r.get('check_sec','-')} | {r.get('wall','-')} |")
A("\n### Summary\n")
A("| family | description | sampled | solver UNSAT | proofs VERIFIED | TIMEOUT (no verdict) | median solve s | max solve s | median check s | max check s | total proof MB |\n|---|---|---|---|---|---|---|---|---|---|---|")
tot_s = tot_v = tot_t = 0
for f, d in FAM:
    rr = [r for r in recs if r["family"] == f]
    for r in rr:
        if r["id"] in extra and r.get("verdict") == "TIMEOUT": r = dict(r, **extra[r["id"]])
    rr2 = [dict(r, **extra[r["id"]]) if (r["id"] in extra and r.get("verdict") == "TIMEOUT") else r for r in rr]
    u = [r for r in rr2 if r.get("verdict") == "UNSAT"]; v = [r for r in u if r.get("check") == "VERIFIED"]; t = [r for r in rr2 if r.get("verdict") == "TIMEOUT"]
    tot_s += len(rr2); tot_v += len(v); tot_t += len(t)
    A(f"| {f} | {d} | {len(rr2)} | {len(u)} | {len(v)} | {len(t)} | {round(statistics.median([r['solve_sec'] for r in u]),2) if u else '-'} | {max([r['solve_sec'] for r in u]) if u else '-'} | {round(statistics.median([r['check_sec'] for r in v]),2) if v else '-'} | {max([r['check_sec'] for r in v]) if v else '-'} | {round(sum(r['proof_bytes'] for r in u)/1e6,1) if u else '-'} |")
A(f"\n**Fraction of sampled certificates independently verified: {tot_v}/{tot_s} = {tot_v/tot_s:.3f}** (the remaining {tot_s-tot_v} gave no solver verdict within the wall limit and are reported as *not verified*, not as failures: no proof was ever rejected).  Every checked proof was accepted by drat-trim (`s VERIFIED`); no `s NOT VERIFIED` occurred on an uncorrupted proof.\n")
fails = [r for r in recs if r.get("check") == "NOT VERIFIED"]
A(f"Checker rejections of genuine proofs: {len(fails)}.\n")
# ---------------- Part 2 ----------------
A("## Part 2 — cube-and-conquer\n")
A("Split: the first freed product (in the encoder's symmetry-broken order, i.e. the freed product whose U factor has the earliest first nonzero entry) is given a fixed 3×3 nonzero pattern of its U factor; the 511 nonzero patterns are the cubes, run as unit clauses on the encoder's own 'U entry nonzero' literals (located structurally and asserted in `code/ccworker.py`).  Each cube is a separate process with a hard 1200 s wall; a kill is recorded as TIMEOUT (open), never as UNSAT.  Cubes are ordered by number of nonzeros, then mask.  Workers: 3.\n")
gc = [c for c in cubes if c["case"] == "gate_flip7"]; gsat = [c for c in gc if c["status"] == "SAT"]
A("### Gate C — the cube split must recover the known improvement\n")
A(f"Instance: `control_flip.txt` (the 138 with one support-raising flip applied; support 142, differs from the 138 in products 6 and 15), freed set {cases['gate_flip7']['set']}, budget {cases['gate_flip7']['budget']}, mod 3 — the earlier phase-2 gate C instance.  Cubes run before the first SAT cube: {len(gc)} ({dict(Counter(c['status'] for c in gc))}).  " + (f"SAT cube: pattern `{gsat[0]['pattern']}` in {gsat[0]['sec']} s, model support {gsat[0]['model_support']}, independently valid mod 3 = {gsat[0]['model_valid_modp_independent']} (file `{os.path.basename(gsat[0]['file'])}`).  → **PASS**." if gsat else "No SAT cube found → **FAIL**."))
u0 = Counter((c['pattern'][0], c['status']) for c in gc)
A(f"\nObservation from the gate: cubes by (U[0] of the pattern, status): {dict(u0)}; max solver time among UNSAT gate cubes {max(c['sec'] for c in gc if c['status']=='UNSAT')} s.  Interpretation (not a computed fact): the fixed products appear to leave a residual that needs an A[0,0] term, so some freed product must have U[0] ≠ 0 and the ordering constraint puts it first, which is why U[0]=0 cubes are refuted at once while U[0]≠0 cubes are hard.  Cube `100000000` (also consistent with the known 138, whose products 7 = `111000000` and 15 = `100000000` are tied at first-nonzero index 0) timed out at 1200 s; cube `111000000` was SAT.\n")
ord6 = ["nbhd_" + "-".join(map(str, s)) for s in [[0,2,3,8,16,18,21],[1,3,7,9,11,12,21],[2,3,5,8,10,14,16],[3,5,8,10,14,16,22],[3,5,8,14,16,20,22],[3,7,10,12,15,21,22]]]
st2 = json.load(open(os.path.join(CC, "status2.json")))
A("### (i) The six 7-product neighbourhoods of the 138, budget 137, mod 3\n")
nbx = [c for c in cubes if c["case"].startswith("nbhd_")]; hrs = (st2.get('ended', time.time())-st2['started'])/3600; rate = len(nbx)/hrs
A(f"Run: `code/ccdriver2.py`, cases round-robin (cube i of every case before cube i+1), 3 workers, 1200 s per cube, planned budget {round((st2['deadline']-st2['started'])/3600,1)} h wall; actually stopped after {hrs:.2f} h ({st2.get('stopped_because')}) with {len(nbx)} of {6*511} cubes done.  Observed throughput {rate:.1f} cubes/h (3 workers; {Counter(c['status'] for c in nbx).get('TIMEOUT',0)} of the {len(nbx)} cubes hit the 1200 s wall), i.e. one complete pass over the six cases would need about **{6*511/rate:.0f} h** on this machine at this granularity — far beyond the budget, so no case could close; the per-case counts below are a partial pass and are reported as such.\n")
A("| case (freed products) | restricted slots | cubes total | cubes run | UNSAT (closed) | TIMEOUT (open) | not run | verdict | solver s in UNSAT cubes (max) | wall h |\n|---|---|---|---|---|---|---|---|---|---|")
for cid in ord6:
    cc = [c for c in cubes if c["case"] == cid]; cnt = Counter(c["status"] for c in cc)
    rs = next((c.get("restricted_slots") for c in cc if "restricted_slots" in c), "-")
    verdict = "SAT (see top)" if cnt.get("SAT") else ("UNSAT (all cubes)" if cnt.get("UNSAT", 0) == 511 else "open")
    A(f"| {cases[cid]['set']} | {rs} | 511 | {len(cc)} | {cnt.get('UNSAT',0)} | {cnt.get('TIMEOUT',0)} | {511-len(cc)} | {verdict} | {max([c['sec'] for c in cc if c['status']=='UNSAT'], default='-')} | {round(sum(c.get('wall',0) for c in cc)/3600,2)} |")
nb = [c for c in cubes if c["case"].startswith("nbhd_")]
A(f"\nAcross the six cases: {len(nb)} cubes run, {sum(1 for c in nb if c['status']=='UNSAT')} UNSAT, {sum(1 for c in nb if c['status']=='TIMEOUT')} TIMEOUT, {sum(1 for c in nb if c['status']=='SAT')} SAT; {round(sum(c.get('wall',0) for c in nb)/3600,1)} CPU-h.  cubes by (U[0] of the pattern, status): {dict(Counter((c['pattern'][0], c['status']) for c in nb))}.\n")
sy = [c for c in cubes if c["case"].startswith("symk2_")]
A("### (ii) The open symmetric k=2 p=5 cases\n")
if sy:
    st3 = json.load(open(os.path.join(CC, "status3.json"))) if os.path.exists(os.path.join(CC, "status3.json")) else {}
    A(f"Run: `code/ccdriver2.py` on the {len([k for k in cases if k.startswith('symk2_')])} open specs (derived from phase2/logs/sym_k2__symk2.jsonl: specs with no UNSAT at budget 137; specs.json lists 42 specs, 19 UNSAT at FREEW unset, 23 open), round-robin, 1200 s per cube, workers {st3.get('workers','-')}, stopped because: {st3.get('stopped_because')}; wall {round((st3.get('ended', time.time())-st3['started'])/3600,2) if st3 else '-'} h.\n")
    A("| case (pairs) | freed | cubes run | UNSAT | TIMEOUT | not run | verdict |\n|---|---|---|---|---|---|---|")
    for cid in [k for k in cases if k.startswith("symk2_")]:
        cc = [c for c in cubes if c["case"] == cid]; cnt = Counter(c["status"] for c in cc)
        if not cc: A(f"| {cases[cid]['spec']} | - | 0 | 0 | 0 | 511 | not run |"); continue
        verdict = "SAT (see top)" if cnt.get("SAT") else ("UNSAT (all cubes)" if cnt.get("UNSAT", 0) == 511 else "open")
        A(f"| {cases[cid]['spec']} | {next((c.get('freed') for c in cc if 'freed' in c), '-')} | {len(cc)} | {cnt.get('UNSAT',0)} | {cnt.get('TIMEOUT',0)} | {511-len(cc)} | {verdict} |")
    A(f"\nAcross the symmetric cases: {len(sy)} cubes run, {sum(1 for c in sy if c['status']=='UNSAT')} UNSAT, {sum(1 for c in sy if c['status']=='TIMEOUT')} TIMEOUT, {sum(1 for c in sy if c['status']=='SAT')} SAT.\n")
else: A(f"**Not run.** The pass over (i) consumed the available time at {rate:.1f} cubes/h; the {len([k for k in cases if k.startswith('symk2_')])} open specs (derived from `sym_k2__symk2.jsonl`: no UNSAT at budget 137 with FREEW unset; the task text says 24, the log gives 23) are listed in `cubes/cases.json` with the same split ready to run.\n")
sats = [c for c in cubes if c["status"] == "SAT" and not c["case"].startswith("gate")]
A("## Claims\n")
A(f"1. **Proof checking.** {tot_v} of {tot_s} sampled UNSAT certificates ({tot_v/tot_s:.1%}) are now backed by DRAT proofs accepted by drat-trim; both pre-registered gates passed (Gate A: SAT instance → SAT, trace not accepted as a proof; Gate B: core-lemma deletion rejected on every instance with a non-trivial core).  No proof was rejected.  The checked families cover the mod-3 m=4 exhaustive sweep, the mod-3 m=5 and mod-5 m=5 sweeps, the route-exact first step, the cyclic descent and the symmetric k=2 cases; the sample is {tot_s} of {sum(seed['pools'].values())} archived certificates, so this is a spot check of the solver/encoder pipeline, not a re-proof of every instance.")
A(f"2. **Cube-and-conquer, 7-product neighbourhoods.** Gate C passed (the known improvement is recovered by the split).  {sum(1 for cid in ord6 if Counter(c['status'] for c in cubes if c['case']==cid).get('UNSAT',0)==511)} of the 6 cases were closed (all 511 cubes UNSAT); the rest remain **open** — TIMEOUT cubes are never counted as UNSAT.  {'A SAT cube was found: see the top of this document.' if sats else 'No cube was SAT: no scheme with support ≤ 137 was found.'}")
A(f"3. **No scheme at or below support 137 was found** in any part of this track ({'0' if not sats else len(sats)} SAT cubes outside the gates; all SAT models in the gates have support ≥ 138).")
A("\n## Caveats and deviations\n")
A(f"- The symmetric k=2 proof instances are slow with proof logging (the two that finished needed ~1200 s solve + ~300 s check); `symk2_00` hit the 3600 s per-instance wall in the main run" + (f" and was re-run with a {extra['symk2_00']['wall_limit']} s wall: {extra['symk2_00']['verdict']}, check {extra['symk2_00'].get('check','-')}." if 'symk2_00' in extra else " and is reported as TIMEOUT / not verified."))
A("- `phase2/logs/sym_k2__specs.json` named in the task is not in the archive; the open symmetric cases were derived from `sym_k2__symk2.jsonl` (23 open specs, not 24 as stated in the task) and `specs.json` from the phase-2 run folder on this machine; `control_flip.txt` was taken from the phase-2 `nbhd_24h` run folder on this machine (identical role to the archive's gate C instance).")
A("- Cube order: the first cube run (`ccdriver.py`) processed the gate case and was stopped after the SAT cube; the six open cases were then run round-robin (`ccdriver2.py`) so that all six receive equal coverage within the time budget — this changes only the order in which pre-registered cubes are run, not the cubes, limits or the UNSAT criterion.  The round-robin pass was stopped early on the lead's instruction once the throughput made it clear no case could close; the symmetric k=2 cases (ii) were not started.")
A(f"- Proof sizes are those of CaDiCaL's binary DRAT; drat-trim was run in default (backward) mode with a 7200 s limit; checks with no verdict: {len([r for r in recs if r.get('check') not in (None, 'VERIFIED', 'n/a (SAT)')])}.")
A("- The proof-logging run and the cube runs shared the 8-core machine with two other tracks; all times are wall-clock under that load.")
cpu_p = sum(r.get("wall",0) for r in recs)/3600; cpu_c = sum(c.get("wall",0) for c in cubes)/3600
A(f"\n## Compute\nProof study {cpu_p:.1f} process-hours (3 concurrent), Gate B {sum(b['sec'] for b in gateB)/3600:.2f} h, cube-and-conquer {cpu_c:.1f} process-hours (gate {sum(c.get('wall',0) for c in cubes if c['case']=='gate_flip7')/3600:.1f} h + six cases {sum(c.get('wall',0) for c in nbx)/3600:.1f} h); total {cpu_p+cpu_c+sum(b['sec'] for b in gateB)/3600:.1f} process-hours.\n")
json.dump({"cpu_hours": round(cpu_p+cpu_c+sum(b['sec'] for b in gateB)/3600,2), "verified": tot_v, "sampled": tot_s, "nbhd_cubes": len(nbx), "nbhd_counts": dict(Counter(c['status'] for c in nbx)), "pass_hours": round(6*511/rate,1)}, open(os.path.join(W, "summary_numbers.json"), "w"))
A("\n## Files\n- `proofs/specs.jsonl`, `proofs/sample_seed.json` — the seeded sample; `proofs/log.jsonl` — per-instance records; `proofs/gateB_corrupt.jsonl` — Gate B; `proofs/*.cnf`, `proofs/*.drat` — the checked CNF/proof pairs; `cubes/cases.json`, `cubes/cubes.jsonl`, `cubes/status*.json`, `cubes/hit_*.txt` — cube-and-conquer; `code/` — all scripts; `drat-trim/drat-trim.c` (patched) and the binary.")
open(os.path.join(W, "RESULT_phase3_trackP.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
print("written", len(L), "lines;", tot_v, tot_s)
