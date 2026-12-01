"""make_jobs.py -- build the rworker queue for the open rank-rigidity instances: m=4 mod 7 (3 open), m=5 mod 5 and mod 7 (all survivors),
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
