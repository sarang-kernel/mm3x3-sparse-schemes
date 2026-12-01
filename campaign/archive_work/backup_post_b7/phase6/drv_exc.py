import subprocess,os
exe="C:\\Users\\saran\\Documents\\mm3x3-sweeps\\phase6\\flipbfs_exc.exe"; od="C:\\Users\\saran\\Documents\\mm3x3-sweeps\\phase6\\runs"; st="C:\\Users\\saran\\Documents\\mm3x3-sweeps\\archive_work\\mm3x3_campaign_archive\\data\\schemes\\smirnov.txt"; tg="C:\\Users\\saran\\Documents\\mm3x3-sweeps\\archive_work\\mm3x3_campaign_archive\\data\\schemes\\ours138_mod3.txt"
for cap,cap24,d,maxs in [(142,140,1,2000000),(143,141,1,2000000),(145,143,1,2000000),(143,142,2,2000000),(147,145,1,2000000)]:
    o=open(os.path.join(od,f'exc_smirnov_cap{cap}_{cap24}_d{d}.out'),'w')
    subprocess.run([exe,st,od,str(cap),str(cap24),str(d),str(maxs),'138',tg],stdout=o,stderr=subprocess.STDOUT); o.close()
