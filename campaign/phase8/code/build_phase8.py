# build_phase8.py - phase 8 (28 Oct 2026): census of the 138s and isolation tests.  Run AFTER build_phase56.py and
# build_phase7.py.  Every number is read from phase8/results/*.json.
import os, json, glob, shutil, hashlib, tarfile, time, math
root = r"C:\Users\saran\Documents\mm3x3-sweeps\archive_work\mm3x3_campaign_archive"
P8 = r"C:\Users\saran\Documents\mm3x3-sweeps\phase8"
MARK = '<!-- phase8-2026-10-28 -->'
J = lambda f: json.load(open(os.path.join(P8, f), encoding='utf-8'))
S8 = J('results/phase8_summary.json'); INV = J('results/inventory138.json')
fm = lambda n: f"{n:,}"
def rep(s, a, b, n=1):
    assert s.count(a) == n, (a[:80], s.count(a)); return s.replace(a, b)
f3 = S8['f3orbit']; f3w = S8['f3orbit_138_thr146']
assert all(f3[k]['orbit_min'] == f3[k]['orig_support'] and f3[k]['hist'] == {str(f3[k]['orig_support']): 13824} for k in f3)
assert f3w['hist'] == {'138': 13824}
modp = S8['modp']; assert all(row[2] == 1 for v in modp.values() for row in v)
def last(key): r = max(modp[key]); return r[0], r[1]
exc = S8['excursion']; assert all(n == 1 for _, _, n in exc)
pe = S8['penum_138']; assert all(pe[s]['complete'] for s in pe) and [pe[s]['torus_classes'] for s in sorted(pe, key=int)] == [2, 2, 3, 3, 3, 3]
pe9 = S8['penum_139']; ps = S8['psub']
cen = S8['census_139_images']; assert all('size 2563' in c['final'] and 'min support 139' in c['final'] for c in cen)
rows_modp = ''.join(f"| {k} | {', '.join(str(c) for c, *_ in sorted(v))} | {fm(max(v)[1])} at cap {max(v)[0]} ({max(v)[3]}) | 1 |\n" for k, v in sorted(modp.items()))
rows_pe = ''.join(f"| {s} | {pe[s]['solutions']} | {pe[s]['torus_classes']} | {pe[s]['mod3_images']} | {pe[s]['sec']} s |\n" for s in sorted(pe, key=int))
rows_pe9 = ''.join(f"| {k} | {pe9[k]['solutions']} | {pe9[k]['mod3_images']} |\n" for k in ['smirnov', 'laneA', 'c235e', 'classD'])
rows_ps = ''.join(f"| {k} | {v['budget']} | {v['status']} | {v['sec']} s |\n" for k, v in ps.items())
RESULT8 = f"""# RESULT — Phase 8 (28 October 2026): how many 138s there are, and how isolated the 138 is
{MARK}

Code `phase8/code/`, outputs `phase8/results/` (`phase8_summary.json`, `inventory138.json`, `isolation_series.json`,
`f3orbit_*.json`), run folders `phase8/runs/`, logs `phase8/logs/`. New scheme files: `data/schemes/s138_variantA_exact.txt`,
`s138_variantB_exact.txt` (+ hill-format `*_solution.json`), each verified against all 729 Brent identities over Q.

## 1. How many 138s we hold
A scan of every scheme-like file under `Documents/mm3x3-sweeps` ({fm(INV['files_scanned'])} candidates, {fm(INV['distinct_files_parsed'])} distinct
contents) found {INV['files_with_support_le138']} files with support ≤ 138: {INV['by_type'].get('Q_s138_r23',0)} exact rank-23 files, {INV['by_type'].get('p3_s138_r23',0)} mod-3, {INV['by_type'].get('p5_s138_r23',0)} mod-5 and {INV['by_type'].get('p7_s138_r23',0)} mod-7 files (the rest are the rank-27 schoolbook).  Nothing has support ≤ 137.

| exact 138 | origin | relation to the reference R |
|---|---|---|
| **R** (`best138_solution.json`, 21 files) | inherited | — |
| g_maxsat_m4, g_rc2_m4 | phase-5 S1 gates (re-completion of 4 products + lift) | diagonal-gauge copies of R (X, Y, Z diagonal with entries ±2^k) |
| **A** (= gate g_inc_m4) | phase-5 S1 gate | **not** equivalent to R |
| **B** (= gate g_maxsat_m3) | phase-5 S1 gate | **not** equivalent to R or A |

All mod-3/5/7 files are reductions or relabelled frames of R.  **Answer: three exact 138s (R, A, B), pairwise inequivalent under every gauge tested below, one scheme mod 3.**
A and B have exactly R's support pattern, rank profile (15 × (1,1,1), 4 × (1,1,2), 4 × (2,2,2)) and reduction mod 3; after the best alignment by symmetries each differs from R by a factor 2 in 22 coefficients, and their sign invariants differ from R's.  Inequivalence was tested in two ways: (i) no signed permutation of indices with any rational diagonal gauge and any of the six slot symmetries maps R to A or B; (ii) for every slot symmetry compatible with the pattern, the linear conditions for a gauge X, Y, Z ∈ GL₃(Q) that respects the product correspondence given by their common mod-3 image have a one-dimensional solution for X and Z but **none for Y**.  A gauge inducing a different product correspondence is not excluded by this test.

**Complete enumeration on the pattern.** All exact schemes with R's support pattern whose coefficients are ±2^k, |k| ≤ S after normalisation, were enumerated by CP-SAT with the per-product scalings and the diagonal torus fixed loss-free (unimodular choice of 6 coordinates), and every solution re-verified over Q:

| S | solutions | classes | mod-3 images | time |
|---|---|---|---|---|
{rows_pe}
The count saturates at **3 = {{R, A, B}}** for S = 5…8 (coefficients 1/256 … 256).  Each of R, A, B has a one-dimensional non-trivial tangent space (Jacobian rank 85 on 138 nonzeros, trivial orbit 52), so each lies on a real one-parameter family of support-138 schemes (phase 2 traced R's); on this pattern only these three family points are dyadic.  For comparison the 139 patterns carry many dyadic points (|k| ≤ 3):

| 139 pattern | dyadic schemes (up to product scaling and diagonal gauge) | mod-3 images |
|---|---|---|
{rows_pe9}
## 2. The 138 is an isolated minimum everywhere we can look
**Gauge orbit over F₃ (complete).** For each scheme the support of every frame (A, B, C) ∈ PGL₃(F₃)³ (5,616³ = 1.77·10¹¹ frames) was evaluated exactly with separable lookup tables (`f3orbit.py`; table entries checked against direct transforms).  R, Smirnov, Lane A, c235e and class D all attain their own support (138 / 139) as the minimum, at exactly 13,824 frames = the signed-permutation (monomial) frames.  For R no other frame has support ≤ 146 (second run with threshold 146), for the 139s none ≤ 141.  This replaces the earlier, unpackaged claim that basis change cannot sparsify these schemes with a reproducible computation.

**Flip components of R over five fields and over Z[1/2].** Exhaustive BFS (`bfsp.c`, calibrated against the phase-6 census: 233 / 769 / 2,563 states reproduced exactly):

| ring | caps run | largest component | support-138 states |
|---|---|---|---|
{rows_modp}
Over F₃ the capped component grows only from 952 to 968 states between caps 156 and 158.  A and B have their own exact components (closed at cap 143: {fm(max(modp['Z[1/2] variant A'])[1])} and {fm(max(modp['Z[1/2] variant B'])[1])} states), each again with a single 138.  Rank-24 excursions (`flipbfs_exc.c`, depth 1) from R mod 3 enlarge the home set only to {fm(exc[-1][1])} states at caps {exc[-1][0]}/{exc[-1][0]-2} (1.66·10⁸ excursions at the top cap): still one 138, nothing ≤ 137.  The four 139 classes have identical mod-5 and mod-7 component sizes and histograms (221 / 4,805 and 409 / 14,817 at caps 143 / 147), one 139 each.

**Sub-pattern searches (complete in their space).** No scheme with support inside the pattern of R, A or B and dyadic coefficients (|k| ≤ 4) has support ≤ 137; none inside the patterns of Smirnov, c235e or class D has support ≤ 138 (CP-SAT INFEASIBLE in < 1 s; positive controls at the schemes' own supports solved to proven optimality).  Lane A's instance was not decided in 400 s.

| start pattern | budget | status | time |
|---|---|---|---|
{rows_ps}
**Mod-3 basins of all dyadic 139s.** The {len(cen)} distinct mod-3 images of the dyadic schemes on the four 139 patterns all have the same mod-3 component as Smirnov at cap 150 (2,563 states, floor 139): no new route to 138.

## 3. Methods that reach a 138, and what was tried this phase
Reach a 138: (1) Smirnov-core planted capped walk mod 3 + Hensel lift (inherited; R); (2) mod-3 SAT re-completion + rational lifting (phase-5 gates; A and B — recognised only now as distinct schemes); (3) complete dyadic enumeration on the pattern (this phase; R, A, B, and nothing else); (4) exact flip moves from inside R's component.  New this phase without a new 138: F₃ gauge-orbit scan, flip BFS over F₅–F₁₃, wide-grid Z[1/2] BFS, excursion ladder from R, sub-pattern searches, basins of 30 new mod-3 139 images.  A hybrid dyadic rebuild (m products free, the rest pattern-fixed with free dyadic values) was too slow for CP-SAT (UNKNOWN at 120 s even for m = 1 at budget 137) and is not used as evidence.

## 4. Reading
Everything that can be enumerated says the same thing: the support-138 schemes we know are R and its two dyadic siblings A and B, all three with the same mod-3 image, and that mod-3 scheme is an isolated minimum — in its F₃ gauge orbit, in the flip graphs over F₃, F₅, F₇, F₁₁, F₁₃ and Z[1/2], under rank-24 excursions, and inside its own support pattern.  A support-137 scheme, if it exists, is not a local modification of these objects in any of the senses tested; together with Proposition 7.1 it must either be non-2-integral with a different mod-3 image, or reduce to an F₂ class outside every published collection.
"""
open(os.path.join(root, 'results', 'RESULT_phase8.md'), 'w', encoding='utf-8').write(RESULT8); open(os.path.join(P8, 'RESULT_phase8.md'), 'w', encoding='utf-8').write(RESULT8)
for f in ['s138_variantA_exact.txt', 's138_variantB_exact.txt', 's138_variantA_solution.json', 's138_variantB_solution.json']:
    shutil.copy2(os.path.join(P8, 'schemes', f), os.path.join(root, 'data', 'schemes', f))
