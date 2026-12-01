"""post.py -- after the queue: classify candidates, run P11/verify.py, copy valid new schemes to P11/schemes/<id>_<n>.json
(never overwriting), and write out/results_summary.json for the result lines.  Usage: python post.py CIDS..."""
import glob, json, os, shutil, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t3lib as t3
L = t3.L
sys.path.insert(0, os.path.join(t3.P11, "slice4"))
from classify_cands import classify
T3 = t3.HERE; OUT = os.path.join(T3, "out"); SCH = os.path.join(t3.P11, "schemes")
st = L.starts(); refs = {k: st[k] for k in t3.START139}
summ = {}
for cid in sys.argv[1:]:
    d = dict(cid=cid)
    for mode in ("control", "scored"):
        f = os.path.join(OUT, "%s_%s.json" % (cid, mode))
        d[mode] = json.load(open(f)) if os.path.exists(f) else None
    cands = []
    for mode in ("control", "scored"):
        if d[mode]:
            cands += [(mode, c) for c in d[mode].get("candidates", [])]
    new = []; gauge_copies = []
    for mode, c in cands:
        s = L.load(c)
        name, how = classify(s, refs, False) if (L.support(s) == 139 and len(s) == 23) else (None, None)
        if name:
            gauge_copies.append((mode, os.path.basename(c), name))
        else:
            new.append((mode, c))
    ver = {}
    for k in range(0, len(new), 50):
        chunk = [c for m, c in new[k:k + 50]]
        r = subprocess.run([sys.executable, os.path.join(t3.P11, "verify.py")] + chunk, capture_output=True, text=True)
        for line in r.stdout.strip().splitlines():
            try:
                j = json.loads(line)
            except Exception:
                continue
            ver[os.path.basename(j.get("file", ""))] = j
    saved = []
    n = 1
    for mode, c in new:
        j = ver.get(os.path.basename(c)) or ver.get(c)
        if j is None:
            # verify.py may report the full path
            j = next((v for k2, v in ver.items() if os.path.basename(k2) == os.path.basename(c)), None)
        if not j or not j.get("valid"):
            continue
        while os.path.exists(os.path.join(SCH, "%s_%d.json" % (cid, n))):
            n += 1
        dst = os.path.join(SCH, "%s_%d.json" % (cid, n))
        shutil.copyfile(c, dst)
        s = L.load(dst)
        saved.append(dict(file="phase11_methods/schemes/%s_%d.json" % (cid, n), from_run=mode,
                          rank=len(s), support=L.support(s), max_abs=max(abs(e) for p in s for f in p for e in f)))
        n += 1
    d["n_candidates"] = len(cands); d["gauge_copies_of_starts"] = len(gauge_copies)
    d["verify_valid"] = sum(1 for v in ver.values() if v.get("valid")); d["verify_checked"] = len(ver)
    d["saved"] = saved
    summ[cid] = d
json.dump(summ, open(os.path.join(OUT, "results_summary.json"), "w"), indent=1)
for cid, d in summ.items():
    print(cid, d["n_candidates"], d["gauge_copies_of_starts"], d["verify_checked"], d["verify_valid"], len(d["saved"]))
