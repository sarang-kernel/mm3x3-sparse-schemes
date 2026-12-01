
# build_phase7.py — phase 7 (23 Oct 2026): public-data answers, citation and novelty audit.
# Run AFTER build_phase56.py (which regenerates REPORT/README/... from backups). Idempotent: every patch asserts its
# anchor and is guarded by a marker. All numbers are read from phase7/results/*.json or recomputed here.
import os, re, json, glob, time, hashlib, tarfile, shutil, math
from collections import Counter
root=r"C:\Users\saran\Documents\mm3x3-sweeps\archive_work\mm3x3_campaign_archive"
P7=r"C:\Users\saran\Documents\mm3x3-sweeps\phase7"
J=lambda f: json.load(open(os.path.join(P7,f),encoding='utf-8'))
FS=J('results/f2_floor_summary.json'); KP=J('results/kauers_parse_summary.json'); HD=J('results/hks_dup_summary.json'); HP=J('results/hks_dup_permonly.json'); SE=J('results/smirnov_eps_summary.json')
REFS=J('data/references.json'); ZEN=J('data/zenodo_meta.json'); MS=J('data/mathsolve_h6_check.json'); AXM=J('data/arxiv_meta_all.json')
fm=lambda n: f"{n:,}"
MARK='<!-- phase7-2026-10-23 -->'
# ---------- derived numbers ----------
hist=dict((int(a),int(b)) for a,b in FS['histogram']); n_exp=FS['n_schemes']; n_named=len(FS['named']); n_tot=n_exp+n_named
assert n_exp==KP['valid_exp'] and n_named==len(KP['valid_named']) and KP['files']==64159
assert FS['min']==139 and FS['n_le_138']==0 and FS['spot_checks_pass']
ours=FS['our_139_classes']; assert all(v['in_min_class'] and v['orbit_min_support_mod2']==139 for v in ours.values())
named_min=sorted((v['orbit_min_support'],k) for k,v in FS['named'].items())
fmm=FS['fast_matmul']
dup_pairs=[p for p in HD['pairs'] if p['exact_equivalent_signed_permutation']]; nodup=[p for p in HD['pairs'] if not p['exact_equivalent_signed_permutation']]
assert SE['valid_border_decomposition'] and SE['rank']==20
dy=SE['dyadic']; dy_any=any(v['rank22_possible'] for b in dy.values() for v in b.values())
dy_minrank=min(v['min_max_flattening_rank'] for b in dy.values() for v in b.values())
dy_k3=sorted(int(k) for k in dy); dy_k6=sorted(int(k) for k,b in dy.items() if '6' in b)
fq=SE['Fq_scan']; fq_hist={int(k):v for k,v in fq['hist_max_flattening_rank'].items()}
subsets=lambda j: math.comb(20,j)
# Tomar's published counts (arXiv 2610.11823, Tables 1, 3 and Sections 3.2, 5, 8.4)
T3=dict(I=(629424,3580),Ip=(19547416,146319),II=(3377202242,75177701))
t3_nodes=sum(a for a,b in T3.values()); t3_sets=sum(b for a,b in T3.values())
ENUM=dict(point=(809336049,7409768),dim2=(26301783827,5211895431),thm51=(737787637822,189298650178))
e_nodes=sum(a for a,b in ENUM.values()); e_leaves=sum(b for a,b in ENUM.values())
h_search=(t3_nodes*1e-3/3600, t3_nodes*2e-3/3600)
h_enum=((e_nodes*0.004e-3+e_leaves*0.02e-3)/3600, (e_nodes*0.03e-3+e_leaves*0.02e-3)/3600)
base_lo=h_search[0]+h_enum[0]; base_hi=478000
lg=lambda n,k: (math.lgamma(n+1)-math.lgamma(k+1)-math.lgamma(n-k+1))/math.log(10)
naive_point=lg(3280,20)-math.log10(373248)-(lg(255,20)-math.log10(1152))
modelB={3:3.9,4:5.1,5:6.4,6:7.7}
# ---------- bibliography ----------
GROUPS=[('Classical results and theory',['Strassen1969','HopcroftKerr1971','Winograd1971','Brent1970','Laderman1976','Kruskal1977','Bini1979','Schoenhage1981','Blaeser2003','Smirnov2013','CourtoisBardHulme2011','CohnUmans2003','deSilvaLim2008','DurVidalCirac2000','Landsberg2012']),
 ('Lower bounds (2026)',['Wang2026a','Wang2026b','Yang2026','RudichRousseau2026','Tomar2026','Beuchert2026','DAmbrosio2026']),
 ('Symmetry and structure',['Burichenko2014','Burichenko2015','Burichenko2016','Burichenko2022a','Burichenko2022b','Burichenko2022c','BallardEtAl2019','ChiantiniEtAl2019','ChiantiniHauensteinEtAl2018','GrochowMoore2016','ConnerHarperLandsberg2019','JasonYang2024','MoosbauerPoole2025','MoranSchwartzYuan2026']),
 ('Search methods, collections and catalogues',['HKS2019','HKS2021','KauersMoosbauer2022','KauersMoosbauer2023','Kauers333x23','AraiEtAl2024','KauersWood2025a','KauersWood2025b','Perminov2025b','Perminov2026a','Perminov2026b','Fawzi2022','Novikov2025','Andreini2026','BensonBallard2015','SolomonikBlaeser2026','Sedoglavic','WangCode']),
 ('Low-addition rank-23 schemes (2025–26)',['Stapleton2025','Martensson2025','Perminov2025a','Sun2026','Karunaratne2026','Nielsen2026','KarstadtSchwartz2020']),
 ('Software used',['PySAT','CaDiCaL','Glucose','DRATtrim','CubeConquer','ORTools','SCIP','Z3','clingo','NumPy','SciPy','SymPy','Matplotlib']),
 ('Analogies cited in the imagination catalogue',['AppelHaken1977','Gonthier2008','BayerDiaconis1992','Reidemeister1927'])]
byk={r['key']:r for r in REFS}; assert sorted(byk)==sorted(k for g in GROUPS for k in g[1]), set(byk)^set(k for g in GROUPS for k in g[1])
STAT={'A':'arXiv API (authors, title, date) checked 2026-10-23','Z':'Zenodo API checked 2026-10-23','G':'GitHub API checked 2026-10-23','W':'publisher / official page seen 2026-10-23','S':'standard bibliographic data, not re-fetched — check before publication'}
def biblio(with_status):
    out=[]
    for g,keys in GROUPS:
        out.append(f"### {g}\n")
        for k in keys:
            r=byk[k]; out.append(f"- [{k}] {r['cite']}"+(f" — *{r['status']}*" if with_status else '')+"\n")
        out.append('\n')
    return ''.join(out)

