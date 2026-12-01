import json,os,subprocess,sys,time
from concurrent.futures import ThreadPoolExecutor
PB=os.path.dirname(os.path.abspath(__file__)); PROJ=os.path.abspath(os.path.join(PB,'..','..'))
LP=os.path.join(PROJ,'campaign','lean','mm3x3_lean_verification'); EXE=os.path.join(PB,'..','bin','mm3x3verify_bfs.exe')
J=json.load(open(os.path.join(PB,'runs.json'))); OUT=os.path.join(PB,'lean_results'); res=os.path.join(OUT,'results.jsonl' if (len(sys.argv)<3 or sys.argv[2]!='ladder') else 'results_ladder.jsonl')
done=set()
if os.path.exists(res): done={json.loads(l)['tag'] for l in open(res) if l.strip()}
order={'dy_smirnov_cap144':-1,'dy138_den32_capn2048_cap142':0,'dy138_den16_capn512_cap142':1,'dyvarA_cap143':2,'dyvarB_cap143':3,'dy138_cap144':4,'dy138_cap143':5}
todo=sorted([r for r in J['dyadic'] if r['tag'] not in done],key=lambda r:order.get(r['tag'],9))
import threading; lock=threading.Lock()
def one(r):
    t=time.time()
    p=subprocess.run([EXE,'bfsdy',os.path.join(PROJ,r['start']),str(r['den']),str(r['capn']),str(r['cap'])],cwd=LP,capture_output=True,text=True)
    line=(p.stdout.strip().splitlines() or [''])[-1]
    try: d=json.loads(line)
    except Exception: d=dict(error=(p.stdout+p.stderr)[-500:])
    d['tag']=r['tag']; d['wall']=round(time.time()-t,1); d['file']=r['start'].replace('\\','/')
    with lock: open(res,'a').write(json.dumps(d)+'\n')
MODE=sys.argv[2] if len(sys.argv)>2 else 'all'
if MODE in ('all','dyadic'):
    with ThreadPoolExecutor(int(sys.argv[1])) as ex: list(ex.map(one,todo))
L=J['ladder'] if MODE in ('all','ladder') else dict(caps=[])
for cap,cap24 in L['caps']:
    tag=f'exc138_{cap}_{cap24}_d1'
    if tag in done: continue
    t=time.time(); p=subprocess.run([EXE,'excbfs','Ours138_mod3',str(cap),str(cap24),str(L['depth']),str(L['targetsup']),sys.argv[1]],cwd=LP,capture_output=True,text=True)
    line=(p.stdout.strip().splitlines() or [''])[-1]
    try: d=json.loads(line)
    except Exception: d=dict(error=(p.stdout+p.stderr)[-500:])
    d['tag']=tag; d['wall']=round(time.time()-t,1)
    open(res,'a').write(json.dumps(d)+'\n')
open(os.path.join(OUT,'DONE_'+MODE),'w').write(time.ctime())
