"""subset22.py -- Phase 22's formula-identity check (PREREG_phase22.md Section 5).

For one freed set F of R at budget 137, the audited formula (r14x.cnf_x with lex=True, redundant=False: what cert21.py
xcore_build writes in mode audit) must be a sub-multiset of the formula that the original pattern enumeration solved
(r14x.cnf_x with lex=True, redundant=True: r14x.enumerate_patterns, and core_nogoods.py's cegar child, which adds no core
clause to a row that ends with no cores), comparing clauses with literals sorted; and the kept DIMACS file of the audit
must have the audited formula's clause digest.  A subset that is UNSAT makes every superset UNSAT, so a checked proof of
the audited formula certifies the original UNSAT answer.

Usage:  python subset22.py one F_CSV DIMACS[.gz]          one row; exit 0 if both checks hold, 4 if not
        python subset22.py batch CERTDIR OUT.jsonl [W]     every row of CERTDIR/xcert.jsonl with a kept formula.cnf.gz
"""
import collections, gzip, hashlib, json, os, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
C = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(C, "phase21_cert"))
sys.path.insert(0, os.path.join(C, "phase13_patterns"))


def check(Fcsv, dimacs):
    import r14x as X
    import cert21 as C21
    F = [int(x) for x in Fcsv.split(",")]
    s = X.masks(X.load_txt(X.SCHEMES["R"]))
    aud, _, _ = X.cnf_x(s, F, 137, lex=True, redundant=False)
    orig, _, _ = X.cnf_x(s, F, 137, lex=True, redundant=True)
    ca = collections.Counter(tuple(sorted(c)) for c in aud)
    co = collections.Counter(tuple(sorted(c)) for c in orig)
    missing = sum((ca - co).values())
    path, tmp = dimacs, None
    if dimacs.endswith(".gz"):
        tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".cnf", dir=os.environ.get("TMPDIR", "/ephemeral/sarang/scratch"))
        with gzip.open(dimacs, "rb") as fi:
            tmp.write(fi.read())
        tmp.close(); path = tmp.name
    try:
        _, back = C21.read_dimacs(path)
    finally:
        if tmp:
            os.remove(tmp.name)
    out = dict(key=Fcsv, r14x_sha256=hashlib.sha256(open(X.__file__, "rb").read()).hexdigest(), audited=len(aud), original=len(orig),
               missing_from_original=missing, dimacs_equal_audited=C21.clause_digest(back) == C21.clause_digest(aud))
    out["ok"] = missing == 0 and out["dimacs_equal_audited"]
    return out


def _one(a):
    try:
        o = check(*a[:2])
        if len(a) > 2:                                     # byte identity of the kept DIMACS file with the build record
            with gzip.open(a[1], "rb") as fi:
                o["dimacs_sha256_equal"] = hashlib.sha256(fi.read()).hexdigest() == a[2]
            o["ok"] = o["ok"] and o["dimacs_sha256_equal"]
        return o
    except Exception as e:                                 # recorded, never skipped
        return dict(key=a[0], ok=False, error=repr(e))


def batch(certdir, outp, w=8):
    from multiprocessing import Pool
    last = {}
    for line in open(os.path.join(certdir, "xcert.jsonl")):
        try:
            r = json.loads(line)
        except ValueError:
            continue
        if r.get("outcome") == "checked":
            last[r["key"]] = r
    jobs = []
    for k, r in sorted(last.items()):
        g = os.path.join(r["dir"], "formula.cnf.gz")
        jobs.append((k, g, (r.get("build") or {}).get("dimacs_sha256")) if os.path.exists(g) else (k, "MISSING"))
    os.nice(19)
    with Pool(w) as p, open(outp, "w") as f:
        for o in p.imap_unordered(_one, [j for j in jobs if j[1] != "MISSING"]):
            f.write(json.dumps(o) + "\n")
        for j in jobs:
            if j[1] == "MISSING":
                f.write(json.dumps(dict(key=j[0], ok=False, error="formula.cnf.gz missing")) + "\n")


if __name__ == "__main__":
    a = sys.argv
    if a[1] == "one":
        o = check(a[2], a[3]); print(json.dumps(o)); sys.exit(0 if o["ok"] else 4)
    if a[1] == "batch":
        batch(a[2], a[3], int(a[4]) if len(a) > 4 else 8); sys.exit(0)
    sys.exit(__doc__)