cpu_scan=sum(int(open(f).read().strip().splitlines()[-1].split()[2]) for f in glob.glob(os.path.join(P7,'logs','f2_minsup_w*.out')))
low_hist=', '.join(f"{s}: {hist[s]}" for s in sorted(hist)[:6])
named_txt=', '.join(f"{k.replace('.txt','')} {v}" for v,k in named_min)
fmm_rows=''.join(f"| `{k.replace('.txt','')}` | {v['integer_support']} | {v['orbit_min_support_mod2']} | {'yes' if v['in_min_class'] else 'no'} |\n" for k,v in sorted(fmm.items()))
our_rows=''.join(f"| `{k}` | {v['integer_support']} | {v['orbit_min_support_mod2']} | {'yes' if v['in_min_class'] else 'no'} |\n" for k,v in ours.items())
dy_rows=''.join(f"| 2^-{k} | "+' | '.join(f"{dy[str(k)][str(j)]['min_max_flattening_rank']} ({fm(dy[str(k)][str(j)]['subsets'])})" if str(j) in dy[str(k)] else '—' for j in range(7))+" |\n" for k in [1,2,3,8])
_SM="Smirnov's"
dup_desc='; '.join('`'+p['a']+'` = `'+p['b']+'`'+(' (already up to index permutation — a duplicate inside the generated set)' if p['perm_only'] else ' (only with sign changes — the generated file is '+_SM+' scheme, listed next to the classic copy)') for p in HP['pairs'] if p['signed'])
RESULT7=f"""# RESULT — Phase 7 (23 October 2026): answers computed from public data; citation and novelty audit
{MARK}

The outreach note of phase 5 listed questions for other researchers. Before sending anything we checked which of them the
authors' own publications, code and data already answer. Most could be answered, fully or in part, from public sources
(§2–§5, §7); the remainder are drafted as emails in `OUTREACH_emails.md`. The same pass audited every citation in the archive
(`CITATION_AUDIT.md`, bibliography `REFERENCES.md`) and placed each of our results against the closest prior work (`NOVELTY_AUDIT.md`).
Code: `phase7/code/`; outputs: `phase7/results/*.json`; logs: `phase7/logs/`.

## 1. Inputs (all public)
- Kauers' ⟨3,3,3;23⟩ collection, `333x23.tgz` (SHA-256 `bfe79080…ca1923`, the file Tomar's paper relies on): {fm(KP['files'])} files; {fm(n_exp)} canonical `.exp` files and {n_named} named schemes are exact rank-23 decompositions over F₂ ({fm(n_tot)} in total, the count Tomar reports); {fm(KP['not_decompositions'])} files are not decompositions — each becomes a decomposition when one factor of one product is changed, and Tomar lists those single-factor corrections; we did not use them.
- Benson & Ballard, *fast-matmul* (BSD-2-Clause, commit `132358be`): Smirnov's border-rank-20 algorithm `smirnov333-20-182-approx`, Smirnov's 139, five rank-23 schemes by G. Ballard (`grey333-23-*`). Copied unmodified to `phase7/external/fast-matmul/` with the licence.
- The 17,376 HKS schemes (phase 5 copy), Tomar's published counts (arXiv 2610.11823 Tables 1, 3, §8.4), Zenodo and GitHub metadata.

## 2. The F₂ support floor of every published F₂ decomposition
For an F₂ decomposition D let m(D) be the minimum support over its orbit under GL₃(F₂)³ ⋊ S₃ (|GL₃(F₂)|³ = 4,741,632; support is invariant under the six tensor symmetries, so the S₃ factor is free). We computed m(D) exactly for all {fm(n_tot)} decompositions with a lookup table popprod[M, A, B] = nnz(A·M·B) over all 512 matrices M and all A, B (`f2_tables.py`, rebuilt and checked byte-identical), using the action U ↦ A U B, V ↦ B⁻¹ V C, W ↦ A⁻ᵀ W C⁻ᵀ; ≈0.09 s per scheme, {cpu_scan/3600:.1f} CPU-h on six processes (`f2_minsup3.py`). Recorded minima were re-derived by applying the recorded group element ({FS['n_spot']}/{FS['n_spot']} spot checks pass).

**Result.** min m(D) = **{FS['min']}**, attained by exactly **{FS['n_at_min']}** canonical file (`{FS['argmin_file']}`) and by `smirnov.txt` — Smirnov's F₂ class. **No decomposition in the collection has m(D) ≤ 138.** Lowest values: {low_hist}; median {FS['median']:.0f}, maximum {FS['max']}. Named schemes: {named_txt}.

Our four pairwise inequivalent integer support-139 classes (phase 6) all reduce mod 2 into that single F₂ class ({FS['n_argmin_reps_min_class']} minimum-support representatives compared as product sets):

| scheme | integer support | m(scheme mod 2) | in Smirnov's F₂ class |
|---|---|---|---|
{our_rows}
**Proposition 7.1.** Let S be a rank-23 decomposition of ⟨3,3,3⟩ with coefficients in Z₍₂₎ (rationals with odd denominators; e.g. any integer scheme). (a) S mod 2 is a rank-23 decomposition over F₂ (a vanishing product would give rank ≤ 22 over F₂, contradicting Tomar). (b) supp(S) ≥ supp(S mod 2) ≥ m(S mod 2). (c) Hence if supp(S) ≤ 138, then S mod 2 lies outside the orbits of all {fm(n_tot)} decompositions in Kauers' collection; and if supp(S) = 139 and S mod 2 lies in one of those orbits, it is Smirnov's F₂ class.

*Reading.* A support-≤ 138 scheme over Z₍₂₎ — in particular any ±1 or integer scheme — would have to reduce to a **new F₂ class**, outside every flip-graph component published so far. The 138 escapes because it is not 2-integral (coefficients ±1/8 … ±4, −8), consistent with the phase-4 2-adic analysis. The two phase-6 classes not found in HKS (Lane A, class D) are new as integer/F₃ classes but are sign lifts of Smirnov's F₂ class. (Script `f2_floor_analysis.py`, output `f2_floor_summary.json`.)

## 3. Two duplicate pairs in the HKS collection
A mod-2 orbit hash under index permutations × tensor symmetries (1,296 maps) groups the {fm(HD['n'])} HKS schemes into {fm(HD['mod2_perm_classes'])} classes; every collision group was then tested exactly over Z allowing signed permutations and product re-scalings. Exactly {len(dup_pairs)} pairs are the same scheme: {dup_desc}. The other {len(nodup)} mod-2 coincidences ({', '.join('`'+p['a'].split('/')[-1]+'`/`'+p['b'].split('/')[-1]+'`' for p in nodup)}) are different schemes over Z. Classes: {fm(HP['classes_perm_only'])} up to index permutation and tensor symmetry (the phase-5 count), {fm(HP['classes_signed'])} if sign changes are also allowed (`hks_duplicates.py`, `hks_dup_summary.json`, `hks_dup_permonly.json`).

## 4. Smirnov's border-rank-20 algorithm: no short route to rank 22
The phase-5 question for Smirnov — *does the error tensor of his ε-algorithm have small exact rank at ε a power of 2?* — needs only the algorithm, which is public in Benson & Ballard's *fast-matmul* repository (the source Solomonik & Bläser, arXiv 2610.26563, use for it). We verified it exactly over Laurent polynomials: the 20 products sum to T + Σ_k ε^k E_k with no negative powers, error orders {SE['error_orders']}, coefficients |E_k| ≤ {SE['max_abs_error_coeff']}. At any ε ≠ 0, T = Σ_(r∉J) P_r(ε) + R_J(ε) with R_J = Σ_(r∈J) P_r(ε) − E(ε), so rank T ≤ 20 − |J| + rank R_J; rank 22 by this route needs rank R_J ≤ 2 + |J|. Flattening ranks mod p = 1,000,003 are lower bounds on rank over Q (ε = 2⁻ᵏ is a unit mod p).

| ε | j = 0 | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|---|
{dy_rows}
Entries: smallest maximum flattening rank of R_J over all subsets J of size j = |J| (number of subsets in parentheses). For |J| ≤ 3 the same holds for every ε = 2⁻ᵏ, k = 1…{max(dy_k3)}; the error tensor alone has maximum flattening rank {', '.join(f'{k} at {fm(v)}' for k,v in sorted(fq_hist.items()))} of the {fm(fq['q']-1)} values ε ∈ F_{fq['q']}^×. **Result:** {'no' if not dy_any else 'a'} residual reaches flattening rank ≤ 2 + |J| (minimum {dy_minrank}); the error is "full": with rank R_J ≥ 9 the route gives at best 29 − |J| products, i.e. ≥ 26 for |J| ≤ 3 and ≥ 23 for |J| ≤ 6 — never 22. For |J| ≥ 7 the flattening test is vacuous (2 + |J| ≥ 9), so that range is not decided here. (`smirnov_eps_test.py`, `smirnov_eps_summary.json`.)

## 5. The fast-matmul rank-23 schemes
| scheme | support | m(mod 2) | in Smirnov's F₂ class |
|---|---|---|---|
{fmm_rows}
All exact over Z with coefficients in {{−1, 0, 1}} (re-indexed copies in `external/fast-matmul/converted_hill27/`). `eliminated/grey333-23-125` is a common-subexpression form of `grey333-23-152`, not a support-125 scheme.

## 6. Provenance of the 138 (unresolved)
Searched without result: web and arXiv searches for the scheme and for "C. Sharma et al."; the Sedoglavic catalogue (⟨3×3×3:23⟩ page lists Laderman and Karunaratne–Idamekorala only); the HKS and Kauers collections (the 138 is not 2-integral, so it cannot appear in an F₂ collection); fast-matmul; Perminov's repository; and the public issue tracker of the OPENMATH-2026 campaign that hosts the hill slot (github.com/grandchallenge/MATHSOLVE, {len(MS['issues_read'])} H6 issues read, "Sharma" 0 hits): its contest candidate as of 1 Oct 2026 is Laderman's decomposition, baseline support 153. Those issues contain instructions addressed to automated workers; they were read as data only. Status unchanged: the 138 must not be submitted as our work until its origin is known (email E1).

## 7. The F₃ cost model, recomputed from Tomar's own numbers
See `COST_MODEL_F3_addendum.md`. Summary: Tomar's compiled checks take 1–2 ms per search node, 0.004–0.03 ms per enumeration node and ≈0.02 ms per leaf; his search has {fm(t3_nodes)} nodes and the three largest quoted enumerations {fm(e_nodes)} nodes, i.e. ≈{h_search[0]+h_enum[0]:,.0f}–{h_search[1]+h_enum[1]:,.0f} CPU-h of compiled checking against 478,000 vCPU-h of total Lean machine time. Rescaling our phase-5 model B from the compiled-check base lowers its optimistic projection from ~10⁹ to ~10^{modelB[3]+math.log10(base_lo):.1f} CPU-h — still far beyond a desktop, within reach only of a large allocation, and only if F₃ capacity tables prune as well as F₂ ones, which nobody has computed. The concrete first step is to port the (F₂-only) matrix module of Wang's MIT-licensed framework to F₃.

## 8. What remains for people
Provenance of the 138 (hill maintainer); whether Smirnov ever saw support < 139; whether Kauers holds F₂ classes outside 333x23 or Z₃/integer collections; expert views on the F₃ transfer (Tomar, Wang); Z₃ statistics (Perminov); a benchmark home for our open instances (Heule). Drafts: `OUTREACH_emails.md`; question-by-question status: `OUTREACH_computed_answers.md`.
"""
REFERENCES=f"""# References
{MARK}

Bibliography for the whole archive ({len(REFS)} entries), grouped by topic. Each entry carries a verification status:
{chr(10).join(f'- **{k}** — {v}' for k,v in STAT.items())}

Counts: {', '.join(f'{k}: {v}' for k,v in sorted(Counter(r['status'] for r in REFS).items()))}.

{biblio(True)}"""

