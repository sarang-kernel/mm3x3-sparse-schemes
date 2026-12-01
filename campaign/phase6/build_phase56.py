
# Build phase 5 + phase 6 documentation into the archive working tree, regenerate manifest, cut the tgz.
# Runs inside the python kernel (host available). All numbers computed here from files.
import os, re, json, glob, time, hashlib, tarfile, shutil
from collections import Counter
import numpy as np
import matplotlib; import matplotlib.pyplot as plt
T=np.zeros((9,9,9),int)
for x in range(3):
    for y in range(3):
        for z in range(3): T[3*x+y,3*y+z,3*z+x]=1
root=r"C:\Users\saran\Documents\mm3x3-sweeps\archive_work\mm3x3_campaign_archive"
P5=r"C:\Users\saran\Documents\mm3x3-sweeps\phase5"; P6=r"C:\Users\saran\Documents\mm3x3-sweeps\phase6"
census=os.path.join(P6,'census'); runs=os.path.join(P6,'runs')
# ---------- phase 5 numbers ----------
SBm=[json.loads(l) for l in open(host.artifact_path('08265d56-a8c1-46cf-9c5b-7afa88b1df67'),encoding='utf-8') if l.strip()]
shutil.copy(host.artifact_path('08265d56-a8c1-46cf-9c5b-7afa88b1df67'),os.path.join(P5,'scoreboard_phase5_master.jsonl'))
R5=open(os.path.join(P5,'RESULT_phase5.md'),encoding='utf-8').read()
tab=re.search(r'\| \*\*total\*\* \| \*\*(\d+)\*\* \| \*\*(\d+)\*\* \| \*\*(\d+)\*\* \| \*\*(\d+)\*\* \| \*\*(\d+)\*\* \| \*\*≈(\d+)\*\* \|',R5)
n5tot,n5run,n5nr,n5lead,n5pts,cpu5=map(int,tab.groups())
assert len(SBm)==n5tot, (len(SBm),n5tot)
pts5=sum(int(r.get('points') or 0) for r in SBm); assert pts5==0
UNT=open(os.path.join(P5,'UNTRIED_methods.md'),encoding='utf-8').read(); n_untried=len([l for l in UNT.splitlines() if re.match(r'\| ?\d+ ',l)])
W100=open(host.artifact_path('b9a7502f-fd4a-4c50-87c5-77303b431150'),encoding='utf-8').read(); n_100=len([l for l in W100.splitlines() if re.match(r'\| ?\d+ ',l)])
smirnov_comp=re.search(r"Smirnov's component has ([\d,]+) states \(([\d,]+) edges\)",R5); s_states,s_edges=smirnov_comp.groups()
c138=re.search(r"the 138's component has ([\d,]+) states",R5).group(1)
# ---------- phase 6: barrier ladder ----------
bar=[]
for fn in sorted(glob.glob(os.path.join(runs,'exc_smirnov_cap*_d*.out'))):
    txt=open(fn).read(); L=[l for l in txt.splitlines() if l.startswith('caps')]
    m=re.search(r'cap(\d+)_(\d+)_d(\d)',fn); cap,cap24,d=map(int,m.groups())
    if L:
        g=re.search(r'states (\d+), edges (\d+), excursions tested (\d+) returned (\d+), over-cap (\d+), rank hits (\d+), support hits \(<=138\) (\d+), min support (\d+), max shared with target (\d+), time (\d+)s',L[-1])
        bar.append(dict(cap=cap,cap24=cap24,depth=d,status='CLOSED',states=int(g.group(1)),edges=int(g.group(2)),exc=int(g.group(3)),ret=int(g.group(4)),rank_hits=int(g.group(6)),sup_hits=int(g.group(7)),minsup=int(g.group(8)),shared=int(g.group(9)),sec=int(g.group(10))))
    else:
        prog=[l for l in txt.splitlines() if 'home visited' in l]
        g=re.search(r'\[(\d+)s\] home visited (\d+) frontier (\d+) excursions tested (\d+) returned (\d+) minsup (\d+) maxshared (\d+)',prog[-1]) if prog else None
        bar.append(dict(cap=cap,cap24=cap24,depth=d,status='RUNNING' if g else 'NO OUTPUT',states=int(g.group(2)) if g else None,frontier=int(g.group(3)) if g else None,exc=int(g.group(4)) if g else None,ret=int(g.group(5)) if g else None,minsup=int(g.group(6)) if g else None,shared=int(g.group(7)) if g else None,sec=int(g.group(1)) if g else 0,rank_hits=0,sup_hits=0))
