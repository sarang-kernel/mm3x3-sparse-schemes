"""c_sets.py -- the freed sets of a Phase 13 question that a C question of Phase 14 decides (PREREG_phase14.md Section 2).

Usage: python c_sets.py P13QDIR OUT.json [--open-rows-only]
The sets are all orbit representatives (or the sets file) of the question's header, recomputed as r14x.run computes them
and checked against the header's sets SHA-256, minus those whose final row (summarize13's rule) is UNSAT, ALL_REFUTED
or SOLVED: open rows (NOT_EXHAUSTED, UNDECIDED, ERROR, INTERRUPTED) and representatives without a row.  With
--open-rows-only (C2 for Phase 13 Q3 and Q4, which are expected to stop at their CPU caps) only the sets with an open row
are written; the representatives without a row are counted and left to Phase 13's own order.  The sets keep the order
of the representatives.  Prints the counts."""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import r14c  # noqa: E402
r14c.install()
import summarize14 as S14  # noqa: E402
X = r14c.X

q, outp = sys.argv[1], sys.argv[2]
open_only = "--open-rows-only" in sys.argv[3:]
hdrs, by, _ = S14.final_rows(q)
h = hdrs[0]
s = X.load_txt(X.SCHEMES[h["scheme"]])
if h.get("sets_file"):
    reps = [tuple(x) for x in json.load(open(os.path.join(q, "..", h["sets_file"])))]
else:
    reps = [tuple(x) for x in X.SR.orbit_reps(h["K"], X.automorphisms_checked(s))]
assert hashlib.sha256(json.dumps(reps).encode()).hexdigest() == h["sets_sha256"], "orbit representatives differ from the header"
done = {k for k, r in by.items() if r["status"] in ("UNSAT", "ALL_REFUTED", "SOLVED")}
sets = [list(r) for r in reps if tuple(r) not in done and (tuple(r) in by or not open_only)]
no_row = sum(1 for r in reps if tuple(r) not in by)
json.dump(sets, open(outp, "w"))
print(json.dumps(dict(question=os.path.basename(os.path.normpath(q)), scheme=h["scheme"], K=h["K"], reps=len(reps), final_decided_or_solved=len(done),
                      c_sets=len(sets), open_rows=sum(1 for r in by.values() if r["status"] not in ("UNSAT", "ALL_REFUTED", "SOLVED")),
                      without_row=no_row, open_rows_only=open_only, solved=sum(1 for r in by.values() if r["status"] == "SOLVED"))))
