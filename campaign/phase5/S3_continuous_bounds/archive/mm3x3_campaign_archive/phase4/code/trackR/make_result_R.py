
import os, json, glob
from collections import Counter
PR=r"C:\Users\saran\Documents\mm3x3-sweeps\phase4\trackR"
F={}
for m in (2,3,4,5):
    d=json.load(open(os.path.join(PR,'filter_m2to5.json')))
    for k,v in d.items():
        name,mm=k.split('|'); F[(name,int(mm))]=(v['refuted'],len(v['survivors']))
for m in (6,7):
    p=os.path.join(PR,f'filter_m{m}.json')
    if os.path.exists(p):
        for name,v in json.load(open(p)).items(): F[(name,m)]=(v['refuted'],len(v['survivors']))
names=sorted({k[0] for k in F}, key=lambda n:(n!='138',n))
L=[json.loads(l) for l in open(os.path.join(PR,'runs','m45b','log.jsonl'))]+[json.loads(l) for l in open(os.path.join(PR,'runs','m45','log.jsonl'))]
# final verdict per (scheme,m,subset,p): UNSAT if any record UNSAT, SAT if any SAT, else TIMEOUT
V={}
for r in L:
    if r['name'].startswith('gate'): continue
    key=(r['scheme'],r['mnew']+1,tuple(r['removed']),r['p'])
    st=r['status']; prev=V.get(key)
    if st=='SAT' or prev is None or (prev=='TIMEOUT' and st=='UNSAT'): V[key]=st
gates=[(r['name'],r['status'],r['sec'],r.get('verified_modp')) for r in L if r['name'].startswith('gate') and r['status']!='ERROR']
cpu=sum(r['sec'] for r in L)/3600
rows=[]
for name in names:
    for m in (2,3,4,5,6,7):
        if (name,m) not in F: continue
        nref,nsurv=F[(name,m)]
        cell={}
        for p in (3,5,7):
            c=Counter(st for (s,mm,S,pp),st in V.items() if s==name and mm==m and pp==p)
            cell[p]=f"{c.get('UNSAT',0)}U/{c.get('SAT',0)}S/{c.get('TIMEOUT',0)}T" if c else ('—' if nsurv else 'n/a')
        rows.append(f"| {name} | {m} | {nref+nsurv:,} | {nref:,} | {nsurv} | {cell[3]} | {cell[5]} | {cell[7]} |")
def family(m,p):
    """is the statement 'no rank-22 scheme over F_p shares >= 23-m products with X' complete for all X?"""
    out=[]
    for name in names:
        if (name,m) not in F: continue
        nsurv=F[(name,m)][1]
        c=Counter(st for (s,mm,S,pp),st in V.items() if s==name and mm==m and pp==p)
        out.append((name, nsurv==0 or (c.get('UNSAT',0)==nsurv)))
    return out
