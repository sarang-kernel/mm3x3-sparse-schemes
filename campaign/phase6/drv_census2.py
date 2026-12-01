import subprocess,json,sys,os,re,time
wid=sys.argv[1]; sel=[int(x) for x in sys.argv[2].split(',')]; jobs=json.load(open("C:\\Users\\saran\\Documents\\mm3x3-sweeps\\phase6\\census\\jobs.json"))
exe="C:\\Users\\saran\\Documents\\mm3x3-sweeps\\phase6\\flipbfs.exe"; census="C:\\Users\\saran\\Documents\\mm3x3-sweeps\\phase6\\census"; tg="C:\\Users\\saran\\Documents\\mm3x3-sweeps\\archive_work\\mm3x3_campaign_archive\\data\\schemes\\ours138_mod3.txt"
out=open(os.path.join(census,f'census_w{wid}.jsonl'),'a')
for idx,(name,f,sup) in sorted(enumerate(jobs),key=lambda t:-t[0]):
    if idx not in sel: continue
    cap=min(sup+8,175); od=os.path.join(census,name); os.makedirs(od,exist_ok=True); t0=time.time()
    try:
        r=subprocess.run([exe,f,od,str(cap),'1000000',tg],capture_output=True,text=True,timeout=1500); line=[l for l in r.stdout.splitlines() if l.startswith('cap')]
        m=re.search(r'component (\w+) size (\d+) edges (\d+) .* rank-drop hits (\d+) min support (\d+) max shared with target (\d+)',line[-1]) if line else None
        rec=dict(name=name,start_support=sup,cap=cap,status=m.group(1) if m else 'ERR',size=int(m.group(2)) if m else None,edges=int(m.group(3)) if m else None,rank_hits=int(m.group(4)) if m else None,min_support=min(sup,int(m.group(5))) if m else sup,max_shared_138=int(m.group(6)) if m else None,sec=round(time.time()-t0,1),raw=(line[-1] if line else r.stdout[-300:]))
    except subprocess.TimeoutExpired:
        rec=dict(name=name,start_support=sup,cap=cap,status='WALL',sec=1500)
    out.write(json.dumps(rec)+chr(10)); out.flush()
    for fn in os.listdir(od):
        if fn.startswith('edges_'): os.remove(os.path.join(od,fn))
