
# Assemble hpc/ inside the campaign archive: every open computation packaged with code, job generators, SLURM templates and a runbook.
import os, re, json, glob, shutil, tarfile, time, itertools
root=r"C:\Users\saran\Documents\mm3x3-sweeps\archive_work\mm3x3_campaign_archive"
P5=r"C:\Users\saran\Documents\mm3x3-sweeps\phase5"; P6=r"C:\Users\saran\Documents\mm3x3-sweeps\phase6"; P4=r"C:\Users\saran\Documents\mm3x3-sweeps\phase4"
HPC=os.path.join(root,'hpc')
if os.path.isdir(HPC):
    keep_tools=os.path.join(HPC,'tools','dumpshim.py'); _shim=open(keep_tools,encoding='utf-8').read() if os.path.exists(keep_tools) else None
    shutil.rmtree(HPC)
else: _shim=None
for d in ['tools','env','jobs','common','docs','data']: os.makedirs(os.path.join(HPC,d),exist_ok=True)
if _shim: open(os.path.join(HPC,'tools','dumpshim.py'),'w',encoding='utf-8').write(_shim)
def cp(src,dst_rel):
    dst=os.path.join(HPC,dst_rel); os.makedirs(os.path.dirname(dst),exist_ok=True); shutil.copy2(src,dst); return dst
# ---------------- common code ----------------
SY=os.path.join(P6,'sym_irreducible'); S2=glob.glob(os.path.join(P5,'S2_*','src'))[0]; S1=os.path.join(P5,'S1_exact')
TA=os.path.join(root,'phase4','code','trackA'); TR=os.path.join(root,'phase4','code','trackR'); TP=os.path.join(root,'phase3','code','trackP'); TB=os.path.join(root,'phase4','code','trackB')
common=[(os.path.join(SY,f),f) for f in ['linsat.py','linworker.py','sym_s4.py','s4lib.py','queue_driver.py']]
common+=[(os.path.join(TA,f),f) for f in ['symsat.py','mm3group.py','hensel.py','symworker.py','driver.py','verify_scheme.py','kinit.py'] if os.path.exists(os.path.join(TA,f))]
common+=[(os.path.join(TR,f),f) for f in ['gfplns_span.py','lns.py','rfilter.py','rworker900.py']]
common+=[(os.path.join(TP,f),f) for f in ['ccworker.py','ccdriver2.py','pworker.py','drat-trim_patched.c','gf3lns_span.py','gfpbbsym.py','cyc3sat.py','m5pworker.py','verify_candidate.py']]
common+=[(os.path.join(TB,'flipgfp2.c'),'flipgfp2.c')]
common+=[(os.path.join(S2,f),f) for f in ['flipbfs_dy.c','flipx3.c','flipxd.c','rebuild_worker.py','verify.py'] if os.path.exists(os.path.join(S2,f))]
common+=[(os.path.join(P6,f),f) for f in ['flipbfs.c','flipbfs_exc.c','flipbfs_plus.c','drv_census.py','gl3equiv.py','classify139b.py','rebuild4_sweep.py']]
common+=[(os.path.join(P6,'z13_orbit',f),f) for f in ['z13_orbit.py','z13_all_embeddings.py']]
common+=[(os.path.join(P6,'cc_sym',f),'cc_'+f) for f in ['ccube.py','ccdriver.py']]
common+=[(os.path.join(root,'code',f),f) for f in ['symdescent.py','chain.py','flipgf3.c','sweep45.py','sweep5.py','m5worker.py']]
for s,d in common:
    if os.path.exists(s): cp(s,os.path.join('common',d))
    else: print('MISSING',s)
# data: schemes + census jobs + HKS reps tar
for f in glob.glob(os.path.join(root,'data','schemes','*')): cp(f,os.path.join('data','schemes',os.path.basename(f)))
for f in glob.glob(os.path.join(root,'data','cyclic_bilr_*.txt')): cp(f,os.path.join('data',os.path.basename(f)))
cp(os.path.join(P6,'census','jobs.json'),'data/census_jobs.json')
for f in glob.glob(os.path.join(root,'data','schemes','*.txt')): cp(f,os.path.join('data',os.path.basename(f))); cp(os.path.join(P5,'M5_dyadic','s138_exact.txt'),'data/schemes/s138_exact_dyadic.txt')
with tarfile.open(os.path.join(HPC,'data','hks_class_reps_303.tgz'),'w:gz') as tf:
    for f in glob.glob(os.path.join(P5,'M7_hks_portfolio','reps','*.txt')): tf.add(f,arcname=os.path.basename(f))