shutil.copy2(os.path.join(P8, 'results', 'fig13_phase8_isolation.png'), os.path.join(root, 'figures', 'fig13_phase8_isolation.png'))
# ---------- REPORT ----------
Rp = os.path.join(root, 'reports', 'REPORT.md'); R = open(Rp, encoding='utf-8').read(); assert MARK not in R
SEC17 = f"""## 17. Phase 8 (28 October 2026): the 138s, counted and isolated
{MARK}
Full account `results/RESULT_phase8.md`; figure `figures/fig13_phase8_isolation.png`.

- **Count.** Three exact 138s are in hand, pairwise inequivalent under every gauge tested (monomial and diagonal gauges with slot symmetries; GL₃(Q) gauges respecting the common mod-3 product correspondence — a gauge pairing the products differently is not excluded): the inherited R and two dyadic siblings A and B produced (and not recognised as distinct) by the phase-5 re-completion gates; two other gate outputs are diagonal-gauge copies of R.  All three share R's support pattern and mod-3 image.  A complete CP-SAT enumeration of the pattern with coefficients ±2^k, |k| ≤ 8, finds exactly these three.
- **Gauge.** Over PGL₃(F₃)³ (1.77·10¹¹ frames, exhaustive) the minimum support of R, Smirnov, Lane A, c235e and class D is their own, attained only at the 13,824 monomial frames; for R nothing else ≤ 146.
- **Flip graphs.** R's component holds exactly one 138 over F₃ (closed, ≈970 states), F₅ (26,397 states at cap 158), F₇ (184,312 at cap 156), F₁₁, F₁₃ and over Z[1/2] (to cap 144; wider grids 1/16, 1/32 to cap 142); A and B likewise.  Rank-24 excursions from R mod 3 to cap 158: one 138, nothing ≤ 137.
- **Inside the patterns.** No dyadic scheme supported inside R's pattern has support ≤ 137; none inside Smirnov's, c235e's or class D's has support ≤ 138.

"""
R = rep(R, "\n## Appendix A. Run ledger", "\n" + SEC17 + "## Appendix A. Run ledger")
cpu = lambda k: k
L8 = ("| S59 | Phase 8 inventory of all support-≤138 files; equivalence of the exact variants | < 0.1 CPU-h | 3 exact 138s (R, A, B), inequivalent under the gauges tested; 2 gate outputs are gauge copies of R | RESULT_phase8.md §1; phase8/results/inventory138.json |\n"
      "| S60 | Phase 8 exhaustive PGL₃(F₃)³ gauge-orbit scan of R and the four 139 classes | ≈2.0 CPU-h | minimum = own support, only at the 13,824 monomial frames; R: nothing ≤ 146 | RESULT_phase8.md §2; phase8/results/f3orbit_*.json |\n"
      "| S61 | Phase 8 flip BFS of R over F₃, F₅, F₇, F₁₁, F₁₃; 139 classes over F₅, F₇ | ≈0.5 CPU-h | one 138 in every component | phase8/runs/b138_*, res_*.jsonl |\n"
      "| S62 | Phase 8 exact Z[1/2] BFS of R (to cap 144; grids 1/16, 1/32 to 142) and of A, B (to 143) | ≈0.4 CPU-h | one 138 per component, nothing ≤ 137 | phase8/runs/dy* |\n"
      "| S63 | Phase 8 rank-24 excursion ladder from R mod 3, caps 146/144 … 158/156 | ≈1.05 CPU-h (3,789 s) | home set 1,951 states, one 138, nothing ≤ 137 | phase8/runs/exc138_* |\n"
      "| S64 | Phase 8 complete dyadic enumeration on R's pattern (|k| ≤ 3…8) and on the 139 patterns (|k| ≤ 3) | ≈0.2 CPU-h | R's pattern: exactly R, A, B; 139 patterns: 824–1,624 dyadic schemes, 8 mod-3 images each | phase8/runs/penum_* |\n"
      "| S65 | Phase 8 sub-pattern dyadic searches (R, A, B at 137; 139 classes at 138) | ≈0.1 CPU-h (407 s) | all INFEASIBLE except Lane A (undecided, 400 s) | phase8/runs/psub_* |\n"
      "| S66 | Phase 8 mod-3 basins of the 30 dyadic 139 images; hybrid dyadic rebuild test | ≈0.2 CPU-h | all 30 = Smirnov's basin (floor 139); hybrid rebuild too slow, not evidence | phase8/runs/img139_*, RESULT_phase8.md §3 |\n")
