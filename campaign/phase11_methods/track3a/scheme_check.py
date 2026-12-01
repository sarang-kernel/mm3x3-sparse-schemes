"""scheme_check.py -- for every kept scheme: support, rank, whether it equals (up to product order and rescaling) one of
the allowed 139 starts or the input it was derived from, and its canonical support pattern compared with the 139 classes'
pattern (pattern_canon.canon_fast).  Usage: python scheme_check.py OUT.json"""
import json, os, sys, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C
import tlib as L
starts = {nm: C.load_start(nm) for nm in L.CLASSES}
skeys = {C.canon_key(s): nm for nm, s in starts.items()}
p139 = L.pat_key(starts["smirnov139"])
res = {}
for f in sorted(glob.glob(os.path.join(C.SCHEMES, "*.json"))):
    d = json.load(open(f)); s = C.json_to_rows(d)
    k = C.canon_key(s)
    res[os.path.basename(f)] = dict(support=C.supp(s), rank=len(s), valid=C.F138.valid_exact(s), equals_start=skeys.get(k),
                                    pattern_of_139_classes=(L.pat_key(s) == p139), tag=d.get("meta", {}).get("tag"))
json.dump(res, open(sys.argv[1], "w"), indent=1)
print(json.dumps(res)[:3000])
