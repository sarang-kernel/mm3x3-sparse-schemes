import json, os, time, glob
BASE = r"C:\Users\saran\Documents\mm3x3-sweeps\phase5\S3_continuous_bounds"
rows = [json.loads(l) for l in open(os.path.join(BASE, "scoreboard_S3.jsonl")) if l.strip()]
rows.sort(key=lambda r: int(r["method"].split()[0]))
t0 = json.load(open(os.path.join(BASE, "t0.json")))["t0"]
total_pts = sum(r["points"] for r in rows)
cpu_s = sum(r["seconds"] for r in rows if r["decision"].startswith("RUN"))
# CPU-hours of solver processes: every run was a single-threaded process (OMP_NUM_THREADS=1), so wall ~ CPU
extra = json.load(open(os.path.join(BASE, "extra_runs.json"))) if os.path.exists(os.path.join(BASE, "extra_runs.json")) else {}
cpu_h = extra.get("solver_seconds_from_logs", cpu_s) / 3600 + 0.02  # + analysis scripts
an = json.load(open(os.path.join(BASE, "analysis_87_117.json")))
cz = json.load(open(os.path.join(BASE, "charzero_116.json")))
L = []
L.append("# RESULT phase 5, slice S3 - continuous optimisation, numerical algebraic geometry, lower bounds\n")
L.append(f"Generated {time.strftime('%Y-%m-%d %H:%M')} ; slice started {time.strftime('%Y-%m-%d %H:%M', time.localtime(t0))} ; elapsed {(time.time()-t0)/3600:.1f} h.  "
         f"Scoring per PREREG_phase5.md (138 in orbit = 1, inequivalent 138 = 2, 137 = 10, rank 22 = 100; exact rational scheme passing my independent verifier, reached from allowed starts only).\n")
L.append(f"**Total points: {total_pts}.  Methods logged: {len(rows)}/24.  Solver CPU-time: {cpu_h:.1f} CPU-h (all single-threaded detached processes, <= 2 concurrent).**\n")
L.append("## Table\n")
L.append("| # | method | decision | gate | budget | best result | points |")
L.append("|---|---|---|---|---|---|---|")
for r in rows:
    num, name = r["method"].split(" ", 1)
    L.append(f"| {num} | {name} | {r['decision']} | {r['gate'][:160]} | {r['budget']} | {r['best_result'][:400]} | {r['points']} |")
L.append("\n## Notes per method\n")
for r in rows:
    L.append(f"- **{r['method']}** - {r['notes']}")