n_docs=sum(1 for dp,dn,fn in os.walk(root) for f in fn if f.endswith('.md') and not os.path.relpath(dp,root).split(os.sep)[0] in ('phase5','phase6','phase7','external'))
ERRATA=[
 ('REPORT §1.2','"Rank ≥ 22 was proven for schemes with integer coefficients in October 2026 (Rudich et al., arXiv 2610.01639); over F_2 the bound is 20. Rank 22 is open."','Wrong even at the campaign start: ≥ 21 over F₂ was published in September (Wang 2609.06725; Yang et al. 2609.18722), ≥ 22 by Rudich & Rousseau (2610.01639, 1 Oct); during the campaign Tomar proved R_F₂ = R_Z = 23 (2610.11823, 8 Oct). Rank 22 is open over F₃, Q, C only.','corrected in place (living document)'),
 ('REPORT §1.2, §9; PROGRESS_REPORT row 16','"Rudich et al."','I. Rudich and L.-M. Rousseau (two authors).','corrected in REPORT; erratum header in PROGRESS_REPORT'),
 ('REPORT §9','"H. M. Nielsen, arXiv 2609.06588"','arXiv lists the author as Hugo Nielsen.','corrected'),
 ('REPORT §9','"M. Kauers, J. Moosbauer, Flip graphs for matrix multiplication (2022)"','ISSAC 2023, 381–388; arXiv 2212.01175 (posted Dec 2022).','corrected'),
 ('REPORT §9','eight references for a report that relies on ≈60 works','Replaced by the full bibliography (REFERENCES.md); Tomar, Wang ×2, Yang et al., Bläser, Burichenko, Jason Yang, Moosbauer–Poole, Arai et al., Perminov, de Silva–Lim, Landsberg, Dür–Vidal–Cirac, Bini et al., Cohn–Umans, AlphaTensor, AlphaEvolve, Karstadt–Schwartz, Conner–Harper–Landsberg, Andreini et al., the software and the analogies were cited in text but missing from the list, or not cited at all.','replaced'),
 ('RESULT_phase4_trackD §1; PREREG_phase4 state of knowledge','"Yang (≥ 21)"','≥ 21 over F₂ is due to C. Wang (arXiv 2609.06725) and, independently, Yang et al. (arXiv 2609.18722).','erratum header (historical records not rewritten)'),
 ('REPORT §13.1 and elsewhere','"Lean-verified, ≈478,000 vCPU-h" read as the cost of the search','478,000 vCPU-h is Lean machine time for the proof with compiled checks (530,000 vCPU-h for the kernel-only build); the compiled checks themselves are ≈10³–10⁴ CPU-h (§7 of RESULT_phase7).','clarified; COST_MODEL addendum'),
 ('REPORT §15.4, ledger S48; RESULT_phase6; ALL_EFFORTS S48; IMAGINATION_catalogue; blog 12','"the move set is provably incomplete"','True only for the moves we ran (rank-23 flips + reductions + bounded plus excursions under support caps). Kauers & Moosbauer (ISSAC 2023, Thm 9) prove the full flip graph, where rank may rise, is weakly connected.','qualified in REPORT; erratum headers elsewhere'),
 ('REPORT §15.3; RESULT_phase6 §4','mod-3 basin census presented without precedent','Kauers & Moosbauer (ISSAC 2023) censused the F₂ flip graph at rank ≤ 23 (584 components, 64,061 vertices, largest 6,630, 40 isolated); ours is its F₃, support-capped analogue.','credited'),
 ('REPORT §15.1; CLUES §1; RESULT_phase6; blog 12','border-rank obstruction stated without sources','Standard: Bini et al. 1979; de Silva & Lim 2008; Landsberg 2012; W-state: Dür, Vidal & Cirac 2000; border rank of ⟨3,3,3⟩ ≥ 17: Conner, Harper & Landsberg; similar numerics: Andreini et al. 2026. Our contribution is the measurement only.','credited'),
 ('symmetric-exclusion sections (REPORT §13.2, §15.5; RESULT_phase4_trackA; RESULT_phase6 §5e)','prior symmetric-exclusion work not cited','Jason Yang (ISSAC 2024, F₂, rank ≤ 21), Burichenko (no ≤ 23 algorithm with group S₄×S₃; Aut of a ≤ 22 algorithm embeds in S_l × S₃), Ballard et al. 2019, Grochow–Moore, Moosbauer–Poole 2025. Burichenko\'s embedding does not imply our Z₁₃ theorem (a 13-cycle embeds in S_l for l ≥ 13).','credited'),
 ('100_WAYS #56','"Chiantini–Hauenstein–Ikenmeyer–Landsberg–Ottaviani" without reference','Polynomials and the exponent of matrix multiplication, arXiv 1706.05074 (not arXiv 1610.08364, which is the 2×2 geometry paper of Chiantini–Ikenmeyer–Landsberg–Ottaviani).','reference added'),
 ('COST_MODEL_F3_enumeration','"only its authors can estimate it properly"; projection based on 478,000 vCPU-h','Tomar\'s published node counts and per-node times allow a recomputation; the base for scaling is the compiled-check time, not the Lean total.','addendum'),
 ('OUTREACH_note questions 1, 2 (part), 4 (part)','addressed to authors','Answered from public data in phase 7 (OUTREACH_computed_answers.md).','superseded note'),
 ('REPORT §1.2','"17,376 pairwise inequivalent rank-23 schemes" (HKS collection)','Two pairs coincide: i91w197c347f-000 = -001 up to index permutation, and i41w163c367g-000 = classic/smirnov up to signed permutation (17,375 classes up to permutation, 17,374 up to signed permutation).','corrected; RESULT_phase7 §3'),
 ('REPORT §15.5 heading; ALL_EFFORTS S47; OUTREACH_note addendum','"two of them new" (Lane A, class D)','New as integer / F₃ classes only; mod 2 all four support-139 classes are Smirnov\'s F₂ class (RESULT_phase7 §2).','qualified'),
 ('working notes of this session (not in the archive)','Zenodo 10.5281/zenodo.20752782 taken for Wang\'s code','It is S. Beuchert\'s independent verification of Wang\'s certificate; Wang\'s code is github.com/wcgbg/tensor-rank-lower-bound.','caught before entering the archive'),
]
CITATION_AUDIT=f"""# Citation audit (23 October 2026)
{MARK}

Scope: every Markdown document in the archive outside the copied run folders ({n_docs} files), plus the HPC package docs. Every
arXiv identifier was resolved through the arXiv API and its title and authors compared with our text; Zenodo records and
repositories were resolved through their APIs; journal data not re-fetched are marked **S** in `REFERENCES.md`.

## Errors and omissions found, and what was done
| where | what we wrote | correct statement | action |
|---|---|---|---|
{''.join(f'| {a} | {b} | {c} | {d} |'+chr(10) for a,b,c,d in ERRATA)}
Historical records (pre-registrations, phase reports written at the time) carry a dated erratum block at the top and are otherwise unchanged; the living documents (REPORT, README, blog index, ALL_EFFORTS_SUMMARY ledger) are corrected in place and this table is their change log.

## Every reference, with verification status and where it is used
| key | status | used in | note |
|---|---|---|---|
{''.join(f"| {r['key']} | {r['status']} | {r['used']} | {r['note']} |"+chr(10) for r in REFS)}
Full entries: `REFERENCES.md`.
"""
NOV=[
 ('Support-138 rank-23 scheme (±2^k)','none found (§6 of RESULT_phase7: catalogue, collections, repositories, campaign tracker, web)','inherited; origin unresolved; not ours to claim','report as "in hand, provenance unresolved"'),
 ('F₂ support floor: every one of the 62,239 published F₂ decompositions has orbit-minimum support ≥ 139, uniquely attained by Smirnov\'s class; Proposition 7.1','Kauers–Moosbauer 2023 (components, not support); Tomar 2026 (uses the collection for upper bounds on R(S))','not found in the literature searched','new, conditional on the collection; publishable as a short note'),
 ('Four inequivalent integer support-139 classes over F₃ (two not in HKS)','Smirnov 2013 (one class); HKS 2021 (c235e)','two classes new as integer/F₃ classes; all four are sign lifts of Smirnov\'s F₂ class','claim "new integer classes", not "new schemes over F₂"'),
 ('No decomposition of rank < 26 over F₃ has a symmetry of order 13','Burichenko 2022 (Aut embedding; S₄×S₃), Jason Yang 2024 (F₂, ≤ 21), Ballard et al. 2019, Moosbauer–Poole 2025','not found','new (elementary orbit-equation argument + Bläser 19)'),
 ('Symmetric rank-22 exclusions over F₃ (Z₃-cyclic families, mirror, A₄, transvections, S₃)','Jason Yang 2024 (same idea over F₂ for rank ≤ 21); Burichenko (S₄×S₃)','F₃ versions not found','new as F₃ instances; method is Jason Yang\'s'),
 ('Rigidity certificates (4/5-product rebuilds mod 3, 5; track R m=5)','HKS / Kauers–Moosbauer local search (heuristic, not certificates)','not found','new certificates; standard SAT method'),
 ('Support ≥ 87 for every rank-23 scheme over any field','no minimum-support study found','not found','new, elementary; state as such'),
 ('Mod-3 support-capped basin census of 318 schemes; barrier ladder; exact Z[1/2] closure at cap 144','Kauers–Moosbauer 2023 F₂ census (precedent); Perminov 2026 (Z₃ framework)','analogue of a published method','new numbers, credited method'),
 ('"Move set incomplete"','Kauers–Moosbauer 2023 Thm 9 (full flip graph weakly connected)','true only for capped rank-23 moves','qualified'),
 ('Border-rank obstruction to continuous relaxations','Bini 1979; de Silva–Lim 2008; Landsberg 2012; Andreini et al. 2026 (similar numerics)','known','our measurement only'),
 ('Smirnov ε-algorithm error tensor has full flattening rank; no rank-22 by absorbing ≤ 6 products','Bini et al. (de-degeneration theory); Solomonik–Bläser 2026 (uses the algorithm for counts)','not found','new small negative result'),
 ('HKS duplicates (i91w197c347f-000 = -001; c367g-000 = classic/smirnov up to signs)','—','not reported that we found','data note for the maintainers'),
 ('Cohn–Umans route cannot give rank ≤ 23 for ⟨3,3,3⟩','Cohn–Umans 2003 framework','elementary consequence','do not claim as new'),
 ('Kruskal pre-filter and span restriction for rebuild SAT (36× speed-up)','Kruskal 1977; HKS SAT encodings','engineering contribution','methods-paper material'),
 ('2-adic reduction lemma (a rational rank-22 must have even denominators)','immediate from Tomar 2026; Moran–Schwartz–Yuan 2026 on rational forms','corollary of published work','state as corollary'),
]
NOVELTY=f"""# Novelty audit (23 October 2026)
{MARK}

For each result of the campaign: the closest prior work we found, and what may be claimed. "Not found" means not found in
the sources searched (arXiv API and full texts of the cited papers, web search, the Sedoglavic catalogue, the HKS and Kauers
collections, the Perminov, Wang, Jason Yang and fast-matmul repositories, the hill's campaign tracker); it is not a proof of
novelty.

| result | closest prior work | status | what to claim |
|---|---|---|---|
{''.join(f'| {a} | {b} | {c} | {d} |'+chr(10) for a,b,c,d in NOV)}"""

