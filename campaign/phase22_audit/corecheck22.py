"""corecheck22.py (28 Dec 2026): independent check of the core no-goods behind the 18 flagged closures (flags22.json).

The campaign derives each core from a lattice certificate inside its own code (core_nogoods.cert_cores).  This script does
not use that code.  For each core it takes the refuted support pattern P (R's supports with the freed slots replaced by the
recorded freed rows) and writes the Brent equations of the core cells only,
        sum over products t with a term in cell (i,j,k) of  a[t,i] * b[t,j] * c[t,k]  =  [ (i,j,k) is a target cell ],
in which every coefficient in P's support is a variable required to be nonzero (z * prod(vars) = 1).  Singular computes a
Groebner basis over the integers; a basis {1} shows the system has no solution over any field, which is exactly the claim
the core no-good encodes (every pattern with the same terms in the core cells is excluded).
Controls: (a) R itself satisfies all 729 equations with the target set used here; (b) for every flagged freed set, R's own
pattern on the core cells of its first core must NOT give {1} (R is a solution there).
Usage: python corecheck22.py CAMPAIGN flags22.json|ALL OUT.json SINGULAR  (ALL: every cored closed row)"""
import json, os, subprocess, sys, hashlib
from fractions import Fraction
C, FL, OUT, SING = sys.argv[1:5]
sys.path.insert(0, os.path.join(C, "phase20_strata"))
WORK = os.path.join(os.path.dirname(os.path.abspath(OUT)), "cores22" + ("all" if FL == "ALL" else ""))
R = [[Fraction(x) for x in l.split()] for l in open(os.path.join(C, "phase10_search", "rebuild", "R.txt")).read().split("\n")[1:24]]
assert len(R) == 23 and all(len(r) == 27 for r in R)
TGT = {(3 * x + y, 3 * y + z, 3 * z + x) for x in range(3) for y in range(3) for z in range(3)}
for i in range(9):
    for j in range(9):
        for k in range(9):
            v = sum(r[i] * r[9 + j] * r[18 + k] for r in R)
            assert v == (1 if (i, j, k) in TGT else 0), (i, j, k, v)
mask = [[1 if x else 0 for x in r] for r in R]


def system(rows, cells):
    var, eqs = {}, []
    for (i, j, k) in cells:
        terms = []
        for t, b in enumerate(rows):
            if b[i] and b[9 + j] and b[18 + k]:
                names = []
                for p in (i, 9 + j, 18 + k):
                    var.setdefault((t, p), "x(%d)" % (len(var) + 1))
                    names.append(var[(t, p)])
                terms.append("*".join(names))
        rhs = 1 if (i, j, k) in TGT else 0
        eqs.append(("+".join(terms) if terms else "0") + ("-1" if rhs else ""))
    return var, eqs


def singular(var, eqs, tag):
    n = len(var)
    src = "ring r = integer,(x(1..%d),z),dp;\noption(redSB);\nideal I = %s,\n  z*%s-1;\nideal G = std(I);\n" % (
        n, ",\n  ".join(eqs), "*".join("x(%d)" % (i + 1) for i in range(n)))
    src += 'print("NGENS " + string(size(G)));\nprint("G1 " + string(G[1]));\nquit;\n'
    p = os.path.join(WORK, tag + ".sing")
    open(p, "w").write(src)
    o = subprocess.run([SING, "-q", p], capture_output=True, text=True, timeout=3600).stdout
    lines = {l.split(" ", 1)[0]: l.split(" ", 1)[1].strip() for l in o.splitlines() if " " in l}
    return dict(input=os.path.basename(p), input_sha256=hashlib.sha256(src.encode()).hexdigest(), nvars=n,
                ngens=lines.get("NGENS"), g1=lines.get("G1"), unit=(lines.get("NGENS") == "1" and lines.get("G1") == "1"))


import summarize20 as S20
src = {}
if FL == "ALL":      # every closed row with cores in every Phase 17, 20 and 21 block, not only the flagged ones
    flags = []
    for base in ("phase17_cores", "phase20_cores", "phase21_cores"):
        for q in sorted(os.listdir(os.path.join(C, base))):
            if not (q.startswith("E17_") or q.startswith("E20_") or q.startswith("E21_")):
                continue
            src[q] = base
            try:
                by = S20.rows20(os.path.join(C, base), q)
            except Exception as e:
                print("skip", q, repr(e)[:120]); continue
            for F, r in by.items():
                st = r.get("status_if_certified") if r.get("reason") == "certificate_pending" else r.get("status")
                if st in ("UNSAT", "ALL_REFUTED") and r.get("cores"):
                    flags.append(dict(key=",".join(map(str, F)), block=q, cores=r["cores"]))
    print("rows with cores:", len(flags), "cores:", sum(f["cores"] for f in flags), flush=True)
else:
    flags = json.load(open(FL))["flags"]
    src = {"E17_T": "phase17_cores", "E17_S35": "phase17_cores", "E17_S36": "phase17_cores", "E20_S38": "phase20_cores", "E21_P20": "phase21_cores"}
out = []
_rows = {}
for f in flags:
    F = tuple(int(x) for x in f["key"].split(","))
    if f["block"] not in _rows:
        _rows[f["block"]] = S20.rows20(os.path.join(C, src[f["block"]]), f["block"])
    r = _rows[f["block"]][F]
    cores = [d for d in (r.get("detail") or []) if d.get("core")]
    assert len(cores) == f["cores"], (f["key"], len(cores), f["cores"])
    res = []
    for n, d in enumerate(cores):
        rows = [list(m) for m in mask]
        for slot, bits in zip(F, d["freed_rows"]):
            rows[slot] = [int(ch) for ch in bits]
        cells = [tuple(c) for c in d["core_cells"]]
        assert tuple(d["cert_cell"]) in cells
        var, eqs = system(rows, cells)
        res.append(dict(core=n, cert_cell=d["cert_cell"], ncells=len(cells), **singular(var, eqs, "%s_%d" % (f["key"].replace(",", "-"), n))))
    var, eqs = system(mask, [tuple(c) for c in cores[0]["core_cells"]])
    ctl = singular(var, eqs, "%s_ctlR" % f["key"].replace(",", "-"))
    out.append(dict(key=f["key"], block=f["block"], cores=len(cores), all_unit=all(x["unit"] for x in res),
                    control_R_not_unit=not ctl["unit"], results=res, control=ctl))
    if FL != "ALL" or not (all(x["unit"] for x in res) and not ctl["unit"]): print(f["key"], f["block"], len(cores), "all_unit", all(x["unit"] for x in res), "ctl_ok", not ctl["unit"], flush=True)
json.dump(dict(singular=subprocess.run([SING, "-v", "-q", "-c", "quit;"], capture_output=True, text=True).stdout.strip()[:200],
               flags=out, all_ok=all(x["all_unit"] and x["control_R_not_unit"] for x in out)), open(OUT, "w"), indent=1)
print("ALL_OK", all(x["all_unit"] and x["control_R_not_unit"] for x in out))
