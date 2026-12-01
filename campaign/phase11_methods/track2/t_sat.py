
import sys, os, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sat_rebuild import *
R=load_R(); cR=canon_key(pattern(R))
out=[]
for fr in [[0, 8, 14, 20], [3, 9, 19, 20], [8, 16, 20, 21], [3, 17, 18, 22], [7,8,21,1], [3,9,15,4]]:
    r=decide(R, fr, 137); out.append((fr, r['sat'], r['seconds']))
for fr in [[7, 8, 21],[3, 9, 15],[6, 13, 16]]:
    r=decide(R, fr, 138, new_pattern=True, cR=cR); out.append((fr, 'b138new', r['sat'], r.get('R_equivalent_excluded'), r['seconds']))
print(json.dumps(out))