ANS=[
 ('Q1 Smirnov','explicit border-rank-20 ε-algorithm; small error rank at ε = 2⁻ᵏ?','**Answered from public data.** The algorithm is in Benson & Ballard\'s fast-matmul (verified exact as a border decomposition). Its error tensor has full flattening rank at every tested ε; no rank-22 by absorbing ≤ 6 products (RESULT_phase7 §4).','no email needed for this; new question E2 (sparsity)'),
 ('Q2a Kauers','Z₃ runs for 3×3; rank-22 states ever seen?','Not in the papers: Kauers–Moosbauer 2023 and HKS work over F₂ and report no rank 22; Tomar settles F₂. Z₃ collections, if any, are unpublished.','E3 (short)'),
 ('Q2b Kauers','flip-component structure of HKS mod 2','**Published**: Kauers–Moosbauer 2023 census of the F₂ flip graph (584 components, 64,061 vertices).','cite; no question'),
 ('Q2c Kauers / Heule','are Lane A and class D known?','**Answered over F₂**: both reduce mod 2 to Smirnov\'s F₂ class, the unique class of support floor 139 in 333x23. As integer/F₃ classes they are not in HKS (phase 6).','E3 asks only about integer data'),
 ('Q2d Kauers','1,920 non-decomposition files in 333x23','**Published** by Tomar (a single-factor correction for each).','cite; no question'),
 ('new','duplicate in the HKS data','**Computed**: two exact duplicate pairs (RESULT_phase7 §3).','mention in E3'),
 ('Q3 Heule','benchmark home for open instances','Public process: SAT Competition benchmark calls accept submissions without prior contact.','optional E7'),
 ('Q4 Tomar','cost of an F₃ decision; do the capacity tables generalise?','**Partly answered** from his published counts (COST_MODEL_F3_addendum.md); his programs are public (Zenodo 10.5281/zenodo.23236154, Apache-2.0). Whether F₃ capacities prune comparably is unknown to anyone until F₃ tables exist.','optional E4'),
 ('Q5 Perminov','Z₃ component statistics for 3×3','Not published; his framework is open source (supports Z₃), so the statistic can be computed by running it (HPC).','optional E6'),
 ('new','who found the 138?','Not answerable from public sources (RESULT_phase7 §6).','E1 (needed)'),
 ('new','did Smirnov\'s search ever reach support < 139?','Not in his paper as far as the abstract and secondary sources show (paper is closed access).','E2'),
 ('new','F₃ port of Wang\'s matrix module','Code public (MIT); the matrix instance is F₂-specific.','optional E5'),
]
OUT_ANS=f"""# Outreach questions: what public data already answers (23 October 2026)
{MARK}

| question | asked | status | consequence |
|---|---|---|---|
{''.join(f'| {a} | {b} | {c} | {d} |'+chr(10) for a,b,c,d in ANS)}
Emails for what remains: `OUTREACH_emails.md`. The phase-5 `OUTREACH_note.md` is kept as a historical record.
"""
SIG="[Your name]\n[Affiliation, or \"independent researcher\"]\n[Link to the public archive]"
EM=[]
EM.append(("E1 — Hill maintainer (needed before submitting the 138)","the maintainer of `alejandrozu/matrix-multiplication-tensor-3x3` (contact channel given on the hill page)",
"Provenance question about a support-138 rank-23 scheme",
f"""Dear maintainer,

I am preparing a submission to the matrix-multiplication-tensor-3x3 hill and have a provenance question I cannot resolve myself.

I hold an exact rank-23 decomposition with support 138 whose coefficients are ±2^k, k ∈ [−3, 3] (largest denominator 8, so within the stated limits). I did not find it: it came to me in inherited notes that attribute it to "a report by C. Sharma et al., 30 Sep 2026". I have found no public trace of that report: not on arXiv, not in the Sedoglavic catalogue, not in the Heule–Kauers–Seidl or Kauers collections, and not in the public tracker of the OPENMATH-2026 campaign, whose candidate for this slot was still Laderman's 153 on 1 October.

Could you tell me:
1. whether a scheme of support 138 (or lower) has already been submitted, and if so whether you can share who submitted it and when, so that it can be credited correctly;
2. if not, whether you would accept a submission whose original discoverer is not established, with the provenance stated as unresolved, or would prefer that I wait;
3. whether dyadic coefficients such as −1/8 are acceptable, as I read the rules (|numerator|, denominator ≤ 10⁶).

Independently of the 138, I intend to submit Smirnov's published support-139 scheme (2013), clearly credited to him, unless you consider published schemes ineligible.

I can send the file and an independent verifier that checks all 729 Brent identities over exact rationals.

With thanks,
{SIG}"""))
EM.append(("E2 — A. V. Smirnov","the corresponding address on his most recent paper or institutional page",
"Your support-139 scheme for ⟨3,3,3;23⟩ — a question about sparsity",
f"""Dear Dr Smirnov,

I have been studying rank-23 schemes for 3×3 matrix multiplication with few nonzero coefficients. Your 2013 scheme (Comput. Math. Math. Phys. 53, 1781–1795), with 139 nonzero coefficients, is the sparsest published one I know of. I am writing with one question and three results that may interest you.

Results:
- Among all 62,239 F₂ decompositions in M. Kauers' public collection, the minimum support over each GL₃(F₂)³-orbit is never below 139. Exactly one class attains 139, and it is your scheme reduced mod 2. Consequently any integer (or odd-denominator) rank-23 scheme with fewer than 139 nonzeros would have to reduce to an F₂ class not in that collection.
- We found four pairwise inequivalent integer support-139 schemes, all of which reduce mod 2 to the F₂ class of yours.
- Using the transcription of your border-rank-20 algorithm in Benson & Ballard's fast-matmul (which we verified), the error tensor has full flattening rank 9 at every ε we tested. So it gives no short route to an exact scheme with 22 products.

Question: in the searches behind your 2013 paper, did you ever see a rank-23 scheme with fewer than 139 nonzero coefficients, perhaps with coefficients other than ±1 (for example ±1/2)? Or was 139 the minimum you reached? We hold a support-138 scheme with coefficients ±2^k whose origin we have not been able to establish, and we would like to know whether something like it was known to you.

I would be glad to send our data and scripts.

With best regards,
{SIG}"""))
EM.append(("E3 — M. Kauers","his JKU Linz address",
"The 333x23 collection: support floors, two HKS duplicates, and a question about integer data",
f"""Dear Professor Kauers,

Thank you for making the ⟨3,3,3;23⟩ collections public. I used them for a census that you may find useful, and I have two short questions.

What I computed (scripts and outputs available):
- For each of the {fm(n_tot)} F₂ decompositions in 333x23, the minimum support over its GL₃(F₂)³ ⋊ S₃-orbit. The minimum is {FS['min']}, attained by one class only (`01b5c275.exp`, Smirnov's scheme mod 2); none is ≤ 138; the median is {FS['median']:.0f}.
- In the HKS collection, `8a4b3dj4m3n/i91w197c347f-000` and `-001` are the same scheme up to permutation of indices. `11a3b3d2j4n/i41w163c367g-000` is Smirnov's scheme (`classic/smirnov`) up to signed permutation, which is perhaps intended but is not marked as such. The other mod-2 coincidences I checked differ over Z.
- Two integer support-139 classes that, by an F₃ invariant, are not in the HKS collection. Both are sign lifts of Smirnov's F₂ class.

Questions:
1. Do you know of F₂ ⟨3,3,3;23⟩ decompositions outside 333x23, for example from later flip-graph or meta-flip-graph runs? Especially any whose orbit-minimum support is ≤ 138: that is exactly where an integer scheme sparser than Smirnov's would have to come from.
2. Do you hold integer or Z₃ collections for 3×3 that are not reductions of the F₂ ones? I would run the same census on them and send you the results.

With thanks and best regards,
{SIG}"""))
EM.append(("E4 — T. S. Tomar (optional)","the address on arXiv 2610.11823",
"Transferring the F₂ decision to F₃ — a question about the capacity constraints",
f"""Dear Tejasvi Singh Tomar,

Congratulations on settling R_F₂(⟨3,3,3⟩) = 23. I have read the paper and looked at the Zenodo records. From your Tables 1 and 3 and §8.4, I estimate the compiled checks at roughly {h_search[0]+h_enum[0]:,.0f}–{h_search[1]+h_enum[1]:,.0f} CPU-h, against 478,000 vCPU-h of total Lean time. Please correct me if that reading is wrong.

I am trying to judge whether an analogous decision over F₃ is conceivable, since rank 22 is still open there. Three questions, if you have a moment:
1. Do you expect the admissible-set constraints (Wang–Rudich–Rousseau capacities and the 27×27 flattening condition) to prune comparably over F₃, or does the larger field weaken them fundamentally?
2. Is the search code tied to F₂ (bitset arithmetic), or parametrised by the field?
3. Would F₃ bounds on R(S) for the low-dimensional subspace classes be the right first step? I plan to attempt those by porting Wang's matrix module to F₃.

Our related F₃ results (symmetric exclusions, a Z₁₃-symmetry theorem, rigidity certificates) are in the archive linked below.

With best regards,
{SIG}"""))
EM.append(("E5 — C. Wang (optional)","the address on arXiv 2603.07280",
"tensor-rank-lower-bound: a matrix-multiplication instance over F₃?",
f"""Dear Chengu Wang,

Your framework (github.com/wcgbg/tensor-rank-lower-bound) is parametrised by F_q, and the polynomial instances run over F₃. The matrix-multiplication instance, however, uses F₂-specific tables (`problems/matrix/f2_matrix*.h`). I would like to attempt ⟨3,3,3⟩ over F₃, where the best lower bound I know of is still Bläser's 19.

1. Is the F₂ restriction a matter of cost (orbit classification of subspaces of F₃^(3×3) under the larger group), or something more fundamental?
2. Would a generic GF(q) matrix module be welcome upstream, and are there pitfalls you would warn me about?
3. In your view, is R_F₃(⟨3,3,3⟩) ≥ 20 plausibly within reach of the method?

With thanks,
{SIG}"""))
EM.append(("E6 — A. I. Perminov (optional)","the address on arXiv 2603.02398",
"Z₃ flip-graph statistics for ⟨3,3,3⟩",
f"""Dear Dr Perminov,

Thank you for releasing your flip-graph framework. For 3×3 we have a mod-3 census of the flip-graph basins of 318 known schemes under support caps (all floors ≥ 139 except one basin), and we would like to compare it with your Z₃ runs. Have you recorded, for ⟨3,3,3;23⟩ over Z₃, the number of distinct schemes visited and the lowest support reached? If not, we can run your code ourselves; a pointer to the right configuration would save us time.

With best regards,
{SIG}"""))
EM.append(("E7 — M. J. H. Heule (optional)","his CMU address",
"Hard, small SAT instances from 3×3 matrix multiplication over F₃",
f"""Dear Professor Heule,

We have a family of small open SAT instances: symmetric rank-22 decompositions of ⟨3,3,3⟩ over F₃ (Z₃-cyclic families and mirror classes of about 30k variables, which time out after 30 minutes, and ten irreducible-symmetry instances that CaDiCaL does not decide in 4 hours on a desktop). Rank 22 over F₃ is open, so each instance is a genuine question. Would they be suitable for the SAT Competition benchmark track, or for your matrix-multiplication benchmark collection? We can supply CNFs, generators and the solved controls.

With best regards,
{SIG}"""))
EMAILS="# Outreach emails (drafts, 23 October 2026)\n"+MARK+"""

Send from your own address. Check each recipient's current address and title on their latest paper or institutional page;
no addresses are filled in here. Attach or link the archive (`mm3x3_campaign_archive.tgz`) rather than pasting data. Only
E1 is needed before any submission; E2 and E3 are high value; E4–E7 are optional. Everything that public data could
answer has been removed from these drafts (see `OUTREACH_computed_answers.md`).

"""+''.join(f"## {h}\n\n**To:** {to}  \n**Subject:** {sub}\n\n{body}\n\n---\n\n" for h,to,sub,body in EM)
COST_ADD=f"""# Addendum to COST_MODEL_F3_enumeration.md (23 October 2026)
{MARK}

The phase-5 model scaled from Tomar's total of ≈478,000 vCPU-h. His paper (arXiv 2610.11823, §8.4) separates the costs: the compiled checkers take 1–2 ms per node of the rank-22 search, 0.004–0.03 ms per node of an enumeration and ≈0.02 ms per leaf, and the 478,000 vCPU-h is the Lean machine time for the proof with compiled checks (the kernel-only proof took ≈530,000 vCPU-h to build).

| item (Tomar's counts) | nodes | leaves / sets | compiled-check CPU-h |
|---|---|---|---|
| rank-22 search, Table 3 (cases I, I′, II) | {fm(t3_nodes)} | {fm(t3_sets)} admissible sets | {h_search[0]:,.0f}–{h_search[1]:,.0f} |
| point enumeration (§3.2) | {fm(ENUM['point'][0])} | {fm(ENUM['point'][1])} | |
| dimension-2 classes (Table 1) | {fm(ENUM['dim2'][0])} | {fm(ENUM['dim2'][1])} | |
| Theorem 5.1 enumeration | {fm(ENUM['thm51'][0])} | {fm(ENUM['thm51'][1])} | |
| the three enumerations together | {fm(e_nodes)} | {fm(e_leaves)} | {h_enum[0]:,.0f}–{h_enum[1]:,.0f} |

So the computation that decides F₂ is ≈{base_lo:,.0f} CPU-h or more of compiled checking (other enumerations are not itemised in the paper); 478,000 vCPU-h is an upper bound that includes verification. Re-basing model B on this range:

| model B depth | F₃/F₂ ratio (phase 5) | projected CPU-h, compiled base {base_lo:,.0f} | with the Lean total as base |
|---|---|---|---|
{''.join(f'| {d} | 10^{r} | 10^{r+math.log10(base_lo):.1f} | 10^{r+math.log10(base_hi):.1f} |'+chr(10) for d,r in modelB.items())}
For comparison, the unpruned count of the analogue of Tomar's smallest enumeration (20 coset representatives out of 3,280 projective cosets of a rank-one point over F₃, stabiliser order 373,248, against 255 and 1,152 over F₂) is 10^{naive_point:.1f} times larger. Pruning has to absorb almost all of that.

Conclusion (replaces the phase-5 one): the optimistic projection is ~10^{modelB[3]+math.log10(base_lo):.1f} CPU-h rather than ~10⁹. That is still a large-allocation project, and it is only meaningful if F₃ capacity bounds prune like the F₂ ones. Nobody knows whether they do until F₃ tables of R(S) exist. The tractable first step is to port the matrix module of Wang's framework (MIT; currently F₂-only) to F₃ and compute R(S) bounds for the low-dimensional subspace classes; that alone could raise the F₃ lower bound above Bläser's 19.
"""
BLOG13=f"""# Part 12 — Phase 7: asking the literature first
{MARK}

Before writing to anyone, we checked what the authors had already published, in their papers, their code and their data.

**Smirnov's approximate algorithm was public all along.** Benson and Ballard ship it in their *fast-matmul* repository. We verified it: 20 products whose sum is the 3×3 product plus terms in ε, ε², … ε¹⁰. The hope was that at a well-chosen ε the leftover error would be a tensor of rank 2, which would give an exact algorithm with 22 multiplications. It is not: the error is as "full" as a tensor of this shape can be at every ε we tried. Absorbing up to six of the products into it does not help either.

**Every published F₂ scheme sits at support 139 or above.** Kauers' collection holds {fm(n_tot)} rank-23 decompositions over the two-element field. For each one we searched all 4.7 million changes of basis for the sparsest form. The minimum is 139, reached by exactly one class: Smirnov's. Any integer scheme reduces mod 2 to an F₂ scheme that is at least as sparse. So an integer scheme with 137 or 138 nonzeros would need an F₂ shadow that nobody has published yet. Our 138 escapes this argument only because its coefficients include 1/8.

**The "two new 139s" are new only over the integers.** Mod 2 they collapse onto Smirnov's class, like the other two.

**The citation audit** found an outdated sentence about the state of the art and two misnamed authors, and showed that several standard results we had used were uncited. One claim was too strong: that our move set is "provably incomplete" holds only for our capped moves, since Kauers and Moosbauer proved the full flip graph is connected. All of these are fixed, with an errata table.

What is left for people: who found the 138, whether Smirnov ever saw fewer than 139 nonzeros, and whether Kauers holds unpublished integer or F₃ data. The drafts are in the archive.
"""