# ---------------- env ----------------
open(os.path.join(HPC,'env','environment.yml'),'w').write("""name: mm3x3
channels: [conda-forge]
dependencies:
  - python=3.11
  - numpy
  - scipy
  - sympy
  - psutil
  - pip
  - gcc_linux-64   # or use the system gcc/module
  - pip:
      - python-sat[pblib,aiger]   # provides cadical153 / glucose4 used by every worker
      - ortools                   # only for cpsat_dyadic.py (optional)
""")
open(os.path.join(HPC,'env','build.sh'),'w',newline='\n').write("""#!/bin/bash
# Build the C tools (Linux/gcc). Run from hpc/env.  All tools are single-threaded; -O3 is enough.
set -e; cd "$(dirname "$0")/../common"; mkdir -p ../bin
for t in flipbfs flipbfs_exc flipbfs_plus flipbfs_dy flipx3 flipxd flipgfp2 flipgf3; do gcc -O3 -march=native -o ../bin/$t $t.c -lm && echo built $t; done
gcc -O2 -o ../bin/drat-trim drat-trim_patched.c && echo built drat-trim
echo "pysat check:"; python -c "from pysat.solvers import Solver; s=Solver(name='cadical153',bootstrap_with=[[1,2],[-1]]); print('cadical153 ok', s.solve()); s.delete()"
""")
# ---------------- tools ----------------
open(os.path.join(HPC,'tools','export_rebuild_cnf.py'),'w').write('''"""export_rebuild_cnf.py scheme.txt "i,j,k,l" budget out.cnf  -- DIMACS for one exact mod-3 rebuild instance (free the listed products of a
rank-23 scheme, keep the rest, total support <= budget) using the campaign's gf3lns_span encoder; for kissat/cadical/cube-and-conquer.
SAT models should be decoded by running common/rebuild_worker.py on the same instance with pysat (seconds) rather than by hand."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'common'))
import gf3lns_span as G
out = sys.argv[4]
class Rec:
    def __init__(self, name=None, bootstrap_with=None): self.C = [list(c) for c in bootstrap_with]
    def __enter__(self): return self
    def __exit__(self, *a): pass
    def solve(self, **kw):
        nv = max(abs(l) for c in self.C for l in c)
        with open(out, 'w') as f:
            f.write(f'p cnf {nv} {len(self.C)}\\n'); [f.write(' '.join(map(str, c)) + ' 0\\n') for c in self.C]
        print('wrote', out, nv, 'vars', len(self.C), 'clauses'); return False
    def get_model(self): return None
    def accum_stats(self): return {}
G.Solver = Rec
S = G.load3(sys.argv[1]); idx = sorted(int(x) for x in sys.argv[2].split(',')); budget = int(sys.argv[3])
fixed = [S[i] for i in range(len(S)) if i not in idx]
G.solve(fixed, len(idx), budget - G.sup(fixed))
''')
open(os.path.join(HPC,'tools','decode_linsat_model.py'),'w').write('''"""decode_linsat_model.py job.json model.txt -- decode a DIMACS model (kissat/cadical 'v' lines or one literal per line) of a CNF exported
from a linsat job (dumpshim) back into a scheme; verifies all Brent identities mod p and writes job_out.scheme.txt."""
import sys, os, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'common'))
import linsat
job = json.load(open(sys.argv[1])); enc = linsat.Encoder(job['spec'])
lits = []
for line in open(sys.argv[2]):
    toks = line.split()
    if not toks: continue
    if toks[0] == 'v': toks = toks[1:]
    try: lits += [int(t) for t in toks]
    except ValueError: continue
model = [l for l in lits if l != 0]
rows = enc.decode(model); ring = job['spec']['ring']
bad = linsat.check_rows(rows, ring, None, job['spec'].get('flip', []))
print('violations mod', ring, ':', bad, ' support', sum(1 for r in rows for v in r if v))
open(os.path.splitext(sys.argv[2])[0] + '.scheme.txt', 'w').write(f"{len(rows)}\\n" + "".join(" ".join(str(v if v < 2 else -1) for v in r) + "\\n" for r in rows))
''')
open(os.path.join(HPC,'tools','verify_scheme.py'),'w').write('''"""verify_scheme.py scheme.txt [p] -- independent check of all 729 Brent identities, exactly over Q (entries may be a/b) or mod p.
Scheme file: first line = number of products r, then r lines of 27 entries (u[9] v[9] w[9]; u index 3*row+col of A, v of B, w index 3*col+row of C)."""
import sys
from fractions import Fraction
L = open(sys.argv[1]).read().split('\\n'); r = int(L[0]); p = int(sys.argv[2]) if len(sys.argv) > 2 else None
rows = [[Fraction(x) for x in L[1 + i].split()] for i in range(r)]
bad = 0
for i in range(9):
    for j in range(9):
        for k in range(9):
            s = sum(q[i] * q[9 + j] * q[18 + k] for q in rows); t = int(i % 3 == j // 3 and j % 3 == k // 3 and k % 3 == i // 3)
            if p is None:
                if s != t: bad += 1
            else:
                assert all(q.denominator % p for q in (s,)), 'denominator divisible by p'
                if (s.numerator * pow(s.denominator, -1, p) - t) % p: bad += 1
print('rank', r, 'support', sum(1 for q in rows for x in q if x), 'violations', bad, '(exact over Q)' if p is None else f'(mod {p})')
''')
# ---------------- jobs ----------------
J=lambda n: os.makedirs(os.path.join(HPC,'jobs',n),exist_ok=True) or os.path.join(HPC,'jobs',n)
sb=lambda name,arr,cpus,mem,hours,body: f"""#!/bin/bash
#SBATCH -J {name}
#SBATCH -a {arr}
#SBATCH -c {cpus}
#SBATCH --mem={mem}
#SBATCH -t {hours}:00:00
#SBATCH -o logs/%x_%a.out
# Edit partition/account for your site. Assumes `conda activate mm3x3` and hpc/env/build.sh already run.
set -e; cd "$(dirname "$0")"; mkdir -p logs
{body}
"""
# J1: symmetric rank-22 instances (10 S4 + 34 track A p=3 + 8 p=5 timeouts)
d=J('J1_symmetric_rank22'); os.makedirs(os.path.join(d,'s4_jobs'),exist_ok=True); os.makedirs(os.path.join(d,'trackA_jobs'),exist_ok=True)
s4open=[n for n in open(os.path.join(SY,'queue.txt')).read().split() ]+['m26_Z3_conjJ3_f1','m26_Z3_conjJ3_f4','m26_Z3_leftJ3_f1','m26_Z3_leftJ3_f4']
s4open=[n for n in dict.fromkeys(s4open) if n!='m92_Z13_singer_13-1x9']   # Z13 is decided (RESULT_phase6 §5e)
for n in s4open:
    j=json.load(open(os.path.join(SY,'runs',n,'job.json'))); j['out']=f'results/{n}.json'; j['wall']=7*24*3600; j.pop('job',None)
    json.dump(j,open(os.path.join(d,'s4_jobs',n+'.json'),'w'))