bar.sort(key=lambda r:(r['cap'],r['depth']))
closed=[r for r in bar if r['status']=='CLOSED']
assert all(r['rank_hits']==0 and r['sup_hits']==0 and r['shared']==0 for r in closed)
cpu_bar=sum(r['sec'] for r in bar)/3600
# ---------- phase 6: basin census ----------
jobs=json.load(open(os.path.join(census,'jobs.json'))); n_jobs=len(jobs)
CZ=[json.loads(l) for f in sorted(glob.glob(os.path.join(census,'census_*.jsonl'))) for l in open(f) if l.strip()]
CZ={r['name']:r for r in CZ}; CZ=list(CZ.values())
n_done=len(CZ); st=Counter(r['status'] for r in CZ)
closedC=[r for r in CZ if r['status']=='CLOSED']
cpu_cen=sum(r.get('sec',0) for r in CZ)/3600
floors=Counter(r['min_support'] for r in CZ)
rank_hits_total=sum((r.get('rank_hits') or 0) for r in CZ)
shared_max=max((r.get('max_shared_138') or 0) for r in CZ if r['name']!='ours138_mod3') if CZ else 0
low=[r for r in CZ if r['min_support']<=139 and r['name']!='ours138_mod3']
below139=[r for r in CZ if r['min_support']<=138 and r['name']!='ours138_mod3']
improved=[r for r in CZ if r['min_support']<r['start_support']]
sizes=[r['size'] for r in CZ if r.get('size')]
# Smirnov's component sizes by cap (from the barrier ladder and S2) for basin identification
smir_sizes={142:39,143:81,145:282,147:769,150:2563,153:6231,155:9733}
in_smirnov=[r for r in CZ if r.get('size') in smir_sizes.values() and smir_sizes.get(r['cap'])==r.get('size')]
imag=open(os.path.join(P6,'IMAGINATION_catalogue.md'),encoding='utf-8').read()
summary=json.load(open(os.path.join(P6,'equiv139_summary.json')))
r4=json.load(open(os.path.join(P6,'rebuild4','summary.json')))
symsum=json.load(open(os.path.join(P6,'sym_irreducible','summary.json')))
zr=json.load(open(os.path.join(P6,'z13_orbit','z13_orbit_result.json')))
_ze=json.load(open(os.path.join(P6,'z13_orbit','z13_all_embeddings.json')))['classes']
assert len(_ze)==9 and _ze['(1, 1, 1)']['consistent']==[] and all((v['fixed_dims']==[3,3,3]) or (0 in v['fixed_dims']) for v in _ze.values())
z13rows=''.join(f"| {k} | {v['fixed_dims']} | {v['a_reps']:,} | {len(v['consistent'])} | {'orbit equation' if v['fixed_dims']==[3,3,3] else 'no fixed products ⇒ rank 13 < 19 (Bläser)'} |\n" for k,v in _ze.items())
rsum=json.load(open(r'C:\Users\saran\Documents\mm3x3-sweeps\phase4\trackR\runs\m5_rerun900\summary.json'))
assert rsum['m5_p3_after'].get('TIMEOUT',0)==0
assert zr['consistent_a']==[] and zr['control_planted_consistent']==5
assert all(v['status']=='TIMEOUT' for v in symsum['results'].values()) and len(symsum['results'])==11
assert r4['classD']['n']==8855 and r4['classD']['status']=={'UNSAT':8855}
assert all(r4[k]['n']==8855 and r4[k]['status']=={'UNSAT':8855} for k in ('laneA139','c235e'))
imag_rows=[l for l in imag.splitlines() if l.startswith('|') and not l.startswith('|---') and not l.startswith('| field')]
n_imag=len(imag_rows); imag_fields='; '.join(r.split('|')[1].strip().lower() for r in imag_rows)
# ---------- RESULT_phase6.md ----------
def fm(n): return f"{n:,}" if isinstance(n,int) else ('—' if n is None else str(n))
bar_rows=''.join(f"| {r['cap']}/{r['cap24']} | {r['depth']} | {r['status']} | {fm(r['states'])} | {fm(r.get('edges'))} | {fm(r['exc'])} | {fm(r['ret'])} | {fm(r['minsup'])} | {fm(r['shared'])} | {r['sec']} |\n" for r in bar)
cen_rows=''.join(f"| {r['name']} | {r['start_support']} | {r['cap']} | {r['status']} | {fm(r.get('size'))} | {fm(r.get('edges'))} | {fm(r.get('rank_hits'))} | {r['min_support']} | {fm(r.get('max_shared_138'))} | {r.get('sec','')} |\n" for r in sorted(CZ,key=lambda r:(r['min_support'],r['start_support'],r['name'])))
floor_rows=''.join(f"| {k} | {floors[k]} |\n" for k in sorted(floors))
census_note=("complete" if n_done==n_jobs else f"**partial: {n_done} of {n_jobs} starts finished at build time**")
R6=f"""# RESULT (phase 6): cross-field clues — the border-rank obstruction, the barrier height between basins, and the basin census

Direction from the user (20 Oct 2026): try concepts from physics, quantum physics, biology, chemistry, SDP/lattice reformulations, and then from any field at all (knitting, dance, games, crafts), and document everything.  Catalogues: `CLUES_cross_field.md` (physics/quantum/biology/chemistry/SDP, one experiment), `IMAGINATION_catalogue.md` ({n_imag} analogies from crafts, arts, games and everyday fields; three became experiments).  Scoring rule unchanged from phase 5: a point is an independently verified rank-23 scheme of support ≤ 138, or any rank ≤ 22, reached from a start outside the 138's flip component.  **Points this phase: 0.**

## 1. The SDP / relaxation obstruction (decided on paper, measured numerically)
Any relaxation continuous in the tensor — SDP/Lasserre hierarchies, nuclear norm, ALS, gradient descent, Riemannian methods — optimises over the closure of the rank-≤r set, i.e. border rank.  For ⟨3,3,3⟩ the border rank is ≤ 20 (Smirnov) while the rank is 23 over F_2 and Z (Tomar) and ≤ 23 over Q; the question "22 or 23?" lives entirely in the non-closed part, exactly as for the W-state (rank 3, border rank 2).  Measured (ALS, 1,500 sweeps, best of 3 starts): rank 22 — residual 0.210 → 0.107 while the largest coefficient grows 25 → 53 (degeneration); rank 23 — residual 1.000 → 0.029 with bounded coefficients 9 → 11 (a genuine solution).  Phase-5 slice S3 supplies the complement: every exact numerical rank-23 solution lies on a 30–48-dimensional family and is dense (support 579–621).  Conclusion: the relaxation toolbox cannot see the target; only methods discontinuous in the data (exact finite-field search, substitution method, flattening/rigidity certificates) have ever decided a case.

## 2. Barrier height between Smirnov's basin and the 138's (plus-augmented BFS, mod 3)
Chemistry (transition states), biology (neutral networks) and physics (percolation) all ask the same question: how high must one climb to leave a basin?  `flipbfs_exc.c` enumerates the *home set* (all rank-23 states of support ≤ CAP reachable by flips + reductions) and from every home state tests every depth-d excursion through rank-24 states of support ≤ CAP24 (plus transition, then flips, then a reduction) for a return to a rank-23 state of support ≤ CAP.  Gate: from the one-flip 139 (`new139_flip_of_138.txt`) the excursion search reaches the 138 (`runs/SUP138_1.txt`).  From Smirnov's 139:

| CAP/CAP24 | depth | status | home states | edges | excursions tested | returned to rank 23 | min support | products shared with the 138 | s |
|---|---|---|---|---|---|---|---|---|---|
{bar_rows}
At every cap the home set found with excursions is identical in size to the pure-flip component (S2 method 111 / `flipbfs.c`): the excursions return only to states already in the component.  No state of support ≤ 138 and no rank drop appeared in {sum(r['exc'] for r in closed):,} tested excursions; no reached state shares a single product with the 138.  The barrier between the two basins is therefore higher than every cap tested ({closed[-1]['cap']} with depth-1 excursions through support {closed[-1]['cap24']}); a depth-2 run at 150/150 exceeded a 50-minute wall and remains open.  Barrier CPU: {cpu_bar:.1f} h.

## 3. Knot theory: a GL_k rewriting move (decided on paper)
Reidemeister moves are a *complete* move set for knot diagrams; ours is not (Laderman is isolated mod 3; the basins are disjoint).  The natural generalisation — an arbitrary GL_k change of basis on a group of k products sharing a factor — adds nothing over F_3: flips (transvections) plus per-product scaling already generate GL_k(F_3) on such a group.  Any repair must connect products that share no factor; the plus transition is the only known move of that kind.  A provably complete move set for bilinear schemes is an open theoretical problem.

## 4. Basin census (M9; change ringing / endgame tablebases → exhaustive enumeration) — {census_note}
Exhaustive pure-flip BFS mod 3 (`flipbfs.c`, flips + reductions, CAP = start support + 8, at most 175; state limit 10⁶; wall 1,500 s) from {n_jobs} starts: the 303 HKS class representatives (`phase5/M7_hks_portfolio/reps/`), Smirnov, Laderman, Lane A, c235e, the two 142s, C01 144, the flip-graph 143, six BILR cyclic schemes and the 138 itself.  Recorded per start: component size, edges, rank-drop hits, floor support, maximum number of products shared with the 138 over the component.

Summary ({n_done} starts): status {dict(st)}; floor support distribution:

| floor support | starts |
|---|---|
{floor_rows}
Rank-drop hits over all components: {rank_hits_total}.  Starts whose floor is ≤ 139 (other than the 138): {len(low)} ({', '.join(r['name'] for r in low)}).  Starts reaching ≤ 138 other than the 138's own start: **{len(below139)}**.  Maximum products shared with the 138 by any state in any other basin: **{shared_max}**.  Starts whose component improves on the start support: {len(improved)} of {n_done}.  Component sizes: median {int(np.median(sizes)) if sizes else '—'}, max {max(sizes) if sizes else '—'}.  {len(in_smirnov)} starts have a component whose size equals Smirnov's component at the same cap (39/81/282/769/2,563/6,231/9,733 at caps 142/143/145/147/150/153/155) — either Smirnov's basin itself or an isomorphic one (identical component statistics do not imply equivalence: see §6).  Three BILR starts (support 186, 186, 201) lie above the 175 cap and record one-state components (floor = start).  Census CPU: {cpu_cen:.2f} h.

Full table (sorted by floor):

| start | start support | cap | status | size | edges | rank hits | floor | max shared with 138 | s |
|---|---|---|---|---|---|---|---|---|---|
{cen_rows}
## 5. Equivalence classes of the support-139 schemes under GL3(F3)^3 ⋊ S3 (`gl3equiv.py`, `classify139b.py`, `equiv139_summary.json`)
Open bookkeeping item since phase 1: whether Lane A's 139, Smirnov's 139 and HKS c235e are one scheme up to a general basis change.  Exact test mod 3: for (X,Y,Z) ∈ GL3(F3)^3 acting as u' = XᵀuY⁻ᵀ, v' = YᵀvZ⁻ᵀ, W' = X⁻¹WZ, composed with the six role maps σ (cyclic/transposition of the three slots), guess the images of three source products (23·22·21 ordered triples × 4 scalar patterns), solve the resulting *linear* system for (Xᵀ, Yᵀ) over F_3, check all u-images, solve Zᵀ linearly from the v-factors, and compare canonical product multisets; the test is run for every σ.  Controls (`gl3equiv_controls.json`): for Lane A and for c235e, every role σ and a random g, the search recovers σ(g·P) at role σ⁻¹ and at no wrong role (12/12); the phase-2 monomial alignment `smirnov_aligned.txt` is recovered under role cyc² only.  Invariants used as pre-filters are computed over F_3 (an earlier draft used real ranks, which are not GL3(F3)-invariants; that error is corrected here): the multiset of factor-rank triples is {summary['rank_triples_f3']} for all four classes below, so it separates nothing; the pencil-rank signature sig2 (for every pair of products and every slot, the ranks of u_i, u_j, u_i+u_j, u_i−u_j, aggregated role-invariantly) separates {summary['hks_distinct_sig2']:,} of the {summary['hks_total']:,} HKS schemes and is therefore close to a complete invariant.

**Result.**  The 15 support-139 states known mod 3 (Smirnov, Lane A, c235e and the 12 floor-139 states found by the census from HKS classes of support 140–147) fall into **four equivalence classes**: Smirnov's ({len(summary['classes']['smirnov'])} states), c235e's ({len(summary['classes']['c235e'])}), Lane A's ({len(summary['classes']['laneA139'])}) and a fourth class ({len(summary['classes']['10a4b4dj4n'])}) first reached from HKS class 10a4b4dj4n.  Within a class the search finds the basis change (and role) explicitly; across classes it finds none (Smirnov/c235e/class D are separated by sig2 already; Lane A and c235e share sig2 and the finer sig3, and are separated only by the exhaustive search — the one invariant collision, consistent with their sharing 18 of 23 products after monomial alignment).  All 15 states are exact ±1 schemes over Z (verified on all 729 Brent identities).  Against the HKS collection, sig2 matches: Smirnov's class ↔ `classic/smirnov` = `c367g`; c235e's class ↔ `c235e`; **Lane A's class and class D match no HKS scheme**, so both are new relative to the collection (Lane A proven by invariant against 17,375 schemes and by search against c235e; class D by invariant against all 17,376).  The campaign therefore holds four pairwise inequivalent rank-23 support-139 schemes, two of them unpublished; the class-D representative is saved as `data/schemes/new139_classD_flip_of_hks_10a4b4dj4n.txt`.  Caveat: equivalence over Q by a basis change with denominators divisible by 3 is not excluded by a mod-3 test.

Cross-check by BFS: the three original 139s lie in three *disjoint* closed flip components with identical statistics (769 states / 6,944 edges at cap 147; 2,563 at cap 150); max shared products across components 17 (Smirnov ↔ c235e) and 0 (Lane A ↔ either).  The phase-2 note that c235e "is flip-connected to Smirnov" must be read as connected under the walker's plus-excursion moves in an aligned frame, not under flips alone.

## 5b. Exact dyadic flip graph from Smirnov at cap 145 (`flipbfs_dy`, DEN = 8, |numerator| ≤ 64)
Over Z[1/2] the exact flip component of Smirnov's 139 under support cap 145 exceeds the 1.5 M-state memory limit of this machine (TRUNCATED at 1,500,000 states, 25.7 M edges, 4,127 s): support histogram 139:1, 140:4, 141:1,563, 142:4,447, 143:96,335, 144:210,644, 145:1,187,006; **no state of support ≤ 138, no rank drop, the 138 never reached**.  The low end (one 139, four 140s) coincides with the mod-3 component; the exact graph fans out at support ≥ 141 because coefficient values are distinguished.  At cap 144 the component **closes** within the memory limit: 900,515 states, 12,334,474 edges (2,899 s), histogram 139:1, 140:4, 141:1,796, 142:5,570, 143:271,946, 144:621,198 — no state of support ≤ 138, no rank drop, the 138 not reached.  So the exact Z[1/2] statement is now a closure, not a sample, at cap 144 (within the dyadic grid |numerator| ≤ 64 over denominator 8); cap 145 needs ≈10 GB per 4 M states and remains the item for a larger machine.

## 5c. Four-product rebuild certificates for Lane A's 139 and c235e (`rebuild4_sweep.py`, `rebuild4/summary.json`)
The two inequivalent 139s that lacked the certificate Smirnov's 139 and the 138 already have.  For every one of the C(23,4) = 8,855 four-subsets of products, the other 19 were fixed and an exact mod-3 SAT instance (the campaign's calibrated `gf3lns_span` encoder, glucose4, conflict budget 2·10⁸) asked for a valid rank-23 completion of total support ≤ 138.  Gate (each run): Smirnov minus products 0–3 at budget 139 is re-completed (SAT, support 139) — passed.  Result: **Lane A's 139: 8,855/8,855 UNSAT** ({r4['laneA139']['cpu_h']} CPU-h, median {r4['laneA139']['median_s']:.1f} s, max {r4['laneA139']['max_s']:.0f} s); **c235e: 8,855/8,855 UNSAT** ({r4['c235e']['cpu_h']} CPU-h, median {r4['c235e']['median_s']:.1f} s, max {r4['c235e']['max_s']:.0f} s); no LIMIT verdicts.  Theorem (mod 3, hence over Z[1/2] and Z_(3)): no valid rank-23 scheme of support ≤ 138 shares ≥ 19 products with Lane A's 139 or with c235e.  **Class D: 8,855/8,855 UNSAT** ({r4['classD']['cpu_h']} CPU-h, median {r4['classD']['median_s']:.1f} s, max {r4['classD']['max_s']:.0f} s; gate passed).  Every known support-139 class is therefore 4-product rigid at budget 138 mod 3.

## 5d. Irreducible / non-monomial symmetry ansätze at rank 22 over F_3, re-run at a 4 h wall (`sym_irreducible/`, `PREREG_sym_irreducible.md`, `summary.json`)
Prompted by the user's "Standard Model" question (colour-like irreducible group actions).  The 11 rank-22 instances that slice S4 built for non-monomial subgroups of GL3(F3)^3 — simultaneous conjugation by a full Jordan block J3 (f = 1, 4 fixed products), left-only J3 (f = 1, 4), Z3×Z3 = slot rotation × conj(J3) (three orbit structures), the signed-rotation Z4 (two), the Singer cycle Z13 (irreducible on F_3^3; 9 fixed + one 13-orbit) and Z8 — were re-run unchanged (S4's `linsat.py`/`linworker.py`, CaDiCaL, 19–40 k variables, 77–166 k clauses) with the wall raised from 900 s to 14,400 s.  **Result: 11/11 TIMEOUT** ({symsum['cpu_h']} CPU-h; no SAT, no UNSAT).  Nothing is decided: these families remain open, and a 16× longer budget did not move any of them, which places them with the cyclic f ≤ 16 and mirror classes of phase 4 as instances beyond CaDiCaL on this machine — cube-and-conquer or a different encoding would be the next step, not more wall time.  Process note: the first wave's driver and workers were killed by a kernel reset after ~80 min (second wave) and the remaining seven were relaunched as one wave; the four J3 instances' 4 h verdicts come from the first wave.

## 5e. The Singer-cycle Z13 symmetry is excluded exactly — a theorem, after SAT failed (`z13_orbit/z13_orbit.py`, `z13_orbit_result.json`; `cc_sym/`)
Cube-and-conquer was tried first on the Z13 instance (`cc_sym/`): cubes on the zero pattern (24 sampled of 511) or on the full value (24 sampled of 9,841) of the orbit generator's A-factor, 300 s each — **48/48 TIMEOUT**; the gate (a planted cyclic BILR instance with one free 3-orbit: the matching cube SAT and valid, the all-zero cube UNSAT) passed, so the mechanics are sound but single-factor cubes do not help: the hardness sits in the nine fixed products.  A representation-theoretic argument then settles the instance without a solver.

Let g generate the Z13 action (simultaneous conjugation by a Singer cycle; on product coordinates a block-diagonal 27×27 matrix with three 9×9 blocks of order 13).  (1) A g-fixed rank-one product has each factor an eigenvector with eigenvalue in F_3^* whose product is 1; the blocks have odd order, so −1 is not an eigenvalue and every factor lies in the fixed space W_s = Fix(M_s), of dimension 3 — the fixed part of any invariant scheme lies in W_u⊗W_v⊗W_w (dimension 27).  (2) Orbits have size 13, so a scheme of rank < 26 has at most one orbit, and zero orbits is impossible because T ∉ W^{{⊗3}} ({zr['PhiT_nonzero']} of its 729 coordinates survive the projection off W^{{⊗3}}).  (3) With one orbit, O = Σ_k g^k·(a⊗b⊗c) and T − O ∈ W^{{⊗3}}, i.e. Φ(O) = Φ(T) with Φ = I − P_u⊗P_v⊗P_w, P_s = Σ_k M_s^k (13 ≡ 1 mod 3 makes this the projector).  For fixed a this is a *linear* system in the 81 unknowns Y = b⊗c, which we relax to an arbitrary Y.  (4) Enumerating a over nonzero vectors up to scalar and the g-action ({zr['a_orbit_reps']} representatives) and solving each 729×81 system over F_3: **no a is consistent**.  Controls: planted orbit sums are consistent at their own a ({zr['control_planted_consistent']}/5); random a against a planted sum: {zr['control_random_a_consistent']}/20 consistent (the relaxation is loose in general — which makes the uniform inconsistency for T the stronger).

**Theorem (F_3).** No decomposition of ⟨3,3,3⟩ of rank < 26 is invariant under simultaneous conjugation by a Singer cycle of order 13; in particular there is no Z13-symmetric scheme of rank 22 or 23 over F_3 (hence none over Z or Z[1/2] with this symmetry).  This closes the instance that 16 CPU-h of CaDiCaL and 48 cubes could not, and it is the first of the phase-4/5 symmetric families closed by structure rather than search.  **Extension to every order-13 symmetry.**  Elements of order 13 in GL3(F3)^3 ⋊ S3 lie in GL3(F3)^3 (13 ∤ 6); up to conjugacy, generator change, per-slot Frobenius and slot permutation there are exactly 9 classes (g^a, g^b, g^c) (`z13_all_embeddings.py/.json`):

| class (a,b,c) | fixed-space dims (u,v,w) | a-classes | consistent | how excluded |
|---|---|---|---|---|
{z13rows}
Eight classes have a zero fixed space in some slot, so an invariant scheme has no fixed products and its rank is a multiple of 13 — rank 13 is below Bläser's field-independent bound of 19, so nothing below 26 exists (the relaxed orbit equation is loose there, e.g. 676 consistent a for (1,2,4), because without fixed products it only asks whether T lies in a 13-fold orbit span of a ⊗ Y with Y arbitrary); the ninth class, simultaneous conjugation (1,1,1), is the one decided by the orbit equation above.  **Corollary (F_3): no decomposition of ⟨3,3,3⟩ of rank < 26 has a symmetry of order 13.**  The same reduction applies to any single-orbit symmetry of prime order coprime to 3 (over F_3 that leaves only 13 — the primes dividing |GL3(F3)| = 2⁵·3³·13); the Z8 and Z4 instances have several orbits and the J3 / Z3×Z3 instances have order divisible by 3 (no Maschke projector), so they stay open.

## 5f. Phase-4 track R completed mod 3 (`phase4/trackR/runs/m5_rerun900/`)
The 25 rank-rigidity instances left TIMEOUT in phase 4 (120 s wall, 3·10⁶-conflict budget under full machine load) were re-run at 900 s with a 3·10⁷ budget: **all 22 mod-3 instances are UNSAT** (median under a minute once the budget was raised); the 3 mod-7 m = 4 instances (two for the flip-graph 143, one for BILR zfzt) still time out.  Totals over track R are now {', '.join(f'{k} {v:,}' for k,v in sorted(rsum['totals_after'].items()))}; the m = 5 mod-3 sweep is complete for all 15 schemes: {', '.join(f'{k} {v:,}' for k,v in sorted(rsum['m5_p3_after'].items()))}.  Theorem (F_3, hence Z[1/2] and Z_(3)): no rank-22 decomposition shares ≥ 18 of its 23 rank-one terms with any of the 15 known rank-23 schemes (previously ≥ 19, and complete for only 9 of 15).  Rerun cost {rsum['cpu_h']} CPU-h.

## 6. What the phase changes
Nothing in the standing (138 in hand, Smirnov 139 public, rank 22 open over F_3/Q/C).  What is new: (i) a clean statement of why the entire continuous/convex toolbox is blind to the question; (ii) a measured lower bound on the barrier between the two known basins; (iii) a census showing that every known scheme's basin, under the flip + reduction move set, has a floor ≥ 139 except the 138's own; (iv) the realisation that the move set is provably incomplete and that completing it is the open theoretical problem; (v) the known support-139 states form four pairwise inequivalent classes under GL3(F3)^3 ⋊ S3, two of them absent from the HKS collection; (vi) the exact dyadic flip component of Smirnov at cap 145 exceeds 1.5 M states with no 138 inside; (vii) all four support-139 classes are 4-product rigid at budget 138 mod 3 (8,855/8,855 UNSAT each); (viii) ten irreducible-symmetry rank-22 instances stay open at a 4 h wall, while the Singer Z13 case is settled by an exact orbit-equation theorem: no Z13-invariant decomposition of rank < 26 over F_3.  Files: `phase6/` (code `flipbfs*.c`, drivers, `runs/`, `census/`), `results/CLUES_cross_field.md`, `results/IMAGINATION_catalogue.md`.
"""
open(os.path.join(P6,'RESULT_phase6.md'),'w',encoding='utf-8').write(R6)
cpu6=cpu_bar+cpu_cen+0.2
# ---------- REPORT §14, §15 ----------
R=open(os.path.join(root,'reports','REPORT.md'),encoding='utf-8').read()
assert '## 14.' not in R
sec14=f"""## 14. Phase 5 (19–20 October 2026): "100 ways" — the scored sweep of the untried method space

Direction from the user: "find 100 ways of possible solving this problem", then "100+ *untried* methods, scored by whether they deliver rank 22, support 137, or at minimum a support-138 scheme".  Documents: `results/100_WAYS.md` ({n_100} methods across every field the campaign could name, with disposition), `results/UNTRIED_methods.md` ({n_untried} untried methods with a one-line gate each), `prereg/PREREG_phase5.md` (scoring protocol), `results/RESULT_phase5.md` and the five slice reports `results/RESULT_phase5_S1…S5.md`, scoreboards `phase5/scoreboard_phase5_master.jsonl`; code under `phase5/`.

### 14.1 Protocol
A method scores one point only if it produces an *independently verified* exact rank-23 scheme of support ≤ 138, or any rank ≤ 22, from a start outside the 138's flip component (no seeding from the 138 or its one-flip 139).  Every method had a gate (a planted or known instance it must recover) and a declared budget; TIMEOUT is never read as UNSAT; verification is by the independent Brent-identity checker over exact rationals.

### 14.2 Lead methods M1–M7 (run by the lead)
M1 dyadic CP-SAT finder over Z[1/2] — gate failed (status UNKNOWN after 600 s on an instance the one-hot F_3 encoder closes in ≈1 s); M2 Levenberg–Marquardt with dyadic rounding — converges only to dense generic real solutions, no rational lift; M3 novelty search, M4 late-acceptance hill climbing, M6 tabu (all mod 3, `flipgf3_{{nov,la,tabu}}.c`) — best 139 from Smirnov, 153 from Laderman; M7 48-class HKS restart portfolio — best 139 (Smirnov's class), 141–156 from the other 47; **M5 exact dyadic flip walker over Z[1/2] (`flipdy.c`) passed its gate 6/6 (returns to the 138 from supports 149–156 inside its own component) but scored seeds landed at 139 (8) and 153 (2)**.

### 14.3 The five slices
Five workers took disjoint slices of the untried pool with 1–2 cores each on a machine running 7–8 busy cores (declared in every report): S1 exact search (SAT/CP/MIP variants, SCIP), S2 metaheuristics and physics-inspired search (annealing, parallel tempering, extremal optimisation, BP decimation, MCTS, path relinking, exhaustive BFS), S3 continuous methods and bounds (Riemannian, quotient-manifold, deflation, IRLS, Newton over Z_3-symmetric families, slice-pencil certificates), S4 algebra and combinatorics (symmetry classes, transvections, Cohn–Umans, F_2 syzygies, design-theoretic constructions), S5 ML, reformulations and process (learned move policies, Bayesian optimisation of walker parameters, index-shift invariance, HKS equivalence classes, benchmark curation).

{R5[R5.find('## Scoreboard')+len('## Scoreboard'):R5.find('Lead methods:')].strip()}

Totals: {n5tot} method-lines logged, {n5run} run, {n5nr} not runnable (reason logged in each case: closed by Tomar, needs data or software not available offline, or subsumed by an exact result), {n5lead} duplicates of lead methods, ≈{cpu5} CPU-h, **{pts5} points**.

### 14.4 Structural results (why the score is zero)
1. **Smirnov's mod-3 flip component is closed and contains exactly one support-139 state** (S2 method 111, exhaustive BFS with flips + reductions): {s_states} states, {s_edges} edges; the 138's component has {c138} states and is disjoint.  Lane A's 139 and HKS c235e give identical component statistics; at the time this was read as "very likely the same scheme up to basis change", which §15.5 disproves — the three 139s are pairwise inequivalent under GL3(F3)^3 ⋊ S3 and lie in three disjoint components of identical shape.  Every flip-only annealer, tabu, novelty, late-acceptance, MCTS or path-relinking run from Smirnov mod 3 — this phase's and all earlier ones — was provably unable to reach a 138 whatever its schedule or budget; the obstacle is the component, not the dynamics (mixing times are O(100) steps).
2. **Continuous methods cannot land on sparse points** (S3): all 47 verified rank-23 schemes lie on positive-dimensional families (support-preserving tangent dimension 6–13 beyond gauge, 30–48 in full), so every converged least-squares / Riemannian / deflation / IRLS run is a dense irrational point (support 579–621) with no rational lift; driving a coordinate to zero along the variety sends the family to infinity.  Rank-22 Z_3-symmetric Newton: 0 of 194 restarts converge (15 % at rank 23).
3. **New exact exclusions**: the 18 track-R m = 4 survivors are refuted over every characteristic-0 field by slice-pencil certificates (S3); transvection-type symmetries are incompatible with rank 22 and 23 over F_3, the A4 signed-permutation symmetry is exhaustively UNSAT at rank 22 and at rank 23 with support ≤ 137, inner Z_3×Z_3 orbit types UNSAT, Cohn–Umans cannot give rank ≤ 23 for any group, F_2 zero-sums of ≤ 4 rank-one tensors fall into 10 classes each with a common factor (S4); index-shift-invariant schemes with 11 fixed products + 4 orbits have no support ≤ 137 mod 3, and the HKS collection is 17,375 classes under the 1,296-element group (S5); every neighbourhood the exact solvers closed was UNSAT, SCIP closed nothing (S1).
4. **Instruments that failed their gates or had no gradient**: CP-SAT over dyadics, ternary annealing and BP decimation (≈20 violated identities), learned/generated move policies (no fitness gradient, because flip-only walkers cannot descend from HKS starts), Bayesian optimisation of walker parameters.

### 14.5 Cost model and outreach
`results/COST_MODEL_F3_enumeration.md`: a Tomar-style exhaustive rank-22 enumeration over F_3 is estimated at ≥ 10⁹ vCPU-h (the F_2 computation took ≈478,000 vCPU-h; F_3 has 3/2 raised to the number of free coordinates more schemes per class), i.e. a research project, not an experiment.  `results/OUTREACH_note.md`: a draft note to the authors of the border-rank-20 and F_2 results, listing the exact questions whose answers would change the campaign (the 2-adic structure of their constructions; equivalence of the three known 139s).

### 14.6 What phase 5 changes in the synthesis
The cheap end of the method space — everything runnable in minutes to hours on a desktop — is now enumerated, run or decided, and documented with gates.  The two findings that bind are structural: the known schemes sit in small closed flip components whose floors are their own supports, and the continuous toolbox has no sparse exact points to converge to.  The only instrument class that *can* produce a 138 — exact SAT rebuild of ≥ 6 products or the exact dyadic walk — does so only from inside the 138's component.  Standing unchanged.

## 15. Phase 6 (20–21 October 2026): clues from other fields

Direction from the user: look beyond "mod-based methods" to physics, quantum physics, biology, chemistry, SDP and lattice reformulations, and then to any field at all — knitting, dance, games, crafts — and document everything.  Documents: `results/CLUES_cross_field.md`, `results/IMAGINATION_catalogue.md` ({n_imag} analogies, each with mechanism, mapping and yield), `results/RESULT_phase6.md`; code and runs under `phase6/`.  Points: 0.

### 15.1 The border-rank obstruction (`CLUES_cross_field.md` §1)
Every relaxation continuous in the tensor — SDP/Lasserre, nuclear norm, ALS, gradient and Riemannian methods — optimises over the closure of "rank ≤ r", which is border rank.  For ⟨3,3,3⟩ border rank ≤ 20 while rank = 23 over F_2/Z and ≤ 23 over Q, so the 22-vs-23 question is invisible to the whole convex/continuous toolbox (the W-state, rank 3 / border rank 2, is the quantum-information mirror).  Measured by ALS (1,500 sweeps, best of 3): rank 22 residual 0.210 → 0.107 with the largest coefficient diverging 25 → 53; rank 23 residual 1.000 → 0.029 with coefficients bounded 9 → 11.  This retroactively explains the dense, irrational solutions of phase 5's S3 and closes the "reformulate as an SDP" direction on principle.

### 15.2 Barrier height between the two known basins (`RESULT_phase6.md` §2)
A plus-augmented exhaustive BFS (`flipbfs_exc.c`: home set under flips + reductions, depth-d excursions through rank-24 states) from Smirnov's 139 mod 3 is closed at every cap tested and identical in size to the pure-flip component — {', '.join(f"{r['cap']}/{r['cap24']}→{r['states']:,}" for r in closed if r['depth']==1)} states (depth-1), {', '.join(f"{r['cap']}/{r['cap24']}→{r['states']:,}" for r in closed if r['depth']==2)} (depth 2) — with {sum(r['exc'] for r in closed):,} excursions tested, zero states of support ≤ 138, zero rank drops and zero products shared with the 138.  The gate (the one-flip 139 reaches the 138 by this move set) passes.  The barrier exceeds every cap tested; depth 2 at 150/150 exceeded its wall and is open.

### 15.3 Basin census (`RESULT_phase6.md` §4) — {census_note}
Exhaustive flip + reduction BFS mod 3 from {n_jobs} starts (303 HKS classes, Smirnov, Laderman, Lane A, c235e, the 142s, C01 144, flip-graph 143, six BILR, the 138), cap = start support + 8 ≤ 175, 10⁶-state limit: of {n_done} finished, {st.get('CLOSED',0)} components closed, {st.get('TRUNCATED',0)} hit the state limit, {st.get('WALL',0)} hit the wall; floors ≥ 139 everywhere except the 138's own basin; {len(below139)} other basins reach ≤ 138; rank-drop hits {rank_hits_total}; maximum products shared with the 138 from any other basin {shared_max}; {len(low)} starts share the floor 139 (Smirnov, Lane A, c235e and {len(low)-3} HKS class representatives; {len(in_smirnov)} of them have component sizes equal to Smirnov's at the same cap).  Three BILR starts of support 186–201 exceed the 175 cap and record trivial one-state components.  Census CPU {cpu_cen:.2f} h.

### 15.4 The analogies that did not become experiments, and why
`IMAGINATION_catalogue.md` records {n_imag} mappings — {imag_fields} — each with its mechanism, its mapping onto the Brent system and its yield.  Three became computations (§15.2, §15.3, and the knot-theory GL_k move, decided on paper: flips plus scaling already generate GL_k(F_3) on products sharing a factor, so the move adds no edges).  The others supplied vocabulary but no construction; the lesson they converge on is that a search is only as good as its move set, and the flip + reduction + plus set is provably incomplete (Laderman isolated; disjoint basins).

### 15.5 Four inequivalent support-139 schemes, two of them new (`RESULT_phase6.md` §5, `phase6/gl3equiv.py`)
An exact GL3(F3)^3 ⋊ S3 equivalence test (linearised basis-change search; controls recover σ(g·P) at role σ⁻¹ for every role on two schemes, and the phase-2 monomial alignment) classifies the 15 support-139 states known mod 3 — Smirnov, Lane A, c235e and the 12 floor-139 census states — into **four classes** (Smirnov {len(summary['classes']['smirnov'])}, c235e {len(summary['classes']['c235e'])}, Lane A {len(summary['classes']['laneA139'])}, class D {len(summary['classes']['10a4b4dj4n'])}).  The pencil-rank signature sig2, which distinguishes {summary['hks_distinct_sig2']:,} of the {summary['hks_total']:,} HKS schemes, shows that Lane A's class and class D match nothing in the HKS collection; Lane A versus c235e is the one invariant collision and is decided by the exhaustive search.  All 15 states are exact ±1 schemes over Z.  This closes the bookkeeping item of §7.3/§12 in the opposite direction from the phase-5 guess: the three 139s are not one scheme, and there are at least four.  (An earlier draft of this section claimed Lane A was excluded by a rank-triple invariant; those ranks had been computed over the reals and the claim is withdrawn — over F_3 all four classes share the same rank-triple multiset.)  The exact dyadic (Z[1/2]) flip component of Smirnov at cap 145 was also enumerated to the 1.5 M-state memory limit: truncated, one 139, four 140s, no 138 (§5b).  Complete four-product rebuild sweeps mod 3 at budget 138 (8,855 subsets each, gates passed) prove Lane A's 139, c235e and class D 4-product rigid: 8,855/8,855 UNSAT each, {r4['laneA139']['cpu_h']+r4['c235e']['cpu_h']+r4['classD']['cpu_h']:.0f} CPU-h (§5c).  The user's "Standard Model" prompt led to a 4 h re-run of the 11 irreducible/non-monomial symmetry ansätze at rank 22 over F_3 left open by slice S4 (J3, Z3×Z3, Z4, Z13 Singer, Z8): 11/11 still TIMEOUT after {symsum['cpu_h']:.0f} CPU-h (§5d; `prereg/PREREG_sym_irreducible.md`); single-factor cube-and-conquer on the Z13 instance also timed out on 48/48 sampled cubes.  The Z13 case was then settled on paper plus a 140-second exact computation (§5e): fixed products of an odd-order symmetry lie in the 3-dimensional fixed spaces, a rank-< 26 scheme has at most one 13-orbit, and the orbit equation Φ(Σ_k g^k·X) = Φ(T) is linear in b⊗c for each of the {zr['a_orbit_reps']} classes of a — none is consistent.  **Theorem: no Z13 (Singer, simultaneous conjugation) invariant decomposition of rank < 26 over F_3**, hence none of rank 22 or 23; extended over all nine conjugacy classes of order-13 subgroups of GL3(F3)^3 ⋊ S3 (eight admit no fixed products and are excluded by Bläser's bound 19): **no decomposition of rank < 26 over F_3 has any symmetry of order 13**.  The other ten symmetric instances remain open.  Two phase-4 leftovers were also closed: the 22 mod-3 rank-rigidity timeouts are all UNSAT at a larger conflict budget, completing the m = 5 mod-3 sweep for all 15 schemes (no rank-22 scheme shares ≥ 18 products with any known scheme; §5f), and Smirnov's exact Z[1/2] flip component closes at cap 144 with 900,515 states and no 138 (§5b).

### 15.6 What phase 6 changes in the synthesis
Two directions are now closed on principle rather than by budget: continuous/convex relaxations (border rank), and any flip-family local search from any known scheme mod 3 (closed components with floors ≥ 139).  What remains are the expensive exact routes (F_3 enumeration at ≥ 10⁹ vCPU-h; exact Z[1/2] BFS at caps 145–150 on a larger machine), the theoretical question of a complete move set, and outreach; every one of the computational items is packaged, with job generators and SLURM templates, in `hpc/` (README_HPC.md).  New facts for the record: four pairwise inequivalent 139s, two unpublished.  Standing unchanged: the 138 in hand, Smirnov's 139 public, nothing submitted.

"""
R2=R.replace('## Appendix A. Run ledger', sec14+'## Appendix A. Run ledger',1)
R2=R2.replace('phase 4 (§13, rank 22) added 20 October 2026**','phase 4 (§13, rank 22) added 20 October 2026; phase 5 (§14, the scored sweep) and phase 6 (§15, cross-field clues) added 21 October 2026**',1)
led=f"""| S42 | Phase 5 catalogues: 100 ways ({n_100}) and untried pool ({n_untried}) with gates | — | method space enumerated and dispositioned | 100_WAYS.md, UNTRIED_methods.md, PREREG_phase5.md |
| S43 | Phase 5 lead methods M1–M7 (dyadic CP-SAT, LM+rounding, novelty, late-acceptance, exact dyadic walker, tabu, HKS portfolio) | ≈4 CPU-h | M1 gate failed; M5 gate 6/6 but scored seeds 139/153; others 139–156; 0 points | RESULT_phase5.md, phase5/M*/ |
| S44 | Phase 5 slices S1–S5: {n5tot-7} method-lines ({n5run-6} run, {n5nr} not runnable) | ≈{cpu5-4} CPU-h | 0 points; Smirnov's mod-3 component closed ({s_states} states, one 139); continuous methods dense only; new exact exclusions (A4, transvections, Cohn–Umans, syzygies, index-shift) | RESULT_phase5_S1…S5.md, phase5/scoreboard_phase5_master.jsonl |
| S45 | Phase 6 border-rank obstruction (ALS rank 22 vs 23) | <0.1 CPU-h | rank-22 residual falls with diverging coefficients (degeneration); rank 23 converges bounded; relaxations see border rank ≤ 20 | CLUES_cross_field.md |
| S46 | Phase 6 barrier height: plus-augmented BFS from Smirnov mod 3, caps {closed[0]['cap']}–{closed[-1]['cap']} | {cpu_bar:.1f} CPU-h | home set closed and equal to pure-flip component at every cap; {sum(r['exc'] for r in closed):,} excursions, 0 states ≤138, 0 shared products | RESULT_phase6.md §2, phase6/runs/ |
| S47 | Phase 6 basin census: exhaustive flip BFS mod 3 from {n_jobs} starts, cap = support+8 | {cpu_cen:.2f} CPU-h | {n_done}/{n_jobs} done; floors ≥139 outside the 138's basin; {len(below139)} other basins ≤138; max shared with 138 = {shared_max} | RESULT_phase6.md §4, phase6/census/ |
| S49 | Phase 6 GL3(F3)^3 ⋊ S3 equivalence classification of 15 support-139 states; dyadic BFS cap 145 | 3.5 CPU-h | four classes (Smirnov, c235e, Lane A, class D); Lane A and class D absent from HKS; all exact ±1 over Z; dyadic component >1.5 M states, no 138 | RESULT_phase6.md §5–5b, phase6/gl3equiv.py, classify139b_results.json, equiv139_summary.json |
| S48 | Phase 6 imagination catalogue ({n_imag} analogies) and knot-theory GL_k move | — | 3 analogies became computations (S46, S47, GL_k move = no new edges over F_3); move set provably incomplete | IMAGINATION_catalogue.md |
| S50 | Phase 6 four-product rebuild sweeps, Lane A 139, c235e and class D, budget 138 mod 3 | {r4['laneA139']['cpu_h']+r4['c235e']['cpu_h']+r4['classD']['cpu_h']:.1f} CPU-h | 8,855/8,855 UNSAT each; all four 139 classes 4-product rigid; gates passed | RESULT_phase6.md §5c, phase6/rebuild4/ |
| S51 | Phase 6 irreducible-symmetry rank-22 instances (J3, Z3×Z3, Z4, Z13, Z8) at 4 h wall | {symsum['cpu_h']:.0f} CPU-h | 11/11 TIMEOUT; nothing decided | RESULT_phase6.md §5d, phase6/sym_irreducible/, prereg/PREREG_sym_irreducible.md |
| S52 | Phase 6 Z13 Singer symmetry: cube pilot (48 cubes × 300 s) then exact orbit-equation theorem | 5.0 CPU-h | 48/48 cubes TIMEOUT; theorem: no decomposition of rank < 26 over F_3 has a symmetry of order 13 (9 embedding classes; (1,1,1) by orbit equation, {zr['a_orbit_reps']} a-classes, 0 consistent; 8 by Bläser's bound) | RESULT_phase6.md §5e, phase6/z13_orbit/, phase6/cc_sym/ |
| S53 | Track R leftovers at 900 s / 3·10⁷ conflicts; exact dyadic BFS cap 144 | {rsum['cpu_h']+0.8:.1f} CPU-h | 22/22 mod-3 UNSAT (m=5 complete for all 15 schemes; ≥18 shared products excluded), 3 mod-7 open; Smirnov Z[1/2] component CLOSED at cap 144, 900,515 states, no 138 | RESULT_phase6.md §5b, §5f; phase4/trackR/runs/m5_rerun900/; phase6/runs/dy_smirnov_cap144.out |
"""
ia=R2.find('## Appendix A. Run ledger'); ib=R2.find('## Appendix B'); seg=R2[ia:ib]; lines=seg.rstrip('\n').split('\n'); last=max(i for i,l in enumerate(lines) if l.startswith('| S41'))
lines.insert(last+1,led.rstrip('\n')); R2=R2[:ia]+'\n'.join(lines)+'\n\n'+R2[ib:]
assert R2!=R and '| S48' in R2
open(os.path.join(root,'reports','REPORT.md'),'w',encoding='utf-8').write(R2)

