"""#120 canonicalisation of the 17,376 HKS schemes + #49/#118 coefficient-ring census of every scheme available locally.
(1) parse all HKS exp schemes -> hks_all.npy (N,23,27) int8, hks_ids.json
(2) coefficient census: coefficient set / denominators for HKS, data/schemes/*.txt, data/cyclic_bilr_*.txt, addition_paper_schemes.tgz
(3) canonical key under G = S3-images of the tensor (cyclic x transpose, 6 elements) x row/col permutations P,Q,R in S3^3 (216)
    x per-product sign normalisation x product order -> number of classes.  Sign basis changes (diag +-1) are NOT included.
"""
import os, sys, json, time, tarfile, glob, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import s5lib, hksparse
from fractions import Fraction
OUT = os.path.join(s5lib.BASE, "runs_census"); os.makedirs(OUT, exist_ok=True)
t0 = time.time()
log = open(os.path.join(OUT, "driver.log"), "a")
def say(*a):
    log.write("[%5.0fs] " % (time.time() - t0) + " ".join(str(x) for x in a) + "\n"); log.flush()
JL = os.path.join(s5lib.BASE, "hks", "hks_exp.jsonl")
NPY = os.path.join(s5lib.BASE, "hks", "hks_all.npy")
IDS = os.path.join(s5lib.BASE, "hks", "hks_ids.json")
if not os.path.exists(NPY):
    arr = []; ids = []; coefsets = {}
    for hid, rows in hksparse.iter_hks(JL):
        cs = frozenset(str(x) for r in rows for x in r if x != 0)
        coefsets[cs] = coefsets.get(cs, 0) + 1
        if len(rows) != 23: say("non-23", hid, len(rows)); continue
        arr.append([[int(x) for x in r] for r in rows]); ids.append(hid)
    arr = np.array(arr, dtype=np.int8); np.save(NPY, arr); json.dump(ids, open(IDS, "w"))
    json.dump({" ".join(sorted(k)): v for k, v in coefsets.items()}, open(os.path.join(OUT, "hks_coefsets.json"), "w"), indent=1)
    say("parsed", arr.shape, "coef sets", {" ".join(sorted(k)): v for k, v in coefsets.items()})
arr = np.load(NPY); ids = json.load(open(IDS))
# ---- (2) coefficient census of local non-HKS schemes
cen = []
files = glob.glob(os.path.join(s5lib.SCHEMES, "*.txt")) + glob.glob(os.path.join(s5lib.ARCH, "data", "cyclic_bilr_*.txt"))
addtar = os.path.join(s5lib.ARCH, "data", "addition_paper_schemes.tgz")
addd = os.path.join(OUT, "addition_papers")
if os.path.exists(addtar) and not os.path.exists(addd):
    os.makedirs(addd); tarfile.open(addtar).extractall(addd)
files += [f for f in glob.glob(os.path.join(addd, "**", "*"), recursive=True) if os.path.isfile(f)]
for f in files:
    try:
        lines = [l for l in open(f, errors="ignore") if l.strip()]
        r = int(lines[0].split()[0]); rows = [[Fraction(t) for t in l.split()] for l in lines[1:1 + r]]
        if any(len(x) != 27 for x in rows): raise ValueError("width")
        coefs = sorted(set(x for row in rows for x in row if x != 0))
        den = 1
        for c in coefs: den = den * c.denominator // np.gcd(den, c.denominator)
        supp = sum(1 for row in rows for x in row if x != 0)
        cen.append({"file": os.path.relpath(f, s5lib.ARCH), "rank": r, "support": supp, "coeffs": [str(c) for c in coefs],
                    "denominator": int(den), "two_integral": bool(int(den) % 2 == 1), "name_hint_138": "138" in os.path.basename(f)})
    except Exception as e:
        cen.append({"file": os.path.relpath(f, s5lib.ARCH), "error": str(e)[:60]})
json.dump(cen, open(os.path.join(OUT, "coefficient_census.json"), "w"), indent=1)
non2 = [c for c in cen if "denominator" in c and not c["two_integral"]]
say("local census: files", len(cen), "non-2-integral:", [(c["file"], c["support"], c["denominator"]) for c in non2])
# ---- (3) canonical classes: vectorised version in canon_fast.py
import subprocess
r = subprocess.run([sys.executable, os.path.join(s5lib.BASE, "canon_fast.py")], capture_output=True, text=True)
say("canon_fast:", r.stdout[-300:], r.stderr[-300:])
say("done")