tf=tarfile.open(os.path.join(root,'phase4','runs','phase4_trackA_run.tgz'))
LA=[json.loads(l) for l in open(os.path.join(root,'phase4','logs','trackA_log.jsonl')) if l.strip()]
toA=sorted({r['name'] for r in LA if r.get('status')=='TIMEOUT' and not r.get('planted') and 'gate' not in r['name'] and 'plant' not in r['name']})
nA=0
for m in tf.getmembers():
    base=os.path.basename(m.name)
    if base.endswith('.job.json') and base[:-9] in toA:
        jd=json.loads(tf.extractfile(m).read()); jd['out_dir']='results'; jd['wall']=7*24*3600; json.dump(jd,open(os.path.join(d,'trackA_jobs',base),'w')); nA+=1
open(os.path.join(d,'README.md'),'w',encoding='utf-8').write(f"""# J1 — symmetric rank-22 instances over F_3 / F_5 that no desktop budget decided
{len(s4open)} slice-S4 instances (non-monomial symmetries: J3 conjugation/left action, Z3×Z3, Z4, Z8; 4 h CaDiCaL TIMEOUT each; the Z13 one is
excluded by theorem, RESULT_phase6 §5e) in `s4_jobs/` (linsat format, run with `common/linworker.py job.json`), and {nA} track-A classes
(cyclic f ∈ {{1,…,16}}, all mirror classes; 30 min TIMEOUT) in `trackA_jobs/` (symsat format, run with `common/symworker.py job.json`).
Measured: 19–57 k variables, 77–616 k clauses; none decided at 4 h / 30 min on one core.  Two routes:
1. Long single-solver runs: `sbatch run_linsat.sbatch` / `sbatch run_symsat.sbatch` (7-day walls; results in `results/`).  Cost ≤ {len(s4open)+nA} × 168 core-h.
2. Cube-and-conquer with native solvers: export DIMACS with `python ../../tools/dumpshim.py OUT.cnf ../../common/linworker.py job.json`
   (or symworker.py), then `march_cu OUT.cnf -o cubes.icnf` and conquer with `cadical`/`kissat` per cube (paracooba or a SLURM array).
   Our own single-factor cubes did NOT help (RESULT_phase6 §5e); use lookahead splitting.  Decode SAT models with `tools/decode_linsat_model.py`
   and verify with `tools/verify_scheme.py scheme.txt 3`.
Reading: UNSAT closes the class over F_3 (hence over Z[1/2] and Z_(3)); SAT = a rank-22 scheme over F_3 → Hensel-lift with `common/hensel.py` (if it
lifts to Z[1/2] with small coefficients it is a rational rank-22 scheme — the campaign's 100-point outcome).  TIMEOUT is never read as UNSAT.
""")
open(os.path.join(d,'run_linsat.sbatch'),'w',newline='\n').write(sb('sym22_linsat',f'0-{len(s4open)-1}',1,'8G',168,f"""JOBS=( $(ls s4_jobs/*.json) ); J=${{JOBS[$SLURM_ARRAY_TASK_ID]}}; mkdir -p results
python ../../common/linworker.py $J"""))
open(os.path.join(d,'run_symsat.sbatch'),'w',newline='\n').write(sb('sym22_symsat',f'0-{max(nA-1,0)}',1,'8G',168,f"""JOBS=( $(ls trackA_jobs/*.job.json) ); J=${{JOBS[$SLURM_ARRAY_TASK_ID]}}; mkdir -p results
# symworker.py expects the job json path; edit 'wall' inside the json if your scheduler wall differs
python ../../common/symworker.py $J"""))
# J2: dyadic BFS closures
d=J('J2_dyadic_bfs_closure')
open(os.path.join(d,'README.md'),'w',encoding='utf-8').write("""# J2 — exact Z[1/2] flip-graph closures (the first thing to run on a big-memory node)
Tool: `common/flipbfs_dy.c` (env DEN=8 CAPN=64: coefficients n/8 with |n| ≤ 64).  Usage: `flipbfs_dy start.txt outdir CAP MAXS [target]`.
Memory: 2.6 KB per state (MAXS states are pre-allocated) + 100 MB hash.  Measured from Smirnov's 139: cap 143 → 30,387 states; cap 144 → 900,515 states
(CLOSED, 48 min, no 138); cap 145 → >1.5 M (truncated at our 4 GB).  Growth ≈ ×3–4 per unit of cap, so: cap 145 ≈ 4 M states / 10 GB / ~3 h;
cap 146 ≈ 12 M / 32 GB / ~10 h; cap 147 ≈ 40 M / 105 GB / ~1.5 d; cap 148 ≈ 120 M / 320 GB (needs the hash HBITS raised to 28 in the source).
Runs (edit MAXS to fit the node): from Smirnov (`data/schemes/smirnov.txt`) and from the 138 (`data/schemes/s138_exact_dyadic.txt`), caps 145–148, target = the other.
Question answered: is the 138 reachable from Smirnov's 139 by exact dyadic flips under a support cap — the exact-ring version of the mod-3 closure
(RESULT_phase6 §5b).  'target-reached 1' or any 'RANK' file would be a 1-point / 100-point event; verify with tools/verify_scheme.py.
""")
open(os.path.join(d,'run.sbatch'),'w',newline='\n').write(sb('dyadic_bfs','0-3',1,'120G',48,"""CAPS=(145 146 145 146); STARTS=(smirnov smirnov s138_exact_dyadic s138_exact_dyadic); TG=(s138_exact_dyadic s138_exact_dyadic smirnov smirnov)
C=${CAPS[$SLURM_ARRAY_TASK_ID]}; S=${STARTS[$SLURM_ARRAY_TASK_ID]}; T=${TG[$SLURM_ARRAY_TASK_ID]}; mkdir -p out_${S}_cap$C
DEN=8 CAPN=64 ../../bin/flipbfs_dy ../../data/schemes/$S.txt out_${S}_cap$C $C 40000000 ../../data/schemes/$T.txt > out_${S}_cap$C.log"""))
# J3: barrier ladder
d=J('J3_barrier_ladder')
open(os.path.join(d,'README.md'),'w',encoding='utf-8').write("""# J3 — barrier height between Smirnov's basin and the 138's, mod 3, beyond cap 158
Tool: `common/flipbfs_exc.c` — `flipbfs_exc start outdir CAP CAP24 DEPTH MAXS TARGETSUP [target]` (home set under flips+reductions with support ≤ CAP;
depth-DEPTH excursions through rank-24 states of support ≤ CAP24).  Measured: 158/156 d1 → 15,687 states, 319 M excursions, 79 min; excursions ×2.5
per 3 units of cap; depth 2 at 150/150 → 466 M excursions, 45 min.  Memory is small (MAXS·2 KB).  Suggested array: d1 at 161/159, 164/162, 167/165,
170/168 (≈3 h, 9 h, 1 d, 3 d); d2 at 153/153, 156/156 (≈4 h, 15 h); d3 at 145/145, 150/150.  Any 'support hits (<=138)' > 0 means a path from
Smirnov's basin to a 138 exists under that cap — a structural result (and a candidate file in outdir).  Gate: from
`data/schemes/new139_flip_of_138.txt` at 139/141 the tool reaches the 138 (SUP138 file) — rerun it first on the new machine.
""")
open(os.path.join(d,'run.sbatch'),'w',newline='\n').write(sb('barrier','0-7',1,'16G',96,"""CAP=(161 164 167 170 153 156 145 150); C24=(159 162 165 168 153 156 145 150); D=(1 1 1 1 2 2 3 3)
i=$SLURM_ARRAY_TASK_ID; O=exc_${CAP[$i]}_${C24[$i]}_d${D[$i]}; mkdir -p $O
../../bin/flipbfs_exc ../../data/schemes/smirnov.txt $O ${CAP[$i]} ${C24[$i]} ${D[$i]} 5000000 138 ../../data/schemes/ours138_mod3.txt > $O.log"""))
# J4: track P seven-product neighbourhoods
d=J('J4_trackP_7product_cubes'); 
for f in ['cases.json','cubes.jsonl']:
    src=glob.glob(os.path.join(r'C:\Users\saran\Documents\mm3x3-sweeps\phase3\trackP\cubes',f))
    if src: shutil.copy2(src[0],os.path.join(d,f if f=='cases.json' else 'cubes_done_phase3.jsonl'))
