import subprocess,os
exe="C:\\Users\\saran\\Documents\\mm3x3-sweeps\\phase6\\flipbfs_exc.exe"; od="C:\\Users\\saran\\Documents\\mm3x3-sweeps\\phase6\\runs"; st="C:\\Users\\saran\\Documents\\mm3x3-sweeps\\archive_work\\mm3x3_campaign_archive\\data\\schemes\\smirnov.txt"; tg="C:\\Users\\saran\\Documents\\mm3x3-sweeps\\archive_work\\mm3x3_campaign_archive\\data\\schemes\\ours138_mod3.txt"
for cap,cap24,d in [(153,151,1),(155,153,1),(158,156,1)]:
    o=open(os.path.join(od,f'exc_smirnov_cap{cap}_{cap24}_d{d}.out'),'w')
    try: subprocess.run([exe,st,od,str(cap),str(cap24),str(d),'3000000','138',tg],stdout=o,stderr=subprocess.STDOUT,timeout=2400)
    except subprocess.TimeoutExpired: o.write('\nWALL 2400 s exceeded\n')
    o.close()