# ---------- write new documents into phase7/ and the archive ----------
docs={'results/RESULT_phase7.md':RESULT7,'results/REFERENCES.md':REFERENCES,'results/CITATION_AUDIT.md':CITATION_AUDIT,'results/NOVELTY_AUDIT.md':NOVELTY,
      'results/OUTREACH_computed_answers.md':OUT_ANS,'results/OUTREACH_emails.md':EMAILS,'results/COST_MODEL_F3_addendum.md':COST_ADD,'blog/13_phase7.md':BLOG13}
for rel,txt in docs.items():
    open(os.path.join(root,rel),'w',encoding='utf-8').write(txt); open(os.path.join(P7,os.path.basename(rel)),'w',encoding='utf-8').write(txt)
def rep(s,a,b,n=1):
    assert s.count(a)==n, (a[:80], s.count(a)); return s.replace(a,b)
def erratum(rel,text):
    p=os.path.join(root,rel); s=open(p,encoding='utf-8').read()
    if MARK in s: return False
    lines=s.split('\n',1); head=lines[0] if lines[0].startswith('#') else ''
    body=lines[1] if head else s
    block=f"> **Citation erratum (23 Oct 2026, phase 7).** {text} Full list: `results/CITATION_AUDIT.md`. {MARK}\n"
    open(p,'w',encoding='utf-8').write((head+'\n\n'+block+body) if head else (block+'\n'+s)); return True