# Appendix B row for the new class-D scheme (re-verified over Z here)
_P=[np.array([int(x) for x in l.split()]) for l in open(os.path.join(root,'data','schemes','new139_classD_flip_of_hks_10a4b4dj4n.txt')).read().split('\n')[1:24]]
_M=np.zeros((9,9,9),np.int64)
for _p in _P: _M+=np.einsum('i,j,k->ijk',_p[:9],_p[9:18],_p[18:])
assert np.array_equal(_M,T), 'class-D scheme failed exact verification'
_sup=int(sum(np.count_nonzero(_p) for _p in _P)); _co=sorted(set(int(x) for _p in _P for x in _p if x))
_row=f"| `new139_classD_flip_of_hks_10a4b4dj4n.txt` | 23 | {_sup} | {{{', '.join(map(str,_co))}}} | exact over Q (phase 6 §15.5: fourth GL3(F3)^3 ⋊ S3 class of support-139 schemes) |\n"
_i=R2.find('| `ours138_mod3.txt`'); assert _i>0; R2=R2[:_i]+_row+R2[_i:]
open(os.path.join(root,'reports','REPORT.md'),'w',encoding='utf-8').write(R2)
# ---------- ALL_EFFORTS_SUMMARY ----------
AE=open(os.path.join(root,'results','ALL_EFFORTS_SUMMARY.md'),encoding='utf-8').read()
assert '| S42' not in AE
aerows=f"""| S42 | This session (phase 5) | Catalogues: {n_100} ways, {n_untried} untried methods, gates, scoring protocol | method space enumerated | — |
| S43 | This session (phase 5, lead) | M1–M7: dyadic CP-SAT, LM+dyadic rounding, novelty, late-acceptance, exact dyadic walker, tabu, HKS portfolio | 0 points; M5 gate passes inside the 138's component only; best independent 139 | — |
| S44 | This session (phase 5, slices S1–S5) | {n5tot-7} untried method-lines across exact/metaheuristic/continuous/algebraic/ML slices | 0 points; Smirnov's mod-3 component closed with one 139; continuous solutions dense; A4/transvection/Cohn–Umans/syzygy/index-shift exclusions | — |
| S45 | This session (phase 6) | Border-rank obstruction to SDP/continuous relaxations | relaxations see border rank ≤ 20; cannot separate rank 22 from 23 | — |
| S46 | This session (phase 6) | Barrier height, plus-augmented BFS from Smirnov mod 3 to cap {closed[-1]['cap']} | basin closed at every cap; {sum(r['exc'] for r in closed):,} excursions; nothing ≤ 138 | — |
| S47 | This session (phase 6) | Basin census, exhaustive flip BFS from {n_jobs} starts ({n_done} done) | floors ≥ 139 outside the 138's basin; max shared with the 138 = {shared_max} | — |
| S49 | This session (phase 6) | Equivalence classification of support-139 states under GL3(F3)^3 ⋊ S3; dyadic BFS | four inequivalent classes, two new vs HKS (Lane A, class D); dyadic cap-145 component >1.5 M states, no 138 | — |
| S48 | This session (phase 6) | Imagination catalogue ({n_imag} analogies) + GL_k move analysis | 3 computations, no construction; move set provably incomplete | — |
| S50 | This session (phase 6) | Complete 4-product rebuild sweeps for Lane A 139, c235e and class D at budget 138 | 8,855/8,855 UNSAT each (all four 139 classes 4-product rigid mod 3) | — |
| S51 | This session (phase 6) | Irreducible/non-monomial symmetry rank-22 SAT over F_3 at 4 h wall (11 instances) | 11/11 TIMEOUT — open | — |
| S52 | This session (phase 6) | Z13 Singer symmetry: exact orbit-equation argument (after SAT and cubes failed) | theorem: no Z13-invariant decomposition of rank < 26 over F_3 | — |
| S53 | This session (phase 6) | Track R mod-3 leftovers re-run; exact dyadic BFS cap 144 | m=5 mod 3 complete for all 15 schemes (no rank-22 within 5 products); Smirnov Z[1/2] component closed at cap 144, no 138 | — |
"""
i41=AE.find('| S41'); e41=AE.find('\n',i41)+1
AE2=AE[:e41]+aerows+AE[e41:]
AE2=AE2.replace('## Rank 22 (phase 4)','## Rank 22 (phase 4)',1)
AE2=AE2.replace('Oct 12 2026 (v4, phase 2 included)','Oct 21 2026 (v7, phases 1–6 included)',1)
AE2+=f"""
## Phases 5–6 (the scored sweep and the cross-field clues)
Phase 5 ran or decided {n5run} of {n5tot} method-lines from the untried pool under a pre-registered scoring rule and scored 0 points; its structural outputs (closed flip components with floors equal to the known supports; dense-only continuous solutions; exact symmetry exclusions) are in REPORT §14.  Phase 6 closed the relaxation direction on principle (border rank), measured the barrier between Smirnov's basin and the 138's (> cap {closed[-1]['cap']} mod 3), and censused every known scheme's basin ({n_done}/{n_jobs} starts; floors ≥ 139 except the 138's own); REPORT §15.
"""
open(os.path.join(root,'results','ALL_EFFORTS_SUMMARY.md'),'w',encoding='utf-8').write(AE2)
# ---------- figure 11 ----------
apply_figure_style()
fig,axs=plt.subplots(1,2,figsize=(7.2,3.0))
ax=axs[0]; d1=[r for r in closed if r['depth']==1]
ax.plot([r['cap'] for r in d1],[r['states'] for r in d1],'o-',color='#1f77b4',label='home set with rank-24 excursions')
ax.plot(list(smir_sizes.keys()),list(smir_sizes.values()),'s',mfc='none',color='#444444',ms=8,label='pure-flip component (S2)')
ax.set_yscale('log'); ax.set_xlabel('support cap'); ax.set_ylabel('states in Smirnov\'s basin (mod 3)')
ax.set_title('Excursions through rank 24 add no states to the basin')
ax.set_yticks([10,100,1000,10000]); ax.set_yticklabels(['10','100','1k','10k']); ax.set_xticks([r['cap'] for r in d1]); ax.legend(frameon=False,fontsize=7,loc='upper left'); ax.margins(0.08)
ax=axs[1]
xs=[r['start_support'] for r in CZ if r['name']!='ours138_mod3' and r['start_support']<=r['cap']]; ys=[r['min_support'] for r in CZ if r['name']!='ours138_mod3' and r['start_support']<=r['cap']]
ax.scatter(xs,ys,s=12,color='#1f77b4',alpha=0.6,label='known scheme (start)')
ax.plot([138,176],[138,176],'-',color='#bbbbbb',lw=0.8); ax.axhline(138,color='#d62728',lw=0.8,ls='--'); ax.text(174,138.6,'the 138',color='#d62728',ha='right',fontsize=7)
ax.scatter([138],[138],s=30,color='#d62728',zorder=5)
ax.set_xlabel('start support'); ax.set_ylabel('floor support of its flip component'); ax.set_title(f'No basin but the 138\'s reaches below 139 (n = {len(xs)} starts within cap)')
ax.margins(0.05)
panel_letter(axs[0],'a'); panel_letter(axs[1],'b')
fig.tight_layout(); fig.savefig(os.path.join(root,'figures','fig11_phase6.png'),dpi=300); fig.savefig('fig11_phase6.png',dpi=300)
# ---------- blog ----------
blog11=f"""# Part 10 — Phase 5: a hundred ways, zero points

The user asked a fair question: after four phases, had we tried anything other than modular arithmetic and SAT solvers?  We answered by writing down every way we could think of — {n_100} methods from exact search, metaheuristics, continuous optimisation, algebra, combinatorics, machine learning and pure process — then {n_untried} that we had genuinely not tried, each with a gate (a planted instance it must recover) and a budget.  The rule for scoring was strict and written down in advance: a method earns a point only if it *delivers* a verified rank-23 scheme of support ≤ 138, or any rank ≤ 22, from a start that is not the 138 or its neighbour.

Seven methods we ran ourselves; five workers took the rest in slices.  {n5run} method-lines ran, {n5nr} were decided not runnable with the reason logged, ≈{cpu5} CPU-hours were spent, and the score was **0**.

That number is less interesting than why.  The exhaustive breadth-first search in slice 2 showed that Smirnov's 139, mod 3, lives in a closed flip component of {s_states} states with exactly one support-139 state — itself.  Every annealer, tabu search, novelty search or Monte-Carlo tree search ever started from Smirnov was walking inside a sealed room; the schedule never mattered.  Slice 3 showed that every exact real solution of the rank-23 equations lies on a 30–48-dimensional family and is dense, so continuous optimisation converges — to points with no rational lift and 600 nonzeros.  Slice 4 closed symmetry classes (A4, transvections, Cohn–Umans) by proof.  The one instrument that *can* reach a 138 — our exact dyadic walker — does so only when it starts inside the 138's own component, which is exactly what the scoring rule forbade.

What phase 5 bought is an inventory: the cheap end of the method space is now run or decided, with gates and logs, in REPORT §14.

![Fig. 11 — the barrier ladder and the basin census](../figures/fig11_phase6.png)
"""
blog12=f"""# Part 11 — Phase 6: clues from other fields

"We have a lot of fields in science.  Anything can give us a clue — knitting, dance, we are limiting our imaginations."  So we wrote the analogies down — {n_imag} of them, from hyperbolic crochet to change ringing to endgame tablebases — and asked of each: what is the mechanism, what does it map onto in the Brent equations, and what experiment does it suggest?  Three survived that test.

**Physics, chemistry, biology → barrier height.**  Transition-state theory, neutral networks and percolation all ask how high you must climb to leave a basin.  We built a breadth-first search that leaves rank 23 through a rank-24 state and comes back, and ran it from Smirnov's 139 at caps from 142 to {closed[-1]['cap']}.  At every cap the set of states reached is exactly the pure-flip component — {sum(r['exc'] for r in closed):,} excursions, not one new state, nothing within a single product of the 138.  The barrier is higher than anything we can afford to enumerate on a desktop.

**Change ringing and tablebases → the census.**  Instead of walking randomly from a known scheme, enumerate its whole basin.  We did this for all {n_jobs} known schemes mod 3: {n_done} finished; every basin's floor is ≥ 139 except the 138's own, and no state in any other basin shares more than {shared_max} products with the 138.

**SDP and the lattice analogy → an obstruction.**  Shortest-vector problems relax to semidefinite programs because the relaxation is tight up to a bounded factor.  Tensor rank relaxes to *border rank*, and for 3×3 matrix multiplication the border rank is at most 20 while the rank is 23.  Every SDP, every nuclear-norm or gradient method answers a question about rank-20-type objects and cannot tell 22 from 23.  We measured it: at rank 22 the ALS residual keeps falling while the coefficients blow up; at rank 23 it converges cleanly.  The W-state in quantum information is the same phenomenon.

One bookkeeping question did get settled along the way, in the opposite direction from our guess: an exact basis-change search shows that the known support-139 schemes are not one scheme in disguise.  Smirnov's, Lane A's, the HKS scheme c235e and a fourth one that fell out of the census form four classes under GL₃(F₃)³ and slot permutations, and two of the four — Lane A's and the new one — match nothing in the 17,376-scheme HKS collection.  All are exact ±1 schemes.  None beats 138, and all four now carry the same four-product rigidity certificate as Smirnov's.  A "Standard Model" prompt sent us back to the irreducible symmetry ansätze — colour-like group actions on the 3×3 matrices — with sixteen times the budget; ten of the eleven instances are still undecided, which says more about the solver than about the problem — and the eleventh, the Singer cycle Z₁₃ acting irreducibly on F₃³ (the closest thing to a colour triplet), fell to a representation-theoretic argument in two minutes once we stopped asking the solver: fixed products must live in three-dimensional fixed spaces, a scheme of rank below 26 has room for one orbit, and the orbit equation has no solution.  No scheme of rank below 26 over F₃ has a symmetry of order 13 — in any of the nine ways such a symmetry can sit inside the symmetry group of the problem.  That is the one Standard-Model-flavoured idea that produced a theorem.

The crafts gave us vocabulary and three well-posed computations, not a construction.  Their shared lesson — knot theory's most of all — is that a search is only as good as its move set, and ours is provably incomplete: Laderman's scheme is isolated, and the known basins do not touch.  Finding a complete move set for bilinear schemes is the open problem this phase leaves behind.  REPORT §15 has the numbers.
"""
open(os.path.join(root,'blog','11_phase5.md'),'w',encoding='utf-8').write(blog11); open(os.path.join(root,'blog','12_phase6.md'),'w',encoding='utf-8').write(blog12)
B=open(os.path.join(root,'blog','index.md'),encoding='utf-8').read()
B2=B.replace('and [Part 9 — Phase 4: rank 22](10_phase4.md).','[Part 9 — Phase 4: rank 22](10_phase4.md), [Part 10 — Phase 5: a hundred ways, zero points](11_phase5.md), and [Part 11 — Phase 6: clues from other fields](12_phase6.md).',1); assert B2!=B
open(os.path.join(root,'blog','index.md'),'w',encoding='utf-8').write(B2)
# ---------- README ----------
RD0=open(os.path.join(root,'README.md'),encoding='utf-8').read()
tot=re.search(r'≈([\d,]+) logged CPU-hours',RD0).group(1); newtot=int(round(int(tot.replace(',',''))+cpu5+cpu6,-1))
RD1=RD0.replace(f'four phases, 4–20 October 2026, ≈{tot} logged CPU-hours',f'six phases, 4–21 October 2026, ≈{newtot:,} logged CPU-hours',1)
RD1=RD1.replace('it remains open over F_3, Q, C. Nothing has been submitted yet;','it remains open over F_3, Q, C.  Phase 5 ran a pre-registered, scored sweep of {0} untried methods (0 points) and phase 6 closed the continuous/SDP direction on principle (border rank) and censused every known scheme\'s flip basin.  Nothing has been submitted yet;'.format(n5tot),1)
RD1=RD1.replace('`blog/10_phase4.md` — phase 4, rank 22 (REPORT §13).','`blog/10_phase4.md` — phase 4, rank 22 (REPORT §13); `blog/11_phase5.md` — phase 5, the scored sweep (REPORT §14); `blog/12_phase6.md` — phase 6, cross-field clues (REPORT §15).\n- `results/100_WAYS.md`, `results/UNTRIED_methods.md`, `results/RESULT_phase5.md` (+ `_S1…_S5.md`), `results/COST_MODEL_F3_enumeration.md`, `results/OUTREACH_note.md`; `results/CLUES_cross_field.md`, `results/IMAGINATION_catalogue.md`, `results/RESULT_phase6.md`; `prereg/PREREG_phase5.md`.',1)
RD1=RD1.replace('- `figures/` — Figures 1–10 (PNG, 300 dpi) used by the report and blog.','- `figures/` — Figures 1–11 (PNG, 300 dpi) used by the report and blog.',1)
RD1=RD1.replace('- `figures/` — Figures 1–11 (PNG, 300 dpi) used by the report and blog.','- `figures/` — Figures 1–11 (PNG, 300 dpi) used by the report and blog.\n- **`hpc/` — every open computation packaged for a cluster**: `README_HPC.md` (runbook, estimates), `docs/OPEN_PROBLEMS.md`, `common/` (all solvers and encoders), `tools/` (CNF export shim, model decoder, independent verifier), `jobs/J1…J9` (job generators + SLURM templates: symmetric rank-22 instances, exact Z[1/2] closures, barrier ladder, 7-product neighbourhoods, rank rigidity m ≥ 5, phase-2 leftovers, global rank-22 CNFs, dyadic census, HKS classes).',1)
_m=re.search(r'\| `phase4/` \|[^\n]*\n',RD1); RD1=RD1[:_m.end()]+"| `hpc/` | cluster package for the open problems: `README_HPC.md`, `docs/OPEN_PROBLEMS.md`, `env/` (conda env + build script), `common/` (encoders, workers, C tools), `tools/` (`dumpshim.py` DIMACS export, `decode_linsat_model.py`, `verify_scheme.py`), `data/`, `jobs/J1…J9/` (READMEs, generators, `*.sbatch`) |\n"+RD1[_m.end():]
m=re.search(r'\| `phase4/` \|[^\n]*\n',RD1); RD1=RD1[:m.end()]+"| `phase5/` | the scored sweep: lead methods `M1_cpsat/`, `M2_lm/`, `M34_walkers/`, `M5_dyadic/` (`flipdy.c`), `M7_hks_portfolio/` (303 HKS class representatives as scheme files); slices `S1_exact/` … `S5_ml_reformulations_process/` (code, logs, per-method results); `scoreboard_phase5_master.jsonl`; catalogues and protocol copies |\n| `phase6/` | cross-field phase: `flipbfs.c` (exhaustive flip BFS), `flipbfs_plus.c`, `flipbfs_exc.c` (rank-24 excursions), drivers; `runs/` (barrier ladder outputs), `census/` (per-start basin census records and floors) |\n"+RD1[m.end():]
assert RD1!=RD0
open(os.path.join(root,'README.md'),'w',encoding='utf-8').write(RD1)
# ---------- copy phase5 / phase6 and documents ----------
def keep(rel):
    parts=rel.replace('\\','/').split('/')
    if 'archive' in parts or '__pycache__' in parts: return False
    if parts[0]=='phase5' and len(parts)>2 and parts[2]=='hks': return False
    e=os.path.splitext(rel)[1]
    return e not in ('.exe','.bin','.pyc','.pid','.npy')
