import subprocess, sys, os, json, time
exe, start, root, outj = sys.argv[1:5]
for cap,cap24 in [(146,144),(148,146),(150,148),(153,151),(156,154),(158,156)]:
    od=os.path.join(root,f'exc138_{cap}_{cap24}_d1'); os.makedirs(od,exist_ok=True); t=time.time()
    try: r=subprocess.run([exe,start,od,str(cap),str(cap24),'1','3000000','137'],capture_output=True,text=True,timeout=10800); txt=r.stdout+r.stderr; st='ok'
    except subprocess.TimeoutExpired as e: txt=str(e.stdout or ''); st='timeout'
    open(os.path.join(od,'out.txt'),'w').write(txt)
    fin=[l for l in txt.splitlines() if 'home set' in l or 'hist23' in l or 'support hits' in l]
    open(outj,'a').write(json.dumps(dict(cap=cap,cap24=cap24,status=st,sec=round(time.time()-t),lines=fin[-3:]))+'\n')
