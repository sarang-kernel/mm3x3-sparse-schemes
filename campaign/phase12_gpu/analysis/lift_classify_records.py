"""lift_classify_records.py -- Hensel-lift every record of a run mod p to an exact scheme, check it with verify.py and
classify it (trace fingerprint, j on R's pattern) against the 89 known support-138 classes (audit/known89_fingerprints.json).
Usage: python lift_classify_records.py RECORDS.jsonl OUTDIR P   (writes OUTDIR/lift_classify.jsonl and OUTDIR/schemes/*.json)
"""
import json, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); G = os.path.dirname(HERE); CAMP = os.path.dirname(G)
for sub in ("w2", "audit"):
    sys.path.insert(0, os.path.join(G, sub))
for sub in (("phase11_methods", "audit"), ("phase11_methods",), ("phase10_search",)):
    sys.path.insert(0, os.path.join(CAMP, *sub))
import hensel_fallback as HF, w2_lift as W2L, verify as VF, classify_hits as CH
src, out, p = sys.argv[1], sys.argv[2], int(sys.argv[3])
os.makedirs(os.path.join(out, "schemes"), exist_ok=True)
K = json.load(open(os.path.join(G, "audit", "known89_fingerprints.json")))
byfp = {}
for n, e in K.items():
    byfp.setdefault(e["fingerprint"], []).append(n)
RK = CH.r_key()
done = set()
op = os.path.join(out, "lift_classify.jsonl")
if os.path.exists(op):
    done = {json.loads(l)["line"] for l in open(op)}
f = open(op, "a")
for n, line in enumerate(open(src), 1):
    if n in done:
        continue
    d = json.loads(line); t0 = time.time()
    rows, how = HF.lift(d["V"][: d["rank"]], p, N=80 if p == 2 else 48, seed=0)
    row = dict(line=n, key=d.get("key"), walk=d.get("walk"), start=d.get("start"), rank_modp=d["rank"], support_modp=d["support"],
               lifted=bool(rows), how=str(how)[:120])
    if rows:
        path = os.path.join(out, "schemes", f"rec{n:04d}.json"); json.dump(W2L.to_hill(rows), open(path, "w"))
        row["verify"] = VF.check(path); cl = CH.classify(path, RK)
        row.update(fingerprint=cl["fingerprint"], j_trace=cl["j"], on_R_pattern=cl["on_R_pattern"], support=cl["support"],
                   known_class=byfp.get(cl["fingerprint"]))
    row["sec"] = round(time.time() - t0, 1)
    f.write(json.dumps(row, default=str) + "\n"); f.flush()