_cases=json.load(open(os.path.join(d,'cases.json'))); _done={(r['case'],r['pattern']):r['status'] for r in map(json.loads,open(os.path.join(d,'cubes_done_phase3.jsonl'))) if r.get('status') in ('UNSAT','SAT')}
with open(os.path.join(d,'cubes.jsonl'),'w') as _f:
    _n=0
    for _c in [k for k in _cases if k.startswith('nbhd_')]:
        for _bits in itertools.product('01',repeat=9):
            _p=''.join(_bits)
            if _p=='000000000' or (_c,_p) in _done: continue
            _f.write(json.dumps(dict(case=_c,pattern=_p))+'\n'); _n+=1
_ncubes=_n
open(os.path.join(d,'README.md'),'w',encoding='utf-8').write("""# J4 — the six 7-product neighbourhoods of the 138 (support 137 within 7 products), cube-and-conquer, mod 3
Phase 3 track P: six structured 7-product rebuilds of the 138 at budget 137 are open; each splits into 511 cubes on the first freed product's
A-factor zero pattern (`cubes.jsonl`: the remaining cubes after removing the 44 already UNSAT in phase 3, listed in `cubes_done_phase3.jsonl`; `cases.json` has the six cases).  Measured: ~21 cubes/h on 3 cores with a 1,200 s wall and 30 of
74 cubes timing out → use a 4–12 h wall per cube: ≈ 3,066 × (0.5–12 h) ≤ 37,000 core-h worst case, embarrassingly parallel.
Tool: `common/ccworker.py` (reads cubes from a queue, writes JSONL; see its docstring) with `common/gf3lns_span.py`.  Gate: planted support-141
improvement recovered via its cube in 380 s (phase 3).  Outcome: all 3,066 UNSAT ⇒ the 138 is 7-product rigid at 137 mod 3 (a theorem over Z[1/2]);
any SAT ⇒ a 137 (10 points) — verify with tools/verify_scheme.py and then lift to Z[1/2] with hensel.py.
""")
open(os.path.join(d,'run.sbatch'),'w',newline='\n').write(sb('trackP_cc',f'0-{_ncubes-1}%200',1,'4G',12,"""# one cube per array task: cube i of cubes.jsonl; ccworker.py documents the queue format — here we call its single-cube entry point
LINE=$(sed -n "$((SLURM_ARRAY_TASK_ID+1))p" cubes.jsonl); CASE=$(echo $LINE | python -c "import sys,json; print(json.load(sys.stdin)['case'])"); PAT=$(echo $LINE | python -c "import sys,json; print(json.load(sys.stdin)['pattern'])")
mkdir -p results; timeout 11h python ../../common/ccworker.py cases.json $CASE $PAT results >> results/cc_$SLURM_ARRAY_TASK_ID.jsonl"""))
# J5: track R remaining
d=J('J5_trackR_rank_rigidity')
for f in ['filter_m2to5.json','filter_m6.json','filter_m7.json','kruskal_m45.json','schemes_exact.json']:
    s=os.path.join(r'C:\Users\saran\Documents\mm3x3-sweeps\phase4\trackR',f)
    if os.path.exists(s): shutil.copy2(s,os.path.join(d,f))