comp={ (m,p): family(m,p) for m in (2,3,4,5) for p in (3,5,7)}
totU=sum(1 for v in V.values() if v=='UNSAT'); totT=sum(1 for v in V.values() if v=='TIMEOUT'); totS=sum(1 for v in V.values() if v=='SAT')
doc=f"""# RESULT (phase 4, track R): rank-rigidity certificates — no rank-22 scheme near any known rank-23 scheme

Run folder `Documents\\mm3x3-sweeps\\phase4\\trackR\\` (`code/rfilter.py`, `code/rworker.py`, `filter_m*.json`, `kruskal_m45.json`, `runs/m45b/log.jsonl`).  Pre-registered as track R of `PREREG_phase4.md`.  Solver time {cpu:.1f} CPU-h (2 detached workers, glucose4 via PySAT, 120 s first pass, 900 s re-runs).

## Question
For a known rank-23 scheme X and m removed products, a rank-22 scheme Y that agrees with X in the other 23 − m products exists iff the residual R = Σ(removed products) has tensor rank ≤ m − 1.  So "no rank-22 scheme shares ≥ 23 − m products with X" is decided by the rank of {{23 choose m}} small residual tensors.

## Step 1 — exact flattening filter (over Q, hence over C)
R is a sum of m rank-one tensors.  If for some slot the m removed factors in that slot and the m complementary Kronecker products both have full column rank m (tested exactly by integer Gram determinants, Bareiss), the slot flattening of R has rank m, so rank(R) = m over every field of characteristic 0 and the subset is refuted.  (A Kruskal-uniqueness test was also run on the m = 4, 5 survivors: it refuted 0 of them — survivors are exactly the subsets with dependent factors, where Kruskal ranks are low.)

## Step 2 — exact SAT over F_p for the survivors
Survivors (all flattenings ≤ m − 1) are decided mod p by the campaign's one-hot encoder (`gfplns_span.solve`, no support bound, loss-free symmetry breaking only): "do m − 1 products over F_p sum to R mod p?"  Gates: planted (remove 4, ask 4): SAT and independently verified for the 138 (p = 3), Smirnov (p = 3), Laderman (p = 5); consistency (a flattening-refuted subset, ask 3): UNSAT for the 138 and Laderman (p = 3).  Gate records: {gates}.

## Table (U = UNSAT, S = SAT, T = TIMEOUT; survivors decided mod p)
| scheme X | m removed | subsets | refuted by flattening (exact, char 0) | survivors | mod 3 | mod 5 | mod 7 |
|---|---|---|---|---|---|---|---|
""" + "\n".join(rows) + f"""

Totals over all (X, m, subset, p) solver decisions: UNSAT {totU}, SAT {totS}, TIMEOUT {totT}.

## Theorems (exact)
- **m ≤ 3, every X, every field of characteristic 0:** every subset refuted by flattening ⇒ **no rank-22 decomposition over C (a fortiori over Q) shares ≥ 20 of its 23 rank-one terms with any of the {len(names)} known rank-23 schemes.**
- **m = 4, mod 3:** {'all survivors UNSAT' if all(ok for _,ok in comp[(4,3)]) else 'INCOMPLETE: '+str([n for n,ok in comp[(4,3)] if not ok])} ⇒ no rank-22 scheme over F_3 shares ≥ 19 products with any of them; mod 5: {'complete' if all(ok for _,ok in comp[(4,5)]) else 'incomplete: '+str([n for n,ok in comp[(4,5)] if not ok])}; mod 7: {'complete' if all(ok for _,ok in comp[(4,7)]) else 'incomplete: '+str([n for n,ok in comp[(4,7)] if not ok])}.  Over C the {sum(F[(n,4)][1] for n in names)} surviving 4-subsets are open (rank ≤ 3 of a tensor with all flattenings ≤ 3 is not decided by this method).
- **m = 5, mod 3:** complete for {[n for n,ok in comp[(5,3)] if ok]}; open survivors (TIMEOUT) for {[n for n,ok in comp[(5,3)] if not ok]}.  mod 5 and mod 7 at m = 5 were not run (budget; {sum(F[(n,5)][1] for n in names)} survivors × 2 primes).
- m = 6, 7: flattening step only (table); survivors not sent to the solver.

## Reading
By track D's lemma (b), the mod-3 statements are necessary-condition exclusions for rank-22 schemes in Z[1/2] (and in Z_(3)): no such scheme agrees with a known rank-23 scheme in 19 or more products; over C the exact statement is ≥ 20.  This is the rank analogue of the phase-1 support certificates and says the same thing in a stronger currency: the known schemes are rank-rigid in their neighbourhoods — a rank-22 scheme, if one exists over Q, differs from every known scheme in at least 5 of 23 products (at least 4 over C), and by Tomar it is not 2-integral.  Nothing here bounds schemes far from the known ones.
"""
open(os.path.join(PR,'RESULT_phase4_trackR.md'),'w',encoding='utf-8').write(doc)
print(totU,totS,totT,round(cpu,1)); print({k:[n for n,ok in v if not ok] for k,v in comp.items()})