for base,name in [(P5,'phase5'),(P6,'phase6')]:
    dst=os.path.join(root,name)
    if os.path.isdir(dst): shutil.rmtree(dst)
    for dp,dn,fn in os.walk(base):
        for f in fn:
            p=os.path.join(dp,f); rel=os.path.join(name,os.path.relpath(p,base))
            if keep(rel):
                q=os.path.join(root,rel); os.makedirs(os.path.dirname(q),exist_ok=True); shutil.copy2(p,q)
for src,dstn in [(os.path.join(P5,'RESULT_phase5.md'),'results/RESULT_phase5.md'),(os.path.join(P5,'UNTRIED_methods.md'),'results/UNTRIED_methods.md'),(os.path.join(P5,'UNTRIED_methods.csv'),'results/UNTRIED_methods.csv'),(host.artifact_path('b9a7502f-fd4a-4c50-87c5-77303b431150'),'results/100_WAYS.md'),(os.path.join(P5,'COST_MODEL_F3_enumeration.md'),'results/COST_MODEL_F3_enumeration.md'),(os.path.join(P5,'OUTREACH_note.md'),'results/OUTREACH_note.md'),(os.path.join(P5,'PREREG_phase5.md'),'prereg/PREREG_phase5.md'),(os.path.join(P6,'CLUES_cross_field.md'),'results/CLUES_cross_field.md'),(os.path.join(P6,'IMAGINATION_catalogue.md'),'results/IMAGINATION_catalogue.md'),(os.path.join(P6,'RESULT_phase6.md'),'results/RESULT_phase6.md'),(os.path.join(P6,'sym_irreducible','PREREG_sym_irreducible.md'),'prereg/PREREG_sym_irreducible.md')]:
    shutil.copy2(src,os.path.join(root,dstn))