open(os.path.join(d,'make_jobs.py'),'w').write('''"""make_jobs.py -- build the rworker queue for the open rank-rigidity instances: m=4 mod 7 (3 open), m=5 mod 5 and mod 7 (all survivors),
m=6 and m=7 survivors mod 3 (from filter_m6.json / filter_m7.json).  python make_jobs.py <run_dir> [m ...] [--p 3 5 7] [--timeout 3600]"""
import json, os, sys, itertools
args=sys.argv[1:]; run_dir=args[0]; _pre=args[1:args.index('--p')] if '--p' in args else args[1:]; ms=sorted({int(a) for a in _pre if a.isdigit()}) or [5,6]
ps=[3,5,7]; to=3600
if '--p' in args: ps=[int(x) for x in args[args.index('--p')+1:] if x.isdigit()]
if '--timeout' in args: to=int(args[args.index('--timeout')+1])
here=os.path.dirname(os.path.abspath(__file__)); os.makedirs(os.path.join(run_dir,'queue'),exist_ok=True)
surv={}
for m in ms:
    f=os.path.join(here,'filter_m2to5.json' if m<=5 else f'filter_m{m}.json'); F=json.load(open(f))
    for key,rec in F.items():                       # filter_m2to5: key 'scheme|m' ; filter_m6/m7: key 'scheme'
        scheme,mm=(key.split('|')[0],int(key.split('|')[1])) if '|' in key else (key,m)
        if mm!=m: continue
        for S in rec['survivors']: surv.setdefault(scheme,[]).append((m,S))
n=0
for scheme,lst in surv.items():
    for m,S in lst:
        for p in ps:
            name=f"{scheme}_m{m}_{'-'.join(map(str,S))}_p{p}"
            json.dump(dict(name=name,scheme=scheme,p=p,removed=S,mnew=m-1,timeout=to,conf=int(3e8)),open(os.path.join(run_dir,'queue',name+'.json'),'w')); n+=1
open(os.path.join(run_dir,'DONE'),'w').write('')
print('jobs',n,'-> run: for w in $(seq 0 N); do python ../../common/rworker900.py',run_dir,'$w & done   (rworker expects schemes_exact.json two levels above run_dir: place run_dir at J5_trackR_rank_rigidity/runs/<name>)')
''')
open(os.path.join(d,'README.md'),'w',encoding='utf-8').write("""# J5 — rank-rigidity certificates around the 15 known schemes (track R), the parts beyond one desktop
Status: m ≤ 4 complete over C (exact pencil certificates) and mod 3/5; m = 5 complete mod 3 for all 15 schemes (RESULT_phase6 §5f); 3 m=4 mod-7
instances open; m = 5 mod 5 and mod 7, m = 6 and m = 7 (mod 3 first) not solved.  Survivor counts: m=5 ≈ 1,600 total; m=6 ≈ 1.5–3.5 k per scheme;
m=7 15–36 k per scheme (`filter_m6.json`, `filter_m7.json`).  Measured: a mod-3 instance decides in seconds to minutes with a 3·10⁷ conflict budget;
mod 5 is ≈4× slower, mod 7 ≈16×.  Estimates: m=5 mod 5+7 ≈ 300 core-h; m=6 mod 3 ≈ 3,000 core-h; m=7 mod 3 ≈ 70,000 core-h.
`python make_jobs.py runs/m6_p3 6 --p 3 --timeout 3600` then start N copies of `common/rworker900.py runs/m6_p3 <id>` (file-queue workers;
rename-claim, log.jsonl).  Reading: all UNSAT at m ⇒ no rank-22 scheme shares ≥ 23−m products with any known scheme; SAT ⇒ a rank-22 scheme
over F_p sharing 23−m products (100 points if it lifts; the residual tensor of rank m−1 is written to the log).
""")
open(os.path.join(d,'run.sbatch'),'w',newline='\n').write(sb('trackR','0-63',1,'4G',48,"""RUN=runs/m6_p3; [ -d $RUN/queue ] || python make_jobs.py $RUN 6 --p 3 --timeout 3600
python ../../common/rworker900.py $RUN $SLURM_ARRAY_TASK_ID"""))
# J6: phase-2 leftovers
d=J('J6_phase2_leftovers')
for s,dst in [(os.path.join(r'C:\Users\saran\Documents\mm3x3-sweeps\phase3\trackP\cubes','cases.json'),'symk2_cases.json')]:
    if os.path.exists(s): shutil.copy2(s,os.path.join(d,dst))
