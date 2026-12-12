
"""Read-only: derive stratum 38's statement per PREREG_phase21.md Section 7 (Phase 20 Section 7's conditions with E21_P20's rows added).
Run from campaign/phase21_cert with env.sh and PYTHONPATH=satlib.  Writes OUT (json)."""
import json, os, sys, hashlib
HERE = os.path.dirname(os.path.abspath(sys.argv[0])) if len(sys.argv) > 2 else os.getcwd()
C = sys.argv[1]; OUT = sys.argv[2]
sys.path.insert(0, os.path.join(C, "phase21_cert")); sys.path.insert(0, os.path.join(C, "phase20_strata"))
import summarize21 as S21
S20, S13 = S21.S20, S21.S13
orig = S13.field_class
cap = {}
def hook(refuted):
    f = sys._getframe(1)
    if f.f_code.co_name == "phase20_entries" and f.f_locals.get("s") == 38:
        L = f.f_locals
        cap.update(src=dict(L["src"]), closed20=list(L["closed20"]), closed17=list(L["closed17"]), refuted=list(refuted),
                   unchecked20=sorted(L["unchecked20"]), st=dict(L["st"]),
                   n_reps=len(L["reps"]), s_values=sorted({L["s_of"](F) for F in L["reps"]}))
    return orig(refuted)
S13.field_class = hook
p20 = S20.phase20_entries(os.path.join(C, "phase14_cores"), os.path.join(C, "phase17_cores"), os.path.join(C, "phase20_cores"),
                          os.path.join(C, "phase16_r6"), os.path.join(C, "phase17_closure"),
                          os.path.join(C, "phase20_strata", "sets20", "manifest20.json"), True)
S13.field_class = orig
e38 = p20["entries"][38]
J = S21.joined(os.path.join(C, "phase21_cores"), os.path.join(C, "phase21_cert", "cert"), ["E21_P20"])
hp, d = J["E21_P20"]
ref21 = [dict(x["row"], status=x["status"]) for F, x in d.items() if x["status"] in S21.REFUTED]
st21 = {}
for F, x in d.items():
    st21[x["status"]] = st21.get(x["status"], 0) + 1
src = dict(cap["src"]); n21 = sum(1 for F, x in d.items() if x["status"] in S21.REFUTED and x["status"] != "SOLVED")
fc20, _ = orig(cap["refuted"]); fc_all, covers = orig(cap["refuted"] + ref21)
closed20, closed17 = cap["closed20"], cap["closed17"]
nc17 = {c: sum(1 for F, r in closed17 if c in S20.classes_of(r)) for c in cap["unchecked20"]}
nc20 = {c: sum(1 for F, r in closed20 if c in S20.classes_of(r)) for c in cap["unchecked20"]}
ceg20 = [list(F) for F, r in closed20 if "cegar" in S20.classes_of(r)]
ceg17 = [list(F) for F, r in closed17 if "cegar" in S20.classes_of(r)]
recs = [json.loads(l) for l in open(os.path.join(C, "phase21_cert", "cert", "xcert.jsonl")) if l.strip()]
clos = {}
for x in recs:
    if x["job"].startswith("closure:"):
        k = tuple(sorted(int(v) for v in x["job"].split(":")[2].split(",")))
        clos.setdefault(k, []).append(dict(src=x["job"].split(":")[1], outcome=x["outcome"], answer=x.get("answer"), check=x.get("check")))
def s7(F):
    a = clos.get(tuple(sorted(F)))
    return a[-1] if a else None
undec = [F for k, v in (e38.get("undecided_by_reason") or {}).items() for F in v["list"]]
dec21 = sorted(tuple(sorted(F)) for F, x in d.items() if x["status"] in S21.REFUTED)
covered = sorted(tuple(sorted(F)) for F in undec) == dec21
complete = covered and src["none"] == len(undec) and set(cap["st"]) - {"undecided"} <= set(S21.REFUTED) and set(st21) <= set(S21.REFUTED)
g20s = e38.get("g20")
base = S20.stmt(38, fc_all, src, closed20, nc17, nc20)
out = dict(src_phase20=src, statuses_phase20=cap["st"], statuses_e21_p20=st21, e21_p20_header_budget=hp.get("budget"),
           phase20_undecided=len(undec), e21_p20_decided=len(dec21), covered=covered, complete=complete, g20=g20s,
           field_class_phase20_rows=fc20, field_class_with_phase21=fc_all, refuted_rows=dict(phase20_and_earlier=len(cap["refuted"]), e21_p20=len(ref21)),
           nc17=nc17, nc20=nc20, cegar_sets_phase20=ceg20, cegar_sets_phase17=ceg17,
           section7_cegar20=[dict(freed=F, last=s7(F)) for F in ceg20], section7_cegar17=[dict(freed=F, last=s7(F)) for F in ceg17],
           closed20_digest=hashlib.sha256(json.dumps([list(F) for F, r in closed20]).encode()).hexdigest(),
           n_reps=cap["n_reps"], s_values=cap["s_values"], strata_reps={str(k): v["representatives"] for k, v in p20["entries"].items()},
           stmt_phase20_function=base)
json.dump(out, open(OUT, "w"), indent=1)
print("OK", complete, fc_all, nc20, len(ceg20))
