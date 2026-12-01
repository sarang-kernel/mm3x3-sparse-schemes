import subprocess, json, os, sys, time, re
BFSP=sys.argv[1]; jobs=json.load(open(sys.argv[2])); outj=sys.argv[3]
for j in jobs:
    od=j['outdir']; os.makedirs(od,exist_ok=True)
    if os.path.exists(os.path.join(od,'DONE')): continue
    t=time.time()
    try:
        r=subprocess.run([BFSP,str(j['p']),j['start'],od,str(j['cap']),str(j['maxs']),str(j['dump'])],capture_output=True,text=True,timeout=j.get('timeout',14400),env=dict(os.environ,HBITS=str(j.get('hb',24))))
        txt=r.stdout+r.stderr; status='ok'
    except subprocess.TimeoutExpired as e:
        txt=(e.stdout or b'').decode() if isinstance(e.stdout,bytes) else (e.stdout or ''); status='timeout'
    open(os.path.join(od,'out.txt'),'w').write(txt)
    fin=[l for l in txt.splitlines() if l.startswith('p ')]; hist=[l for l in txt.splitlines() if l.startswith('support histogram')]
    rec=dict(j,status=status,sec=round(time.time()-t,1),final=fin[-1] if fin else None,hist=hist[-1] if hist else None,rank_hits=txt.count('!!! RANK'))
    open(outj,'a').write(json.dumps(rec)+'\n'); open(os.path.join(od,'DONE'),'w').write('1')
    if j.get('stop_if_truncated') and rec['final'] and 'TRUNCATED' in rec['final']: break
