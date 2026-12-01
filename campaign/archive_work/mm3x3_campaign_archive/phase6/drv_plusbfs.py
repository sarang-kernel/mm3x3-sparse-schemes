import subprocess,os
exe="D. Algebra, representation theory & number theory\\phase6\\flipbfs_plus.exe"; od="D. Algebra, representation theory & number theory\\phase6\\runs"; st="C:\\Users\\saran\\Documents\\mm3x3-sweeps\\archive_work\\mm3x3_campaign_archive\\data\\schemes\\smirnov.txt"; tg="C:\\Users\\saran\\Documents\\mm3x3-sweeps\\archive_work\\mm3x3_campaign_archive\\data\\schemes\\ours138_mod3.txt"
for cap,cap24,maxs in [(141,139,3000000),(142,140,3000000),(143,141,3000000),(145,143,3000000)]:
    o=open(os.path.join(od,f'smirnov_cap{cap}_{cap24}.out'),'w')
    subprocess.run([exe,st,od,str(cap),str(cap24),str(maxs),'138',tg],stdout=o,stderr=subprocess.STDOUT); o.close()