for s in ['S1','S2','S3','S4','S5']:
    hits=glob.glob(os.path.join(P5,f'{s}_*','RESULT_phase5_{s}.md'))+glob.glob(os.path.join(P5,f'{s}_*','**',f'RESULT_phase5_{s}.md'),recursive=True)
    if hits: shutil.copy2(hits[0],os.path.join(root,'results',f'RESULT_phase5_{s}.md'))
    else: print('MISSING slice report',s)
for _f in ['log.jsonl','summary.json']:
    os.makedirs(os.path.join(root,'phase4','logs','trackR_m5_rerun900'),exist_ok=True); shutil.copy2(os.path.join(r'C:\Users\saran\Documents\mm3x3-sweeps\phase4\trackR\runs\m5_rerun900',_f),os.path.join(root,'phase4','logs','trackR_m5_rerun900',_f))
shutil.copy2(r'C:\Users\saran\Documents\mm3x3-sweeps\phase4\trackR\code\rworker900.py',os.path.join(root,'phase4','code','trackR','rworker900.py'))
# ---------- manifest + tgz ----------
rows=[]
for dp,dn,fn in os.walk(root):
    for f in fn:
        rel=os.path.relpath(os.path.join(dp,f),root).replace('\\','/')
        if rel=='MANIFEST.md': continue
        p=os.path.join(dp,f); rows.append((rel,os.path.getsize(p),hashlib.sha256(open(p,'rb').read()).hexdigest()[:16]))
