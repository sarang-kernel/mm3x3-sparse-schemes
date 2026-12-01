import json,os,subprocess,sys,time
PB=os.path.dirname(os.path.abspath(__file__)); PROJ=os.path.abspath(os.path.join(PB,'..','..'))
J=json.load(open(os.path.join(PB,'runs.json'))); OUT=os.path.join(PB,'rerun_original'); res=os.path.join(OUT,'results.jsonl')
BFSDY=os.path.join(PROJ,'campaign','phase8','code','bfsdy.exe'); EXC=os.path.join(PROJ,'campaign','phase6','flipbfs_exc.exe')
done=set()
if os.path.exists(res): done={json.loads(l)['tag'] for l in open(res)}
for r in J['dyadic']:
    if r['tag'] in done: continue
    od=os.path.join(OUT,r['tag']); os.makedirs(od,exist_ok=True); t=time.time()
    p=subprocess.run([BFSDY,os.path.join(PROJ,r['start']),od,str(r['cap']),'3000000'],capture_output=True,text=True,env=dict(os.environ,DEN=str(r['den']),CAPN=str(r['capn'])))
    lines=[l for l in p.stdout.splitlines() if l.startswith(('DEN','support','!!!'))]+[p.stderr.strip()]
    open(res,'a').write(json.dumps(dict(tag=r['tag'],sec=round(time.time()-t,1),rc=p.returncode,lines=lines))+'\n')
L=J['ladder']
for cap,cap24 in L['caps']:
    tag=f'exc138_{cap}_{cap24}_d1'
    if tag in done: continue
    od=os.path.join(OUT,tag); os.makedirs(od,exist_ok=True); t=time.time()
    p=subprocess.run([EXC,os.path.join(PROJ,L['start']),od,str(cap),str(cap24),str(L['depth']),str(L['maxs']),str(L['targetsup'])],capture_output=True,text=True)
    lines=[l for l in p.stdout.splitlines() if 'home set' in l or l.startswith(('hist23','!!!'))]+[p.stderr.strip()]
    open(res,'a').write(json.dumps(dict(tag=tag,sec=round(time.time()-t,1),rc=p.returncode,lines=lines))+'\n')
open(os.path.join(OUT,'DONE'),'w').write(time.ctime())