# ---------- REPORT ----------
Rp=os.path.join(root,'reports','REPORT.md'); R=open(Rp,encoding='utf-8').read(); assert MARK not in R
R=rep(R,"Rank ≥ 22 was proven for schemes with integer coefficients in October 2026 (Rudich et al., arXiv 2610.01639); over F_2 the bound is 20. Rank 22 is open.",
 "Lower bounds over F_2 rose in 2026: ≥ 20 (Wang, arXiv 2603.07280), ≥ 21 (Wang, arXiv 2609.06725; independently Yang et al., arXiv 2609.18722) and ≥ 22, which also holds over the integers (Rudich & Rousseau, arXiv 2610.01639, 1 Oct 2026). During the campaign Tomar proved R_F2 = 23, hence R_Z = 23 (arXiv 2610.11823, 8 Oct 2026; §13.1). Rank 22 is open over F_3, Q and C, where the general lower bound is Bläser's 19. *(Sentence corrected 23 Oct 2026; the original read \"…over F_2 the bound is 20. Rank 22 is open.\", which was outdated even at the start — see `results/CITATION_AUDIT.md`.)*")
R=rep(R,"contains 17,376 pairwise inequivalent rank-23 schemes over {−1,0,1}, none below 139 as published.","contains 17,376 rank-23 schemes over {−1,0,1}, none below 139 as published, presented as pairwise inequivalent; two pairs are in fact the same scheme up to signed index permutation (§16.3).")
R=rep(R,"### 15.5 Four inequivalent support-139 schemes, two of them new (","### 15.5 Four inequivalent support-139 schemes, two of them new as integer classes (mod 2 all four are Smirnov's F₂ class, §16.1) (")
i=R.find('## 9. References'); j=R.find('\n## 10',i); assert i>0 and j>i
R=R[:i]+"## 9. References\n\nFull bibliography of the archive, grouped by topic; verification status of each entry and the corrections made to earlier citations are in `results/REFERENCES.md` and `results/CITATION_AUDIT.md` (revised 23 Oct 2026; the original list had eight entries).\n\n"+biblio(False).replace('### ','#### ')+R[j:]
R=rep(R,"Tomar (arXiv 2610.11823, 8 Oct 2026; Lean-verified, ≈478,000 vCPU-h) proved R_F2(⟨3,3,3⟩) = 23",
 "Tomar (arXiv 2610.11823, 8 Oct 2026; Lean-verified; ≈478,000 vCPU-h of Lean machine time for the proof with compiled checks, of which the compiled search and enumerations themselves are ≈10³–10⁴ CPU-h), building on Wang (≥ 20, arXiv 2603.07280; ≥ 21, arXiv 2609.06725), Yang et al. (≥ 21, arXiv 2609.18722) and Rudich & Rousseau (≥ 22, arXiv 2610.01639), proved R_F2(⟨3,3,3⟩) = 23")