L.append("\n## Honest reading\n")
L.append("""1. **Zero points.** No method in this slice produced an exact rational rank-23 scheme with support <= 138 or any rank-22 scheme. Nothing was found that even numerically approaches a finite point with support <= 138 from an allowed start.
2. **Why the continuous methods fail here (measured, not assumed).** Method 87 shows that every one of 47 verified rank-23 schemes (Laderman, Smirnov, laneA 139, 6 BILR cyclic, 30 HKS, and the 138 for analysis only) lies on a positive-dimensional family even *inside its own zero pattern* (first-order support-preserving dimension 6-13 beyond the 46 gauge directions; full first-order family 30-48). Any least-squares/Riemannian/deflated/IRLS/group-lasso descent therefore converges to generic irrational points of these families (every converged run in 17, 82, 84, 85, 91: support 621 or 579-621 after polishing; no rational lift). Rounding-based methods (83, 25) never regain feasibility on the dyadic grid. The lift step (22, continued fractions + LLL) is correct (gate passes on a gauge-scrambled 138) but has nothing rational to lift.
3. **Coordinate vanishing on the exact variety (24/24b) is the one method with a real mechanism**, and its outcome is informative: on Smirnov's 139 (131/139 coordinates tested) and laneA's 139 (113/139 so far), the coordinates that can be driven toward zero inside the solution family do so only as the family runs off to infinity (|x_c| -> 1e-9 while max|x| -> 30; residual stalls at ~1e-9); 8 Smirnov coordinates are bounded away from 0 to first order. This is the continuous analogue of border rank and matches phase 2's finding for the 138 -> 137. No finite 138 is reachable this way from either 139.
4. **Pattern extension (24c):** freeing one off-support coordinate of Smirnov's or laneA's 139 never produces a continuous deformation with that coordinate nonzero (364 coordinates tested, |x_f| < 1e-6 after every restoring solve): the one-flip neighbours of the 139s are discrete, not reachable along the exact variety.
5. **Lower-bound side (116/46, exact):** the 18 track-R m=4 survivors are all refuted over every field of characteristic 0 by an exact slice-pencil (simultaneous diagonalisability) certificate: no rank-22 scheme over Q or C shares 19 products with the 138, C01_144, flipgraph143, or the BILR cyclic schemes addtlthree/twofix/zfzt. This upgrades track R's mod-3/5/7 statements to characteristic 0 for m = 4, as the pool entry asked, but it is a negative result worth 0 points. 117: the 138 is not first-order isolated within its support (7 pattern-preserving directions), so rigidity needs a second-order argument.
6. **Rank-22 attempts:** Z3-symmetric reduced Newton (91) with 1+7x3 and 4+6x3 product structures: 0/193 restarts converge (min residual 1.6e-3) while the same solver converges 15% of the time at rank 23 - a (weak, numerical) sign that no Z3-cyclic rank-22 scheme exists. Rank-20 border fits (89) never approached the border regime, so 21/88 could not be run.
7. **Deviations:** the machine was shared with four other slices (7-8 busy cores throughout), so a 621x621 LM iteration cost 0.15-0.45 s and random-start LM (22, 17, 84) got far fewer effective restarts than planned (36, 16, 8); 86 was run only from Laderman because the path construction is ill-posed (recorded); 24 was implemented as a Metropolis random walk + deterministic projected descent on the exact variety rather than Hamiltonian dynamics; 24b covered 131/139 Smirnov and 113+/139 laneA coordinates, not all; 18/20/21/45/88/90 NOT-RUNNABLE for the concrete reasons in the table. The verifier (s3common.verify_exact) is independent of the campaign code: 729 Brent identities from the matrix-product definition plus 200 random integer matrix pairs, exact Fractions.
""")
L.append("\n## Appendix A - tangent-space dimensions (method 87/117)\n")
L.append("| scheme | support | first-order full family dim (nullity-46) | support-preserving family dim (gauge removed) |")
L.append("|---|---|---|---|")
for k, v in an.items():
    if k.startswith("_"): continue
    L.append(f"| {k} | {v['support']} | {v['full_family_dim']} | {v['pattern_family_dim']} |")
L.append("\n## Appendix B - char-0 certificates for the 18 m=4 survivors (method 116/46)\n")
L.append("| scheme | removed products | flattening ranks | concise dims | verdict |")
L.append("|---|---|---|---|---|")
for k, v in cz.items():
    if k.startswith("_"): continue
    L.append(f"| {v['scheme']} | {v['subset']} | {v['flattening_ranks']} | {v.get('concise_dims')} | {v['verdict'][:90]} |")
L.append("\n## Files\n- scoreboard_S3.jsonl (one line per method), results_S3.json\n- s3common.py (independent verifier, I/O), numcore.py (structured LM, support-restricted LM, family tangent, CF+LLL lift), methods.py (all runnable methods), analysis_87_117.py, charzero_116.py, krawczyk_23.py, build_result.py\n- runs/*.jsonl per-run logs; analysis_87_117.json; charzero_116.json; krawczyk_laderman.json\n")
open(os.path.join(BASE, "RESULT_phase5_S3.md"), "w", encoding="utf-8").write("\n".join(L))
print("written", total_pts, round(cpu_h, 2), len(rows))