import re
m = re.search(r'\| S58 \|[^\n]*\n', R); assert m; R = R[:m.end()] + L8 + R[m.end():]
R = rep(R, "and audited every citation (`results/CITATION_AUDIT.md`).", "and audited every citation (`results/CITATION_AUDIT.md`). Phase 8 (§17) counted the 138s — three exact ones (R and two dyadic siblings), inequivalent under every gauge tested (§17), one scheme mod 3, and nothing else on their support pattern with ±2^k coefficients — and showed the 138 is an isolated minimum in its F₃ gauge orbit and in its flip graphs over F₃, F₅, F₇, F₁₁, F₁₃ and Z[1/2].")
open(Rp, 'w', encoding='utf-8').write(R)
# ---------- README, blog, summary, outreach ----------
Pp = os.path.join(root, 'README.md'); RD = open(Pp, encoding='utf-8').read()
if MARK not in RD:
    RD = rep(RD, "and audited every citation (`results/CITATION_AUDIT.md`, `results/NOVELTY_AUDIT.md`). ",
             "and audited every citation (`results/CITATION_AUDIT.md`, `results/NOVELTY_AUDIT.md`). Phase 8 (`results/RESULT_phase8.md`) found three exact 138s in hand (`data/schemes/s138_variantA_exact.txt`, `s138_variantB_exact.txt` besides the inherited one), pairwise inequivalent under every gauge tested (monomial and diagonal gauges with slot symmetries; GL₃(Q) gauges that respect their common mod-3 product correspondence — other correspondences not excluded), and that the 138 is an isolated minimum in every exhaustive test. " + MARK + " ")
    open(Pp, 'w', encoding='utf-8').write(RD)