R=rep(R,"closes the \"reformulate as an SDP\" direction on principle.",
 "closes the \"reformulate as an SDP\" direction on principle.  The obstruction itself is standard — border rank and the ill-posedness of best low-rank approximation (Bini et al. 1979; de Silva & Lim 2008; Landsberg 2012), the W-state (Dür, Vidal & Cirac 2000); the border rank of ⟨3,3,3⟩ is known to lie between 17 (Conner, Harper & Landsberg) and 20 (Smirnov 2013), and Andreini et al. (arXiv 2602.21797) report the same numerical contrast between rank ≤ 22 and 23.  What is ours is the measurement.")
m=re.search(r'Census CPU [\d.]+ h\.',R); assert m
R=R[:m.end()]+"  Precedent: Kauers & Moosbauer (ISSAC 2023) censused the F_2 flip graph at rank ≤ 23 (584 components, 64,061 vertices, largest 6,630, 40 isolated); this census is its F_3, support-capped analogue, and §16.1 adds the F_2 orbit-minimum support of every scheme in Kauers' collection."+R[m.end():]
R=rep(R,"and the flip + reduction + plus set is provably incomplete (Laderman isolated; disjoint basins).",
 "and the support-capped rank-23 flip + reduction + bounded-plus move set we ran is incomplete (Laderman isolated; disjoint basins).  This concerns the restricted moves only: Kauers & Moosbauer (ISSAC 2023, Theorem 9) prove that the full flip graph, in which the rank may rise, is weakly connected.")
R=rep(R,"move set provably incomplete | IMAGINATION_catalogue.md |","capped rank-23 move set incomplete (full flip graph weakly connected: Kauers–Moosbauer 2023, Thm 9) | IMAGINATION_catalogue.md |")
R=rep(R,"\n### 14.6","\n*Addendum (phase 7):* the cost model is recomputed from Tomar's published node counts and per-node times in `results/COST_MODEL_F3_addendum.md`; the optimistic projection falls from ~10⁹ to ~10^"+f"{modelB[3]+math.log10(base_lo):.1f}"+" CPU-h, conditional on F_3 capacity tables that do not yet exist.\n\n### 14.6")
R=rep(R,"for 102 of 103 sampled certificates.","for 102 of 103 sampled certificates. Phase 7 (§16) answered most outreach questions from public data — over all "+fm(n_tot)+" published F₂ decompositions the orbit-minimum support is ≥ 139, attained only by Smirnov's class, so any sparser integer scheme must reduce to an unpublished F₂ class; Smirnov's border-rank-20 algorithm yields no 22 — and audited every citation (`results/CITATION_AUDIT.md`).")
SEC16=f"""## 16. Phase 7 (23 October 2026): public-data answers, citation and novelty audit
{MARK}
Full account: `results/RESULT_phase7.md`; code and outputs `phase7/`.

### 16.1 The F₂ support floor of every published F₂ decomposition
For all {fm(n_tot)} rank-23 F₂ decompositions in Kauers' collection (SHA-256 checked; {fm(KP['not_decompositions'])} further files are not decompositions, as Tomar documents) we computed the exact minimum support over the GL₃(F₂)³ ⋊ S₃-orbit ({cpu_scan/3600:.1f} CPU-h). Minimum **{FS['min']}**, attained by Smirnov's class only; none ≤ 138; median {FS['median']:.0f}. All four integer support-139 classes of §15.5 reduce mod 2 into Smirnov's class. **Proposition 7.1:** any rank-23 scheme with odd-denominator coefficients and support ≤ 138 reduces mod 2 to an F₂ decomposition outside every published orbit. The 138 is not 2-integral and so is consistent with this.

### 16.2 Smirnov's border-rank-20 algorithm
Public in Benson & Ballard's fast-matmul (verified exact as a border decomposition). Its error tensor has maximum flattening rank 9 at every ε tested; absorbing up to six of the products into it never lowers it, so this construction cannot give fewer than 29 − |J| ≥ 23 products for any |J| ≤ 6.

### 16.3 Smaller items
Two exact duplicate pairs in the HKS collection ({'; '.join(p['a'].split('/')[-1]+' = '+p['b'].split('/')[-1] for p in dup_pairs)}; {fm(HP['classes_perm_only'])} classes up to permutation, {fm(HP['classes_signed'])} up to signed permutation); Grey Ballard's five rank-23 schemes (supports {', '.join(str(v['integer_support']) for k,v in sorted(fmm.items()) if k.startswith('grey'))}) all have F₂ floors ≥ 140; the provenance of the 138 is still unresolved after searching catalogues, collections, repositories and the hill's campaign tracker (whose candidate on 1 Oct 2026 was Laderman's 153); the F₃ cost model is recomputed from Tomar's own counts (`results/COST_MODEL_F3_addendum.md`).

### 16.4 Citations and novelty
`results/CITATION_AUDIT.md` lists {len(ERRATA)} corrections (including §1.2, §9, the attribution of the F₂ bound 21, and the qualification of "move set incomplete") and the {len(REFS)}-entry bibliography; `results/NOVELTY_AUDIT.md` places each result against the closest prior work. Outreach: `results/OUTREACH_computed_answers.md` (what public data answered) and `results/OUTREACH_emails.md` (drafts for the rest; only E1, provenance of the 138, is needed before any submission).

"""
R=rep(R,"\n## Appendix A. Run ledger","\n"+SEC16+"## Appendix A. Run ledger")
m=re.search(r'\| S53 \|[^\n]*\n',R); assert m
L7=(f"| S54 | Phase 7 F₂ orbit-minimum support of all {fm(n_tot)} decompositions in Kauers' 333x23 | {cpu_scan/3600:.1f} CPU-h | min {FS['min']} (Smirnov's class only), none ≤ 138; four integer 139 classes all in Smirnov's F₂ class | RESULT_phase7.md §2; phase7/results/f2_floor_summary.json |\n"
    f"| S55 | Phase 7 HKS duplicate check (1,296-map mod-2 hash + exact signed-permutation test) | {HD['seconds']/3600:.1f} CPU-h | {len(dup_pairs)} exact duplicate pairs (one needs sign changes); {fm(HP['classes_perm_only'])} classes up to permutation, {fm(HP['classes_signed'])} up to signed permutation | RESULT_phase7.md §3; hks_dup_summary.json |\n"
    f"| S56 | Phase 7 Smirnov ε-algorithm (fast-matmul) error-rank test | {SE['seconds']/3600:.1f} CPU-h | error tensor full flattening rank; no rank-22 route absorbing ≤ 6 products | RESULT_phase7.md §4; smirnov_eps_summary.json |\n"
    f"| S57 | Phase 7 fast-matmul rank-23 schemes | < 0.1 CPU-h | supports 139–221; F₂ floors ≥ 139 | RESULT_phase7.md §5 |\n"
    f"| S58 | Phase 7 citation and novelty audit; provenance search; cost model recomputed | — | {len(ERRATA)} corrections, {len(REFS)} references; 138 provenance unresolved | CITATION_AUDIT.md, NOVELTY_AUDIT.md, COST_MODEL_F3_addendum.md |\n")
R=R[:m.end()]+L7+R[m.end():]
R=rep(R,'(support mod |G| determined','(support mod \\|G\\| determined')   # cosmetic: unescaped pipe split a phase-5 table cell
open(Rp,'w',encoding='utf-8').write(R)
# ---------- README, blog index, ALL_EFFORTS ----------
Pp=os.path.join(root,'README.md'); RD=open(Pp,encoding='utf-8').read()
if MARK not in RD:
    RD=rep(RD,"censused every known scheme's flip basin.","censused every known scheme's flip basin.  Phase 7 answered most outreach questions from public data (every one of the "+fm(n_tot)+" published F₂ decompositions has orbit-minimum support ≥ 139; Smirnov's ε-algorithm gives no route to rank 22) and audited every citation (`results/CITATION_AUDIT.md`, `results/NOVELTY_AUDIT.md`). "+MARK)
    RD=rep(RD,"- `results/RESULT_phase4_trackD.md`","- `results/RESULT_phase7.md`, `results/CITATION_AUDIT.md`, `results/NOVELTY_AUDIT.md`, `results/REFERENCES.md`, `results/OUTREACH_computed_answers.md`, `results/OUTREACH_emails.md`, `results/COST_MODEL_F3_addendum.md`; `blog/13_phase7.md` — phase 7 (REPORT §16).\n- `results/RESULT_phase4_trackD.md`")
    open(Pp,'w',encoding='utf-8').write(RD)