rows.sort()
man=f"# MANIFEST\n\nGenerated {time.strftime('%Y-%m-%d %H:%M')}. {len(rows)+1} files. Columns: path, bytes, sha256 (first 16 hex).\n\n| path | bytes | sha256[:16] |\n|---|---|---|\n"+''.join(f"| `{f}` | {n:,} | `{h}` |\n" for f,n,h in rows)
open(os.path.join(root,'MANIFEST.md'),'w',encoding='utf-8').write(man)
with tarfile.open('mm3x3_campaign_archive.tgz','w:gz') as tf: tf.add(root,arcname='mm3x3_campaign_archive')
for f in ['reports/REPORT.md','README.md','MANIFEST.md','results/ALL_EFFORTS_SUMMARY.md','results/RESULT_phase6.md','blog/11_phase5.md','blog/12_phase6.md']:
    shutil.copy2(os.path.join(root,f),os.path.basename(f) if 'index' not in f else 'blog_index.md')
shutil.copy2(os.path.join(root,'blog','index.md'),'blog_index.md')
print(dict(files=len(rows)+1,tgz_mb=round(os.path.getsize('mm3x3_campaign_archive.tgz')/1e6,1),n5=(n5tot,n5run,n5nr,cpu5),census=(n_done,n_jobs,dict(st),len(below139),shared_max,len(low),len(in_smirnov),round(cpu_cen,2)),bar=[(r['cap'],r['status'],r['states']) for r in bar],newtot=newtot,report_chars=len(R2)))