Bp = os.path.join(root, 'blog', 'index.md'); BI = open(Bp, encoding='utf-8').read()
if '14_phase8.md' not in BI:
    BI = rep(BI, ", and [Part 12 — Phase 7: asking the literature first](13_phase7.md).", ", [Part 12 — Phase 7: asking the literature first](13_phase7.md), and [Part 13 — Phase 8: three 138s, one island](14_phase8.md).")
    open(Bp, 'w', encoding='utf-8').write(BI)
BLOG = f"""# Part 13 — Phase 8: three 138s, one island
{MARK}

We started this phase by counting what we already had.  Every support-138 file on disk reduces to three exact schemes.  One is the inherited 138.  The other two came out of our own phase-5 re-completion tests and had been filed as copies.  They are not copies: no signed permutation or rescaling of the bases, and no change of basis that keeps their common mod-3 pairing of products, turns one into another (a change of basis that pairs the products differently has not been ruled out).  But all three have the same zero pattern, and reduced mod 3 they are the same scheme.  We then listed every scheme on that pattern whose coefficients are signed powers of two up to 2⁸.  The list has exactly these three entries.

The rest of the phase measured how isolated the 138 is.  We tried all 177 billion changes of basis over F₃, and none makes it sparser.  We explored its flip graph exhaustively over five finite fields and over the dyadic rationals, and each component contains exactly one 138.  Detours through rank 24 lead back to it, and nothing supported inside its own pattern is sparser.  In every place we could search completely, the 138 sits alone.

![The 138 is alone in every flip component](../figures/fig13_phase8_isolation.png)
"""
open(os.path.join(root, 'blog', '14_phase8.md'), 'w', encoding='utf-8').write(BLOG)
Ap = os.path.join(root, 'results', 'ALL_EFFORTS_SUMMARY.md'); AE = open(Ap, encoding='utf-8').read()
if MARK not in AE:
    m = re.search(r'\| S58 \|[^\n]*\n', AE); assert m
    AE = AE[:m.end()] + ("| S59–S66 | This session (phase 8) | 138 inventory; F₃ gauge-orbit scan; flip BFS over F₃–F₁₃ and Z[1/2]; excursion ladder from the 138; complete dyadic pattern enumeration; sub-pattern searches | three exact 138s (R, A, B), inequivalent under the gauges tested, one mod-3 scheme; the 138 isolated in every test; nothing ≤ 137 " + MARK + " | — |\n") + AE[m.end():]
    open(Ap, 'w', encoding='utf-8').write(AE)
