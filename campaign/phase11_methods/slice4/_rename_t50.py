import glob,os
for f in glob.glob('cand/T50_scored_*.json'): os.replace(f, f.replace('T50_scored_','T50_scoredv1_'))
if os.path.exists('out/T50_scored.json'): os.replace('out/T50_scored.json','out/T50_scored_v1.json')
