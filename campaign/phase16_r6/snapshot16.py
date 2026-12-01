"""snapshot16.py -- frozen snapshot of the final rows of Phase 13 Q3 for Phase 16 (PREREG_phase16.md, Section 2).

Usage: python snapshot16.py Q3DIR OUT.json.gz
Writes {"header": Q3's header parameters, "clean": ..., "q3_done": whether Q3/DONE exists, "rows": [[freed, status, cpu_s, patterns, cap_reason,
[[verdict, excepted_primes], ...]], ...]} with the final rows by summarize14's rule (summarize13's).  Exit 3 if Q3's folder
is not clean (inconsistent headers, conflicting duplicates) or its header is not R, k = 6, budget 137, pattern cap 1,000;
prints the number of rows, the status counts and the SHA-256 of OUT.json.gz.
"""
import gzip, hashlib, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "phase13_patterns"))
sys.path.insert(0, os.path.join(HERE, "..", "phase14_cores"))
import summarize13 as S13
import summarize14 as S14

qdir, outp = sys.argv[1:3]
S = S13.summarize(qdir)
hdrs, by, _ = S14.final_rows(qdir)
hp = S["params"] or {}
head = {k: hp.get(k) for k in ("scheme", "K", "budget", "cap", "nshards", "reps", "order_seed", "code_sha256")}
clean = bool(hp) and S["headers_consistent"] and not S["conflicting_duplicates"]
expected = head["scheme"] == "R" and head["K"] == 6 and head["budget"] == 137 and head["cap"] == 1000
rows = [[list(F), r["status"], r.get("cpu_s"), r.get("patterns"), r.get("cap_reason"),
         [[p.get("verdict"), p.get("excepted_primes", [])] for p in r.get("detail", [])]] for F, r in sorted(by.items())]
q3_done = os.path.exists(os.path.join(qdir, "DONE"))
data = gzip.compress(json.dumps({"header": head, "clean": clean, "q3_done": q3_done, "rows": rows}).encode(), mtime=0)
open(outp, "wb").write(data)
st = {}
for r in rows:
    st[r[1]] = st.get(r[1], 0) + 1
print(json.dumps(dict(rows=len(rows), status=st, header=head, clean=clean, q3_done=q3_done, sha256=hashlib.sha256(data).hexdigest())))
sys.exit(0 if clean and expected else 3)