Bp=os.path.join(root,'blog','index.md'); BI=open(Bp,encoding='utf-8').read()
if '13_phase7.md' not in BI:
    BI=rep(BI,", and [Part 11 — Phase 6: clues from other fields](12_phase6.md).",", [Part 11 — Phase 6: clues from other fields](12_phase6.md), and [Part 12 — Phase 7: asking the literature first](13_phase7.md).")
    open(Bp,'w',encoding='utf-8').write(BI)
Ap=os.path.join(root,'results','ALL_EFFORTS_SUMMARY.md'); AE=open(Ap,encoding='utf-8').read()
if MARK not in AE:
    AE=rep(AE,"four inequivalent classes, two new vs HKS (Lane A, class D);","four inequivalent classes, two new vs HKS (Lane A, class D — new as integer classes; mod 2 all four are Smirnov's F₂ class, S54);")
    AE=rep(AE,"3 computations, no construction; move set provably incomplete |","3 computations, no construction; capped rank-23 move set incomplete (full flip graph weakly connected, Kauers–Moosbauer 2023) |")
    m=re.search(r'\| S53 \|[^\n]*\n',AE); assert m
    AE=AE[:m.end()]+(f"| S54 | This session (phase 7) | F₂ orbit-minimum support of all {fm(n_tot)} published F₂ decompositions | min {FS['min']}, Smirnov's class only; none ≤ 138 | — |\n"
       f"| S55 | This session (phase 7) | HKS duplicate check | {len(dup_pairs)} exact duplicate pairs | — |\n"
       f"| S56 | This session (phase 7) | Smirnov ε-algorithm error-rank test | no rank-22 route absorbing ≤ 6 products | — |\n"
       f"| S57 | This session (phase 7) | fast-matmul rank-23 schemes | F₂ floors ≥ 139 | — |\n"
       f"| S58 | This session (phase 7) | citation and novelty audit; outreach answers and email drafts | {len(ERRATA)} corrections; {len(REFS)} references {MARK} | — |\n")+AE[m.end():]
    open(Ap,'w',encoding='utf-8').write(AE)
# ---------- erratum headers on historical / copied records ----------
E={'prereg/PREREG_phase4.md':'"Yang ≥ 21" should read: ≥ 21 over F₂ by C. Wang (arXiv 2609.06725) and, independently, Yang et al. (arXiv 2609.18722). The pre-registration is otherwise unchanged.',
   'results/RESULT_phase4_trackD.md':'"Yang (≥ 21)" should read: C. Wang (arXiv 2609.06725) and, independently, Yang et al. (arXiv 2609.18722); "≈478,000 vCPU-h" is Lean machine time, not search time (compiled checks ≈10³–10⁴ CPU-h).',
   'results/PROGRESS_REPORT.md':'"Rudich et al." = I. Rudich and L.-M. Rousseau (two authors); the F₂ bound was already 21 in September and became 23 (Tomar) on 8 Oct.',
   'results/RESULT_phase6.md':'"the move set is provably incomplete" holds only for the capped rank-23 moves run here; the full flip graph is weakly connected (Kauers–Moosbauer, ISSAC 2023, Thm 9). The basin census has a precedent in Kauers–Moosbauer\'s F₂ component census. The border-rank obstruction is standard (Bini et al. 1979; de Silva–Lim 2008; Landsberg 2012); symmetric exclusions relate to Jason Yang (ISSAC 2024) and Burichenko (arXiv 2211.03404, 2211.06485). Lane A and class D are new integer classes but reduce mod 2 to Smirnov\'s F₂ class (RESULT_phase7 §2).',
   'results/IMAGINATION_catalogue.md':'"ours is provably incomplete" refers to the capped rank-23 moves only (full flip graph weakly connected, Kauers–Moosbauer 2023 Thm 9). References for the analogies are in `results/REFERENCES.md`.',
   'results/CLUES_cross_field.md':'The border-rank obstruction of §1 is standard: Bini et al. 1979; de Silva & Lim 2008; Landsberg 2012; W-state: Dür, Vidal & Cirac 2000; border rank of ⟨3,3,3⟩ ≥ 17: Conner, Harper & Landsberg (arXiv 1911.07981); similar numerics: Andreini et al. (arXiv 2602.21797).',
   'blog/12_phase6.md':'"ours is provably incomplete" refers to the capped rank-23 moves only; Kauers and Moosbauer proved the full flip graph connected. The border-rank point is textbook material (de Silva–Lim, Landsberg).',
   'results/COST_MODEL_F3_enumeration.md':'Superseded in part by `results/COST_MODEL_F3_addendum.md`: the base for scaling should be Tomar\'s compiled-check time (≈10³–10⁴ CPU-h), not the 478,000 vCPU-h Lean total; the optimistic projection becomes ~10^'+f'{modelB[3]+math.log10(base_lo):.1f}'+' CPU-h.',
   'results/OUTREACH_note.md':'Superseded by `results/OUTREACH_computed_answers.md` (several questions are answered by public data) and `results/OUTREACH_emails.md` (drafts for the rest).',
   'results/100_WAYS.md':'#56 refers to Chiantini, Hauenstein, Ikenmeyer, Landsberg & Ottaviani, arXiv 1706.05074; #51 to Burichenko, arXiv 2211.06485; #86 to Fawzi et al., Nature 610 (2022); #87 to Novikov et al., arXiv 2506.13131; #57 border rank ≥ 17 to Conner, Harper & Landsberg, arXiv 1911.07981.',
   'results/RESULT_phase4_trackA.md':'Prior symmetric-exclusion work: Jason Yang (ISSAC 2024, arXiv 2402.01011; F₂, rank ≤ 21), Burichenko (arXiv 2211.03404, 2211.04032, 2211.06485), Ballard et al. (arXiv 1801.00843), Moosbauer & Poole (ISSAC 2025).',
   'results/RESULT_phase5_S5.md':'#49: the Sedoglavic catalogue, Perminov\'s repository and Benson–Ballard\'s fast-matmul were consulted in phase 7; no 3×3 rank-23 scheme of support < 139 is in any of them.',
   'results/RESULT_addition_papers.md':'52 = arXiv 2609.06588 by Hugo Nielsen.',
   'hpc/docs/OPEN_PROBLEMS.md':'Row 1: the "≥10⁹ vCPU-h" figure is superseded by `results/COST_MODEL_F3_addendum.md` (~10^'+f'{modelB[3]+math.log10(base_lo):.1f}'+' CPU-h optimistic, conditional on F₃ capacity tables). New opportunities with public code: port the F₂-only matrix module of Wang\'s tensor-rank-lower-bound (MIT) to F₃ to bound R(S) over F₃; run Perminov\'s open-source flip-graph framework over Z₃; Tomar\'s programs (Zenodo 10.5281/zenodo.23236154, Apache-2.0). Row 2 gains Proposition 7.1 (RESULT_phase7 §2).'}
added=[rel for rel,t in E.items() if os.path.exists(os.path.join(root,rel)) and erratum(rel,t)]
missing=[rel for rel in E if not os.path.exists(os.path.join(root,rel))]; assert not missing, missing
# ---------- copy phase7 folder ----------
dst=os.path.join(root,'phase7')
if os.path.isdir(dst): shutil.rmtree(dst)
for dp,dn,fn in os.walk(P7):
    for f in fn:
        if os.path.splitext(f)[1] in ('.npy','.tgz','.pyc'): continue
        p=os.path.join(dp,f); q=os.path.join(dst,os.path.relpath(p,P7)); os.makedirs(os.path.dirname(q),exist_ok=True); shutil.copy2(p,q)
shutil.copy2(os.path.abspath('build_phase7.py'),os.path.join(dst,'code','build_phase7.py'))
# ---------- HPC package, manifest, archive ----------
with tarfile.open('mm3x3_hpc_package.tgz','w:gz') as tf: tf.add(os.path.join(root,'hpc'),arcname='mm3x3_hpc')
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
for f in ['reports/REPORT.md','README.md','MANIFEST.md','results/ALL_EFFORTS_SUMMARY.md']+list(docs): shutil.copy2(os.path.join(root,f),os.path.basename(f))
shutil.copy2(os.path.join(root,'blog','index.md'),'blog_index.md')
print(dict(files=len(rows)+1,tgz_mb=round(os.path.getsize('mm3x3_campaign_archive.tgz')/1e6,1),errata_headers=added,report_chars=len(R),refs=len(REFS),errata=len(ERRATA),n_tot=n_tot,proj=round(modelB[3]+math.log10(base_lo),1),base=(round(base_lo),round(h_search[1]+h_enum[1]))))