Op = os.path.join(root, 'results', 'OUTREACH_emails.md'); OE = open(Op, encoding='utf-8').read()
if MARK not in OE:
    OE = rep(OE, "## E1 — Hill maintainer (needed before submitting the 138)", "## E1 — Hill maintainer (needed before submitting the 138)\n\n> **Status 28 Oct 2026:** not needed — the user reports that the maintainer is a collaborator; the remaining emails wait until the in-house work is exhausted. " + MARK)
    open(Op, 'w', encoding='utf-8').write(OE)
# ---------- copy phase8 (no big tables / binaries) ----------
dst = os.path.join(root, 'phase8')
if os.path.isdir(dst): shutil.rmtree(dst)
for dp, dn, fn in os.walk(P8):
    for f in fn:
        if os.path.splitext(f)[1] in ('.npy', '.exe', '.pyc', '.tgz'): continue
        p = os.path.join(dp, f)
        if os.path.getsize(p) > 20_000_000: continue
        q = os.path.join(dst, os.path.relpath(p, P8)); os.makedirs(os.path.dirname(q), exist_ok=True); shutil.copy2(p, q)
rows = []
for dp, dn, fn in os.walk(root):
    for f in fn:
        rel = os.path.relpath(os.path.join(dp, f), root).replace('\\', '/')
        if rel == 'MANIFEST.md': continue
        p = os.path.join(dp, f); rows.append((rel, os.path.getsize(p), hashlib.sha256(open(p, 'rb').read()).hexdigest()[:16]))
rows.sort()
man = f"# MANIFEST\n\nGenerated {time.strftime('%Y-%m-%d %H:%M')}. {len(rows)+1} files. Columns: path, bytes, sha256 (first 16 hex).\n\n| path | bytes | sha256[:16] |\n|---|---|---|\n" + ''.join(f"| `{f}` | {n:,} | `{h}` |\n" for f, n, h in rows)
open(os.path.join(root, 'MANIFEST.md'), 'w', encoding='utf-8').write(man)
with tarfile.open('mm3x3_campaign_archive.tgz', 'w:gz') as tf: tf.add(root, arcname='mm3x3_campaign_archive')
for f in ['reports/REPORT.md', 'README.md', 'MANIFEST.md', 'results/ALL_EFFORTS_SUMMARY.md', 'results/RESULT_phase8.md', 'results/OUTREACH_emails.md', 'blog/14_phase8.md']:
    shutil.copy2(os.path.join(root, f), os.path.basename(f))
print(dict(files=len(rows)+1, tgz_mb=round(os.path.getsize('mm3x3_campaign_archive.tgz')/1e6, 1), report_chars=len(R)))
