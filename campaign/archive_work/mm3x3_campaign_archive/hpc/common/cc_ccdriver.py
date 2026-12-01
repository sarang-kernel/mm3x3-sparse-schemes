"""ccdriver.py job.json t s cubes.txt outdir WALL NPAR -- run cubes in parallel subprocesses with a wall each; log.jsonl"""
import sys,json,os,time,subprocess
job,t,s,cubefile,outdir,WALL,NPAR=sys.argv[1],sys.argv[2],sys.argv[3],sys.argv[4],sys.argv[5],int(sys.argv[6]),int(sys.argv[7])
os.makedirs(outdir,exist_ok=True); log=open(os.path.join(outdir,'log.jsonl'),'a')
done=set()
for l in open(os.path.join(outdir,'log.jsonl')):
    try: done.add(json.loads(l)['cube'])
    except Exception: pass
cubes=[c.strip() for c in open(cubefile) if c.strip() and c.strip() not in done]
live={}
def reap(block=False):
    for cube,(p,t0,of) in list(live.items()):
        rc=p.poll(); el=time.time()-t0
        if rc is not None:
            try: r=json.load(open(of))
            except Exception: r=dict(cube=cube,status='CRASH',rc=rc)
            r['wall_s']=round(el,1); log.write(json.dumps(r)+chr(10)); log.flush(); del live[cube]
        elif el>WALL:
            p.kill(); time.sleep(0.2); log.write(json.dumps(dict(cube=cube,status='TIMEOUT',wall_s=round(el,1)))+chr(10)); log.flush(); del live[cube]
while cubes or live:
    reap()
    while cubes and len(live)<NPAR:
        cube=cubes.pop(0); of=os.path.join(outdir,'cube_'+cube+'.json')
        if os.path.exists(of): os.remove(of)
        p=subprocess.Popen([sys.executable,"C:\\Users\\saran\\Documents\\mm3x3-sweeps\\phase6\\cc_sym\\ccube.py",job,t,s,cube,of],stdout=subprocess.DEVNULL,stderr=open(os.path.join(outdir,'cube_'+cube+'.err'),'w'))
        live[cube]=(p,time.time(),of)
    if os.path.exists(os.path.join(outdir,'STOP')): cubes=[]
    time.sleep(2)
log.write(json.dumps(dict(done=True))+chr(10)); log.close()