open(os.path.join(d,'README.md'),'w',encoding='utf-8').write("""# J6 — phase-2 leftovers (mirror-symmetric and cyclic exact searches around the 138)
1. Mirror-symmetric two-pair rebuilds of the 138 at budget 137 mod 5 (k = 2): 24 of 45 cases open at 2 h (`common/gfpbbsym.py`; FREEW=1 removes the
   gauge caveat).  The 23 prepared specs with the cube split are in `symk2_cases.json` (phase-3 track P enumeration; one-case discrepancy with the
   phase-2 count of 24 is documented in REPORT §12).  Estimate ≤ 24 × 48 h ≈ 1,200 core-h.
2. Symmetric 9-product cases: 95 of 120 not launched (3.3–14.8 h each in phase 1) ≈ 1,000 core-h; specs are generated by `common/sweep_nbhd.py`-style
   drivers in the archive's code/ (see phase2/prereg/PREREG_phase2.md §sym9 for the case list).
3. Cyclic-subspace chain (`common/cyc3sat.py`, `common/symdescent.py START F K HOURS WORKERS`, `common/chain.py`): levels 150 k=4 (16 timeouts + 16 never
   started), 153 k=4, 186 k=3, 201 k=3 with the BILR starts in `data/cyclic_bilr_*.txt` — ≈ 500 core-h at 1 h per instance.
All three answer 'is there a 137 within a structured neighbourhood of the 138'; each UNSAT extends the rigidity certificates, each SAT is a 137.
""")
# J7: rank-22 global unplanted CNFs
d=J('J7_rank22_global_cnf')
open(os.path.join(d,'make_cnf.py'),'w').write('''"""make_cnf.py p budget out.cnf -- DIMACS for the fully unplanted rank-22 instance over F_p (p = 3 or 5) with total support <= budget, via
gfplns_span (one-hot coefficients, loss-free gauge symmetry breaking).  No desktop solver has come close (phase 3 track G could not even close B=80
at p=3); on HPC try kissat with months of wall, or march_cu cube-and-conquer.  Budgets to try: 87 (the proven support floor) up to 137.
Note: by Tomar (2026) there is no rank-22 scheme over F_2 or Z, so a SAT answer here is a genuinely new object over F_p; lift with hensel.py."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'common'))
import gfplns_span as G
p, budget, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
class Rec:
    def __init__(self, name=None, bootstrap_with=None): self.C = [list(c) for c in bootstrap_with]
    def __enter__(self): return self
    def __exit__(self, *a): pass
    def solve(self, **kw):
        nv = max(abs(l) for c in self.C for l in c)
        with open(out, 'w') as f:
            f.write(f'p cnf {nv} {len(self.C)}\\n'); [f.write(' '.join(map(str, c)) + ' 0\\n') for c in self.C]
        print('wrote', out, nv, len(self.C)); return False
    def get_model(self): return None
    def accum_stats(self): return {}
G.Solver = Rec
G.solve(p, [], 22, budget)   # signature: solve(p, kept_products, m_new, support_budget) -- see gfplns_span.py
''')
open(os.path.join(d,'README.md'),'w',encoding='utf-8').write("""# J7 — the global, unplanted rank-22 question over F_3 / F_5 as CNF
`python make_cnf.py 3 137 r22_p3_B137.cnf` (and p=5, other budgets).  These are the honest 'moonshot' instances: ≈ 1.8 k one-hot coefficient
variables plus the 729 Brent identities as linear/XOR-like constraints over F_p (≈ 10⁶ clauses).  Desktop solvers made no progress (phase 3 track G);
this is where a SAT group with cube-and-conquer at scale (Heule-style) could decide the F_3 case for a given support budget.  Also worth exporting:
the 2-adic 'shadow-first' streamliner (fix a leading mod-2 collision pattern as in the 138; RESULT_phase4_trackD.md §4) — not implemented, design only.
""")
# J8: dyadic census
d=J('J8_dyadic_census')
open(os.path.join(d,'README.md'),'w',encoding='utf-8').write("""# J8 — exact Z[1/2] basin census of all 318 known schemes
The mod-3 census (RESULT_phase6 §4) found floors ≥ 139 outside the 138's basin.  Repeat it over Z[1/2]: `common/flipbfs_dy` from each of the 318
starts (`data/census_jobs.json`: name, file, start support; HKS class representatives in `data/hks_class_reps_303.tgz`, others in `data/schemes/`)
at cap = start + 4 (dyadic components are ≈10³× larger than mod-3 ones at the same cap: budget 10–40 GB and 1–10 h per start).  Same read-out as the
mod-3 census: floor support, rank drops, products shared with the 138.  `python ../../common/drv_census.py` is the mod-3 driver to adapt (swap the
binary and the cap rule).
""")
open(os.path.join(d,'run.sbatch'),'w',newline='\n').write(sb('dy_census','0-317%40',1,'40G',12,"""python - <<'EOF'
import json,os,subprocess,sys
jobs=json.load(open('../../data/census_jobs.json')); i=int(os.environ['SLURM_ARRAY_TASK_ID']); name,f,sup=jobs[i]
f=os.path.basename(f); src=f'../../data/schemes/{f}' if os.path.exists(f'../../data/schemes/{f}') else f'reps/{f}'
os.makedirs(name,exist_ok=True); cap=sup+4
subprocess.run(['../../bin/flipbfs_dy',src,name,str(cap),'15000000','../../data/schemes/s138_exact_dyadic.txt'],env=dict(os.environ,DEN='8',CAPN='64'),stdout=open(name+'.log','w'))
EOF"""))
# J9: HKS equivalence classification
d=J('J9_hks_equivalence_classes')
open(os.path.join(d,'README.md'),'w',encoding='utf-8').write("""# J9 — equivalence classes of the 17,376 HKS schemes under GL3(F3)^3 ⋊ S3
`common/gl3equiv.py` (sig2 pencil-rank invariant: 17,366 distinct values on the collection; exhaustive linearised basis-change search for the
collisions, ≈ 40–200 s per pair/role) and `common/classify139b.py` (the driver used for the 15 support-139 states).  Running it over the whole
collection groups the 10 sig2 collisions into true classes and gives, for every class, whether it matches a known 139 class; cheap (≈ 10 core-h).
Extend with the HKS `.exp` parser in the archive (phase1 census.py) to load all 17,376 schemes.
""")
# docs: runbook + open problems
cost=open(os.path.join(root,'results','COST_MODEL_F3_enumeration.md'),encoding='utf-8').read()
open(os.path.join(HPC,'docs','OPEN_PROBLEMS.md'),'w',encoding='utf-8').write("""# Open problems of the campaign, with what exists and what is missing (22 Oct 2026)

| # | question | status | code here | missing |
|---|---|---|---|---|
| 1 | Is there a rank-22 scheme over F_3 (hence a candidate over Z[1/2])? | open; excluded for every order-13 symmetry, A4, transvections, cyclic f=19/22, S3 f=16, and within 5 products of any known scheme | J1, J7, hensel.py | a Tomar-style exhaustive F_3 enumeration (see COST_MODEL: ≥10⁹ vCPU-h by our scaling; needs Wang-style capacity tables over F_3) |
| 2 | Is there a support-137 rank-23 scheme? | open; floor 87 proven; every known scheme 4- or 5-product rigid; flip basins of all 318 known schemes closed mod 3 with floors ≥139 | J2, J3, J4, J6, J8 | an exact dyadic excursion BFS (flipbfs_exc over Z[1/2]) — not written; a complete move set for bilinear schemes (theory) |
| 3 | Is the 138 reachable from Smirnov's 139 over Z[1/2]? | closed NO at cap 144; cap ≥145 needs ≥10 GB | J2 | a disk-backed or parallel BFS for caps ≥147 |
| 4 | The ten non-monomial symmetric rank-22 instances and 42 track-A classes | open (TIMEOUT at 4 h / 30 min) | J1 | lookahead cube-and-conquer; or an algebraic reduction for order-2/3 symmetries (the orbit-equation trick needs order coprime to 3 and one orbit) |
| 5 | Rank-rigidity beyond m=5 | m=5 mod 3 complete; m=5 mod 5/7, m=6, m=7 open | J5 | compute only |
| 6 | How many GL3(F3)^3 ⋊ S3 classes does the HKS collection have, and which of the 4 known 139 classes do they meet? | sig2 nearly complete | J9 | compute only |
| 7 | Rank 22 over Q(√2), Q(i), Q(√−3) (extension fields) | untried | symsat/linsat support F4, F9 (rings in make_ring) | instance generation for the extension-field shadows; same solvers |
| 8 | Lower bound: raise Bläser's 19 for structured sub-families | untried | — | substitution-method formalisation (Lean, as Tomar) |

## Tomar-style exhaustive enumeration over F_3 — the cost model
""" + cost)
open(os.path.join(HPC,'README_HPC.md'),'w',encoding='utf-8').write(f"""# HPC package — everything the campaign could not finish on one desktop, ready to run

This folder makes every open computation of the 3×3 matrix-multiplication campaign runnable on a cluster: code (`common/`, `bin/` after
`env/build.sh`), data (`data/`), one directory per job family (`jobs/J1…J9`, each with a README, job generator and SLURM template) and the
open-problem list (`docs/OPEN_PROBLEMS.md`).  Everything was developed and run on Windows with MinGW gcc and PySAT; the C tools are plain C99 and the
Python needs only numpy/scipy/sympy/psutil/python-sat.  Paths inside job scripts are relative to this folder.

## Quick start
```
conda env create -f env/environment.yml && conda activate mm3x3
bash env/build.sh                      # builds bin/flipbfs* flipx3 flipxd flipgfp2 flipgf3 drat-trim and checks pysat
python tools/verify_scheme.py data/schemes/laneA_139.txt          # (any scheme file; the exact 138 is data/schemes/s138_exact_dyadic.txt) — the independent checker; use it on every SAT output
cd jobs/J2_dyadic_bfs_closure && sbatch run.sbatch                 # edit partition/account/memory first
```

## Job families, by value per core-hour
| job | question | measured here | HPC estimate | what a hit means |
|---|---|---|---|---|
| J2 dyadic BFS closure | 138 reachable from Smirnov over Z[1/2] at caps 145–148? | cap 144 closed: 900,515 states, 48 min, 2.3 GB | 10–320 GB, 3 h–2 d per cap | structural; a 'target-reached' is a route theorem over Z[1/2] |
| J1 symmetric rank-22 | {len(s4open)} S4 + {nA} track-A classes over F_3/F_5 | all TIMEOUT at 4 h / 30 min, 19–57 k vars | ≤ {len(s4open)+nA}×168 core-h, or cube-and-conquer | UNSAT = theorem; SAT = rank 22 over F_3 → lift → 100 points |
| J4 7-product neighbourhoods | 137 within 7 products of the 138, mod 3 | 74/3,066 cubes run, 30 timeouts | ≤ 37,000 core-h, embarrassingly parallel | 6 × UNSAT = 7-product rigidity; SAT = a 137 (10 points) |
| J5 rank rigidity m=5 (p=5,7), m=6,7 | rank-22 sharing ≥ 16–18 products with a known scheme | m=5 mod 3 complete (1,591 UNSAT) | 300 / 3,000 / 70,000 core-h | SAT = rank-22 over F_p near a known scheme |
| J3 barrier ladder | barrier between the two basins above cap 158 | closed at every cap to 158; 319 M excursions | 3 h – 3 d per rung | a path to a 138 = route theorem |
| J6 phase-2 leftovers | mirror k=2 p=5, sym-9, cyclic chain | 24 / 95 / ~30 cases open | ≈ 2,700 core-h | 137 or extended certificates |
| J8 dyadic census | floors of all 318 basins over Z[1/2] | mod-3 census: floors ≥ 139 | 318 × (1–10 h, 10–40 GB) | any floor ≤ 138 outside the 138's basin = new 138 (1–2 points) |
| J7 global rank-22 CNF | the question itself, as DIMACS | no desktop progress at B=80 | open-ended | SAT = rank 22 over F_3 |
| J9 HKS classes | GL3^3 ⋊ S3 classes of the published collection | sig2 separates 17,366/17,376 | ≈ 10 core-h | bookkeeping; new 139 classes |

## Verification discipline (unchanged from the campaign)
Every SAT output is re-verified by `tools/verify_scheme.py` (729 Brent identities, exact over Q or mod p) before it is reported; every UNSAT instance
family is run behind a planted gate (each job README names its gate); TIMEOUT is never read as UNSAT; results are logged as JSONL next to the job.
A rank-22 scheme over F_3 is lifted with `common/hensel.py scheme_mod3.txt 3 12 out.json` (Newton steps + rational reconstruction with powers of 2);
if the lift fails, the scheme is still a new object over F_3 (publishable), not a hill entry.

## What is not here
A Tomar-style exhaustive rank-22 decision over F_3 (a research project: see docs/OPEN_PROBLEMS.md and the cost model), an exact-ring excursion BFS,
and a complete move set for bilinear schemes.  Everything else that was ever proposed in the campaign is either done (REPORT §§1–15) or in this folder.
Generated {time.strftime('%Y-%m-%d')} by build_hpc.py.
""")
# cleanup test files
for f in glob.glob(os.path.join(HPC,'tools','_test*')): os.remove(f)
n=sum(len(fs) for _,_,fs in os.walk(HPC)); print('hpc files',n, 'J1 s4',len(s4open),'trackA',nA)
