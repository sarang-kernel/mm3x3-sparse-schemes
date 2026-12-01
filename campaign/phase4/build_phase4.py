
import os, re, json, glob, time, hashlib, tarfile, shutil
from collections import Counter
root=r"C:\Users\saran\Documents\mm3x3-sweeps\archive_work\mm3x3_campaign_archive"; PR=r"C:\Users\saran\Documents\mm3x3-sweeps\phase4\trackR"
RA=open(os.path.join(root,'results','RESULT_phase4_trackA.md'),encoding='utf-8').read(); RB=open(os.path.join(root,'results','RESULT_phase4_trackB.md'),encoding='utf-8').read()
RR=open(os.path.join(root,'results','RESULT_phase4_trackR.md'),encoding='utf-8').read(); RD=open(os.path.join(root,'results','RESULT_phase4_trackD.md'),encoding='utf-8').read()
cA=re.search(r'Rank-22 plain instance runs: (\d+) .*?TIMEOUT: (\d+), UNSAT: (\d+)',RA); dA=re.search(r'decided UNSAT: (\d+); distinct left TIMEOUT \(open\): (\d+)',RA); cpuA=float(re.search(r'([\d.]+) worker-hours',RA).group(1))
nUA,nTA=int(dA.group(1)),int(dA.group(2)); p3UA=int(re.search(r'\*\*p = 3: (\d+) UNSAT',RA).group(1))
sB=json.load(open(os.path.join(root,'phase4','logs','trackB_summary.json')))['summary']
gt=re.search(r'Grand total: ([\d,]+) walks, ([\d,]+) moves, ([\d.]+) CPU-h',RB); walksB,movesB,cpuB=gt.group(1),gt.group(2),float(gt.group(3))
hks=sB['HKS_p3']['walks']
rr=re.search(r'Totals over all \(X, m, subset, p\) solver decisions: UNSAT (\d+), SAT (\d+), TIMEOUT (\d+)',RR); nUR,nSR,nTR=map(int,rr.groups()); cpuR=float(re.search(r'Solver time ([\d.]+) CPU-h',RR).group(1))
m4open=re.search(r'Over C the (\d+) surviving 4-subsets',RR).group(1)
LR=[json.loads(l) for l in open(os.path.join(PR,'runs','m45b','log.jsonl'))]
m5open=sorted({(r['scheme']) for r in LR if r['status']=='TIMEOUT'})
cpu4=cpuA+cpuB+cpuR
R=open(os.path.join(root,'reports','REPORT.md'),encoding='utf-8').read()
sec13=f"""## 13. Phase 4 (19–20 October 2026): rank 22

Direction from the user: "if we can achieve rank 22 try something in that direction; conduct elaborate experiments."  Pre-registration `prereg/PREREG_phase4.md`; four tracks, ≈{cpu4:.0f} CPU-h; documents `results/RESULT_phase4_track{{A,B,D,R}}.md`; code and logs under `phase4/`.  No rank-22 scheme was found; the phase produced one reframing and several exact exclusions.

### 13.1 The external fact and its consequences (`RESULT_phase4_trackD.md`)
Tomar (arXiv 2610.11823, 8 Oct 2026; Lean-verified, ≈478,000 vCPU-h) proved R_F2(⟨3,3,3⟩) = 23, hence R_Z = 23: no rank-22 scheme with integer (or odd-denominator) coefficients exists.  Open: F_3, Q, C.  Reduction lemma (track D): a rational rank-22 scheme has an even denominator in every gauge (it is 2-adically singular); for every odd prime p not dividing its denominators it reduces to a rank-22 scheme over F_p; its leading 2-adic level is a non-trivial F_2-syzygy of rank-one tensors; its support is still ≥ 87.  The 138 is the one known scheme with this structure: pole orders 3/2/1/0 on 5/10/3/5 products, leading level {{3, 5, 6, 11, 19}} forming two mod-2 collision groups.  Consequence: every ±1/ternary/mod-2 rank-22 search ever run was searching an empty set; the live questions are mod 3, 5, 7 and Z[1/2].

### 13.2 Track A — symmetric rank-22 exact search over F_3, F_5 (`RESULT_phase4_trackA.md`)
New general encoder (`symsat.py`: any rank, prime and orbit structure; solver-chosen stabiliser scalars; identities on orbit representatives; loss-free symmetry breaking only).  Gates: planted BILR cyclic schemes and the planted 138 accepted and reproduced; unplanted rank-23 finds (cyclic f = 2; mirror class 4) timed out at 2 h, so the instrument is "unable to find"; the literal soundness gate (flipped bit, unplanted, rank 23) was undecided at 2 h — soundness rests on the planted-plus-flip test (UNSAT in 3 s) and eight planted/partially-freed S3 checks.  Rank-22 instances: {cA.group(1)} plain runs ({nUA} distinct (p, class) UNSAT, {nTA} open) plus one complete 511-cube cube-and-conquer; {cpuA:.1f} worker-hours.  **Theorems over F_3:** no Z3-cyclic rank-22 scheme with f = 19 or 22 fixed products; no S3-symmetric rank-22 scheme with f = 16 fixed products (all 18 orbit-type/involution-class pairs); plus the individual UNSAT types listed there.  Over F_5 only f = 22 (trivially; a sum of cubes is symmetric).  Open: cyclic f ∈ {{1,4,7,10,13,16}}, every mirror class (all timed out at 30 min with s = 8; smaller s not run), p = 5 almost entirely.  Hensel-lift pipeline validated on the 138 (mod 3 and mod 5 → exact Z[1/2] scheme) but never needed.

### 13.3 Track B — flip-graph rank reduction over F_3, F_5, F_7 (`RESULT_phase4_trackB.md`)
Walker `flipgfp2.c` (flips, reductions after every move, bounded plus-excursions to rank 24).  Gates: schoolbook → 23 in 7/10 seeds at 4 M moves (0/10 at 200 k: the per-start budget is 2–16× shorter than a full descent); planted split recovered 50/50; 0 validity failures in all end states.  Main run: all {hks:,} HKS schemes mod 3 at 200,000 moves each, 14 other schemes × 10 seeds at p = 3, 5, 7; depth launches at 4 M moves (140 non-HKS walks, 303 one-per-HKS-class walks).  **Grand total {walksB} walks, {movesB} moves, {cpuB:.1f} CPU-h: minimum rank 23 in every walk**; 1.6 M reductions fired, every one a 24→23 return.  Structural finding: mod 3 the published schemes split into large flip components (Smirnov, Lane A, c235e, C01, both 142s, two BILR: 0.5–1.7 M distinct rank-23 schemes in 4 M moves) and tiny ones — Laderman is an isolated vertex, the 138's component has ≈1,100 states at 200 k moves (median 5 k at 4 M).  Near-reduction pairs (≈2.4 per state) are ubiquitous and not predictive.  Reachability within a budget, not exhaustiveness.

### 13.4 Track R — rank-rigidity certificates (`RESULT_phase4_trackR.md`)
For each of 15 known schemes and each m-subset of products, the residual's flattening ranks (exact, Gram determinants over Z) decide whether a rank-22 scheme can share the other 23 − m products; survivors go to exact SAT mod p.  Gates passed (planted SAT verified; refuted subsets UNSAT).  **Exact over C: no rank-22 decomposition shares ≥ 20 rank-one terms with any of the 15 schemes (m ≤ 3: all {sum(1 for _ in range(1))*0 or 'C(23,m)'} subsets refuted by flattening).  Mod 3 (hence for Z[1/2] and Z_(3) schemes): none shares ≥ 19 ({m4open} surviving 4-subsets, all UNSAT mod 3 and mod 5).**  m = 5 mod 3: complete for 9 of 15 schemes; {nTR} subsets open (TIMEOUT at 900 s) for {m5open}.  Solver decisions: {nUR} UNSAT, {nSR} SAT, {nTR} TIMEOUT; {cpuR:.1f} CPU-h.  m = 6, 7 flattening counts tabulated; survivors not solved.

### 13.5 What phase 4 changes in the synthesis
Proven: rank 22 is impossible over F_2 and Z (external); over F_3 it is impossible with the symmetric structures listed in 13.2; over C it is impossible within 3 products of any known scheme, over F_3 within 4.  Observed: no rank reduction in 5.3 × 10^9 flip moves mod 3/5/7; the mod-3 flip graph of the known schemes is fragmented, with Laderman isolated.  Redirected: any future rank-22 search must target 2-adically singular schemes over Q, i.e. work mod odd primes and lift into Z[1/2]; track D §4 sketches a shadow-first streamliner.  Unchanged: the hill's rank-23 support race, the submission recommendation, and the open items of §12.

"""
R2=R.replace('## Appendix A. Run ledger', sec13+'## Appendix A. Run ledger',1)
R2=R2.replace('phase 3 (§12) added 19 October 2026**','phase 3 (§12) added 19 October 2026; phase 4 (§13, rank 22) added 20 October 2026**',1)
led=f"""| S38 | Phase 4 literature + reduction lemma (track D) | — | F_2/Z rank = 23 (Tomar); rational 22 must be 2-adically singular; 138's 2-adic levels | RESULT_phase4_trackD.md |
| S39 | Phase 4 track A: symmetric rank-22 SAT over F_3/F_5 | {cpuA:.1f} CPU-h | {nUA} classes UNSAT (cyclic f=19,22; all S3 with f=16; others), {nTA} open; no SAT | RESULT_phase4_trackA.md, phase4/logs/trackA_log.jsonl |
| S40 | Phase 4 track B: flip-graph rank reduction mod 3/5/7 | {cpuB:.1f} CPU-h | {walksB} walks, {movesB} moves, min rank 23 everywhere | RESULT_phase4_trackB.md, phase4/logs/trackB_* |
| S41 | Phase 4 track R: rank-rigidity certificates, 15 schemes | {cpuR:.1f} CPU-h | no rank-22 shares ≥20 products (over C) / ≥19 (mod 3) with any known scheme; m=5 mod 3 {nUR} UNSAT, {nTR} open | RESULT_phase4_trackR.md, phase4/logs/trackR_log.jsonl |
"""
ia=R2.find('## Appendix A. Run ledger'); ib=R2.find('## Appendix B'); seg=R2[ia:ib]; lines=seg.rstrip('\n').split('\n'); last=max(i for i,l in enumerate(lines) if l.startswith('| S')); lines.insert(last+1,led.rstrip('\n')); R2=R2[:ia]+'\n'.join(lines)+'\n\n'+R2[ib:]
open(os.path.join(root,'reports','REPORT.md'),'w',encoding='utf-8').write(R2)
S=open(os.path.join(root,'results','ALL_EFFORTS_SUMMARY.md'),encoding='utf-8').read()
anchor=[l for l in S.splitlines() if l.startswith('| S37 ')][0]
S2=S.replace(anchor, anchor+f"""
| S38 | This session (phase 4, track D) | Rank-22 reduction lemma + 2-adic analysis of the 138 | F_2/Z rank = 23 (Tomar 2026); rational 22 needs even denominators; shadows mod odd p | — |
| S39 | This session (phase 4, track A) | Symmetric rank-22 exact SAT over F_3/F_5 | {nUA} symmetry classes excluded (no S3 with f=16, no cyclic f=19/22 over F_3); {nTA} open; no SAT | — |
| S40 | This session (phase 4, track B) | Flip-graph rank reduction mod 3/5/7 from 17,390 schemes | {walksB} walks / {movesB} moves; min rank 23 everywhere; Laderman isolated mod 3 | — |
| S41 | This session (phase 4, track R) | Rank-rigidity certificates around 15 schemes | no rank-22 within 3 products (over C) / 4 products (mod 3) of any known scheme | — |""",1)
S2+="\n## Rank 22 (phase 4)\nImpossible over F_2 and Z (Tomar, arXiv 2610.11823).  Over F_3: impossible with the symmetric structures of S39; impossible within 4 products of any known scheme (S41).  Over C: impossible within 3 products of any known scheme.  No reduction found in 5.3 × 10^9 flip moves (S40).  Open over F_3, Q, C in general.\n"
open(os.path.join(root,'results','ALL_EFFORTS_SUMMARY.md'),'w',encoding='utf-8').write(S2)
blog=f"""# Part 9 — Phase 4: rank 22

*Addendum, 20 October 2026.*

The hill scores rank before support, so the real prize was always a 22-multiplication scheme — an open problem since Laderman's 23 in 1976.  The user asked us to try.  Before writing a line of code we checked the literature, and the ground had moved.

## The ground moved
In 2026 the lower bound over the two-element field rose month by month — 20, 21, 22 — and on 8 October Tomar proved that the F₂-rank is exactly 23 (Lean-verified, ≈478,000 processor-hours).  Because any integer scheme reduces mod 2, **no rank-22 scheme with integer coefficients exists.**  Every ±1 search, every mod-2 flip graph, every "ternary" campaign that ever hunted a 22 was hunting in an empty set.  What survives is strange and specific: a rank-22 scheme over the rationals, if there is one, must contain a coefficient with an even denominator.  It cannot be seen mod 2.  Its shadows live mod 3, mod 5, mod 7 — and the one known scheme with that 2-adic shape is our own 138, whose coefficients run from 1/8 to 4.  So phase 4 worked only at odd primes, and treated the 138's ring Z[1/2] as the target.

## What we could prove on one desktop
*Symmetry.*  A general symmetric-SAT encoder (any rank, any prime, any orbit structure) decided {nUA} symmetry classes at rank 22: over F₃ there is no cyclically symmetric rank-22 scheme with 19 or 22 fixed products, and no S₃-symmetric one with 16 fixed products — every orbit type, both involution classes, one of them needing a complete 511-cube split.  {nTA} classes, including all the mirror symmetries and almost everything mod 5, timed out and stay open.  The instrument could not re-find rank-23 schemes unplanted in two hours, so these are UNSAT-only results, resting on planted checks.

*Rigidity.*  Around each of the 15 known rank-23 schemes we asked, for every set of m removed products, whether the leftover tensor could be rebuilt from m − 1.  Flattening ranks — exact integer arithmetic — refute every subset with m ≤ 3: **no rank-22 decomposition over the complex numbers shares 20 or more of its terms with any known scheme.**  The surviving 4-subsets all fail mod 3 and mod 5: within four products, nothing mod 3 either.  At five products the certificate is complete mod 3 for nine of the fifteen schemes.

## What we could only search
Flip graphs mod 3, 5 and 7 from all 17,376 published schemes and our own: {walksB} walks, {movesB} moves, reductions attempted after every single move — the rank never dropped below 23.  Along the way the walker mapped something no one had bothered to record: mod 3, the published schemes live in very different places.  Smirnov's family and the HKS schemes sit in components with over a million rank-23 neighbours; Laderman's original scheme is an isolated vertex; the 138 sits in a component of about a thousand.

## Where it stands
No 22.  Three true things that were not written down before: the shape any rational 22 must have (2-adically singular, with a mod-2 syzygy at its leading level), a list of symmetric structures it cannot have over F₃, and a proof that it lives at least four products away from everything known.  The honest summary of fifty years and this week: if a rank-22 scheme exists, it is not a small change to anything anyone has found, and it is not an integer scheme.

![Track B: minimum rank and component sizes](../figures/fig9_trackB_distributions.png)
"""
open(os.path.join(root,'blog','10_phase4.md'),'w',encoding='utf-8').write(blog)
B=open(os.path.join(root,'blog','index.md'),encoding='utf-8').read()
B2=B.replace('and [Part 8 — Phase 3: proving things instead of finding them](09_phase3.md).','[Part 8 — Phase 3: proving things instead of finding them](09_phase3.md), and [Part 9 — Phase 4: rank 22](10_phase4.md).',1); assert B2!=B
open(os.path.join(root,'blog','index.md'),'w',encoding='utf-8').write(B2)
RD0=open(os.path.join(root,'README.md'),encoding='utf-8').read()
tot=re.search(r'≈([\d,]+) logged CPU-hours',RD0).group(1); newtot=int(round(int(tot.replace(',',''))+cpu4,-1))
RD1=RD0.replace(f'three phases, 4–19 October 2026, ≈{tot} logged CPU-hours',f'four phases, 4–20 October 2026, ≈{newtot:,} logged CPU-hours',1)
RD1=RD1.replace('and drat-trim-checked proofs for a sample of the certificates are documented.','drat-trim-checked proofs for a sample of the certificates, and (phase 4) exact exclusions for rank 22 over F_3 and near the known schemes are documented.  Rank 22 is impossible over F_2 and Z (Tomar, Oct 2026); it remains open over F_3, Q, C.',1)
RD1=RD1.replace('- `blog/08_phase2.md` — the phase-2 narrative; `blog/09_phase3.md` — the phase-3 narrative (REPORT §12).','- `blog/08_phase2.md` — the phase-2 narrative; `blog/09_phase3.md` — phase 3 (REPORT §12); `blog/10_phase4.md` — phase 4, rank 22 (REPORT §13).\n- `results/RESULT_phase4_trackD.md` (reduction lemma), `_trackA.md` (symmetric rank-22 SAT), `_trackB.md` (flip-graph rank reduction), `_trackR.md` (rank-rigidity certificates); `prereg/PREREG_phase4.md`.',1)
RD1=RD1.replace('- `figures/` — Figures 1–8 (PNG, 300 dpi) used by the report and blog.','- `figures/` — Figures 1–10 (PNG, 300 dpi) used by the report and blog.',1)
m=re.search(r'\| `phase3/` \|[^\n]*\n',RD1); RD1=RD1[:m.end()]+"| `phase4/` | rank-22 phase: `code/trackA/` (symmetric encoder `symsat.py`, `mm3group.py`, `hensel.py`), `code/trackB/` (`flipgfp2.c`, `tbcommon.py`), `code/trackR/` (`rfilter.py`, `rworker.py`); `logs/` (track A instance log, track B per-start CSVs and summary, track R log and filter outputs); `runs/` (track A and B run bundles) |\n"+RD1[m.end():]
assert RD1!=RD0
open(os.path.join(root,'README.md'),'w',encoding='utf-8').write(RD1)
# manifest
rows=[]
for dp,dn,fn in os.walk(root):
    for f in fn:
        rel=os.path.relpath(os.path.join(dp,f),root).replace('\\','/')
        if rel=='MANIFEST.md': continue
        p=os.path.join(dp,f); rows.append((rel,os.path.getsize(p),hashlib.sha256(open(p,'rb').read()).hexdigest()[:16]))
rows.sort()
man=f"# MANIFEST\n\nGenerated {time.strftime('%Y-%m-%d %H:%M')}. {len(rows)+1} files. Columns: path, bytes, sha256 (first 16 hex).\n\n| path | bytes | sha256[:16] |\n|---|---|---|\n"+''.join(f"| `{f}` | {n:,} | `{h}` |\n" for f,n,h in rows)
open(os.path.join(root,'MANIFEST.md'),'w',encoding='utf-8').write(man)
print('files',len(rows)+1,'cpu4',round(cpu4,1),'newtot',newtot)
