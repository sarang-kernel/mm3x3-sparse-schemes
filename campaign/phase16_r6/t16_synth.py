"""t16_synth.py -- synthetic checks of summarize16.py (Phase 16, not scored).  Stubs replace summarize13, summarize14 and
summarize15 so that the logic of agree, control, strata, project, leftover and cleanq runs on constructed rows and headers.  Prints
one line per check and SYNTH16_OK if all pass; exit 1 otherwise.  Usage: python t16_synth.py MANIFEST (of make_sets16.py)."""
import gzip, hashlib, json, os, shutil, sys, tempfile, types
from itertools import combinations

HERE = os.path.dirname(os.path.abspath(__file__))
tmp = tempfile.mkdtemp()
man0 = json.load(open(sys.argv[1])); auts = [tuple(a) for a in man0["automorphisms"]]; sR = man0["R_supports"]
canon = lambda F: min(tuple(sorted(a[i] for i in F)) for a in auts)
reps = sorted({canon(F) for F in combinations(range(len(sR)), 6)})
s_of = lambda F: sum(sR[i] for i in F)
inv = [a for a in auts if a != tuple(range(len(sR)))][0]
img = lambda F: tuple(sorted(inv[i] for i in F))
open(os.path.join(tmp, "controls.json"), "w").write('{"code_sha256": "C"}')
os.environ["P16_CONTROLS"] = os.path.join(tmp, "controls.json")
FOLD = {}                      # qdir name -> dict(rows=..., ok=..., hdr=..., hits=[...])


def hdr_for(name, sets):
    scheme, budget, cap = ("R", 137, 1000)
    if name == "E16_TC": budget = 138
    if name.startswith("E16_PC_"): scheme, budget = name[7:], 138
    if name in ("E16_X", "E16_XT"): cap = 5000
    return {"scheme": scheme, "K": 6, "budget": budget, "cap": cap, "code_sha256": "C", "sets_file": name + ".json", "nshards": 1,
            "sets_sha256": hashlib.sha256(json.dumps([tuple(F) for F in sets]).encode()).hexdigest()}


def fake_summarize(qdir):
    f = FOLD[os.path.basename(qdir)]
    return {"params": f["hdr"], "headers_consistent": f.get("ok", True), "shards_with_header": [0],
            "conflicting_duplicates": [], "missing_count": f.get("missing", 0), "all": {"status": {}}, "cpu_h_shards": 0.0, "hit_files": f.get("hits", [])}


s13 = types.ModuleType("summarize13"); s13.summarize = fake_summarize
s13.field_class = lambda rows: ("fields of characteristic 0", {}) if any(p["verdict"] == "infeasible_char0" for r in rows for p in r.get("detail", [])) else ("every field", {3: True, 5: True, 7: True})
s14 = types.ModuleType("summarize14"); s14.final_rows = lambda qdir: ([], FOLD[os.path.basename(qdir)]["rows"], None)
s15 = types.ModuleType("summarize15"); s15.known_keys = lambda: {"R": "KR", "S139": "KS"}
s15.from_hill = lambda x: x; s15.valid_exact = lambda x: x["valid"]; s15.support = lambda x: x["support"]
s15.X = types.SimpleNamespace(pattern=lambda x: x["key"], SR=types.SimpleNamespace(canon_key=lambda k: k))
sys.modules.update(summarize13=s13, summarize14=s14, summarize15=s15)
sys.path.insert(0, HERE)
import summarize16 as M
print("summarize16.py sha256 " + hashlib.sha256(open(M.__file__, "rb").read()).hexdigest())

fails = []
def ok(name, cond):
    print(("PASS " if cond else "FAIL ") + name)
    if not cond: fails.append(name)

row = lambda F, st, det=None, cpu=10.0, cap=None, pats=None: {"freed": list(F), "status": st, "detail": det or [], "cores": 0, "cpu_s": cpu,
                                                         "cap_reason": cap, "patterns": pats}
# snapshot: strata 27 and 28 decided by Q3 except the last 3 of 28; one ALL_REFUTED; one NOT_EXHAUSTED credited to nobody
low = [F for F in reps if s_of(F) == 27] + [F for F in reps if s_of(F) == 28][:-3]
last28 = [F for F in reps if s_of(F) == 28][-3:]
srows = [[list(F), "UNSAT", 20.0, 0, None, []] for F in low]
srows[0][1] = "ALL_REFUTED"; srows[0][3] = 3; srows[0][5] = [["infeasible_all_fields", []]]
srows.append([list(last28[0]), "NOT_EXHAUSTED", 50.0, 1000, "pattern cap", []])
raw = gzip.compress(json.dumps({"header": {}, "clean": True, "rows": srows}).encode(), mtime=0)
os.makedirs(os.path.join(tmp, "sets16")); snapf = os.path.join(tmp, "q3snap.json.gz"); open(snapf, "wb").write(raw)
man = dict(man0); man["q3_snapshot_sha256"] = hashlib.sha256(raw).hexdigest()
G0 = [low[0], img(low[2])]; S28 = list(last28); TALL = [low[3]]
assert img(low[2]) != low[2] and canon(img(low[2])) == low[2]
man["files"] = {"E16_G0": {"sets": 2}, "E16_TC": {"sets": 1}, "E16_PC_L034": {"sets": 1}, "E16_T": {"sets": 0},
                "E16_S28": {"sets": 3, "sets_sha256": hdr_for("E16_S28", S28)["sets_sha256"]}}
man["files"]["E16_G0"]["sets_sha256"] = hdr_for("E16_G0", G0)["sets_sha256"]
man["files"]["E16_T"]["sets_sha256"] = hdr_for("E16_T", [])["sets_sha256"]
man["files"]["E16_TC"]["sets_sha256"] = hdr_for("E16_TC", [(0, 1, 2, 3, 4, 5)])["sets_sha256"]
man["files"]["E16_PC_L034"]["sets_sha256"] = hdr_for("E16_PC_L034", [(0, 1, 2, 3, 4, 5)])["sets_sha256"]
man["q3_mean_cpu_s"] = {"28": 20.0, "29": 30.0}
man["q3_mean_cpu_s_other"] = {"28": 20.0, "29": 30.0}; man["q3_mean_cpu_s_T"] = {"28": 7200.0}; man["g0_costly"] = []
manf = os.path.join(tmp, "sets16", "manifest16.json"); json.dump(man, open(manf, "w"))
json.dump([list(F) for F in G0], open(os.path.join(tmp, "sets16", "E16_G0.json"), "w"))
json.dump([list(F) for F in TALL], open(os.path.join(tmp, "sets16", "E16_T_all.json"), "w"))
p14d = os.path.join(tmp, "p14"); os.makedirs(p14d)
def mkq(name, rows, sets=None, ok_=True, hits=None, hdr=None, missing=0):
    os.makedirs(os.path.join(p14d, name), exist_ok=True)
    FOLD[name] = dict(rows=rows, ok=ok_, hits=hits or [], missing=missing,
                      hdr=hdr or hdr_for(name, sets if sets is not None else list(rows)))
# agree (Q3: G0[0] ALL_REFUTED with 3 patterns, G0[1]'s representative UNSAT with 0 patterns)
mkq("E16_G0", {G0[0]: row(G0[0], "ALL_REFUTED", pats=3), G0[1]: row(G0[1], "UNSAT", pats=0)}, G0)
ok("agree passes (with a mirror image)", M.agree(p14d, snapf, manf) == 0)
mkq("E16_G0", {G0[0]: row(G0[0], "ALL_REFUTED", pats=2), G0[1]: row(G0[1], "UNSAT")}, G0)
ok("agree: fewer patterns than Q3 agree", M.agree(p14d, snapf, manf) == 0)
mkq("E16_G0", {G0[0]: row(G0[0], "UNSAT"), G0[1]: row(G0[1], "UNSAT")}, G0)
ok("agree: Q3 ALL_REFUTED against UNSAT is a disagreement (exit 3)", M.agree(p14d, snapf, manf) == 3)
mkq("E16_G0", {G0[0]: row(G0[0], "ALL_REFUTED"), G0[1]: row(G0[1], "ALL_REFUTED")}, G0)
ok("agree: Q3 UNSAT against ALL_REFUTED is a disagreement (exit 3)", M.agree(p14d, snapf, manf) == 3)
mkq("E16_G0", {G0[0]: row(G0[0], "ALL_REFUTED", pats=4), G0[1]: row(G0[1], "UNSAT")}, G0)
ok("agree: more patterns than Q3 is a disagreement (exit 3)", M.agree(p14d, snapf, manf) == 3)
mkq("E16_G0", {G0[0]: row(G0[0], "SOLVED", [{"verdict": "SOLVED", "scheme": {"key": "KR", "support": 137, "valid": True}}]), G0[1]: row(G0[1], "UNSAT")}, G0)
ok("agree: a valid support-137 scheme is a hit (exit 4)", M.agree(p14d, snapf, manf) == 4)
mkq("E16_G0", {G0[0]: row(G0[0], "NOT_EXHAUSTED"), G0[1]: row(G0[1], "UNSAT")}, G0)
ok("agree: under 95 per cent compared exits 2", M.agree(p14d, snapf, manf) == 2)
mkq("E16_G0", {G0[0]: row(G0[0], "ALL_REFUTED")}, G0, missing=1)
ok("agree: a G0 set with no row counts as not compared (exit 2)", M.agree(p14d, snapf, manf) == 2)
mkq("E16_G0", {G0[0]: row(G0[0], "NOT_EXHAUSTED"), G0[1]: row(G0[1], "UNSAT")}, G0)
man["g0_costly"] = [list(G0[0])]; json.dump(man, open(manf, "w"))
ok("agree: an uncompared row among the costliest sets does not count against the 95 per cent", M.agree(p14d, snapf, manf) == 0)
man["g0_costly"] = []; json.dump(man, open(manf, "w"))
mkq("E16_G0", {G0[0]: dict(row(G0[0], "UNDECIDED"), cores=3, xcheck_cores="TIMEOUT"), G0[1]: row(G0[1], "UNSAT")}, G0)
c_ok, _, _, c_info = M.clean(os.path.join(p14d, "E16_G0"), man)
ok("an UNDECIDED row after a second-solver time-out leaves the folder clean", c_ok and c_info["rows_with_cores_without_xcheck_unsat"] == 0)
ok("agree: that row is not compared (one of two: under 95 per cent, exit 2)", M.agree(p14d, snapf, manf) == 2)
mkq("E16_G0", {G0[0]: dict(row(G0[0], "ALL_REFUTED"), cores=3, xcheck_cores="TIMEOUT"), G0[1]: row(G0[1], "UNSAT")}, G0)
c_ok, _, _, c_info = M.clean(os.path.join(p14d, "E16_G0"), man)
ok("a refuted row with cores without the second solver's UNSAT makes the folder unclean", not c_ok and c_info["rows_with_cores_without_xcheck_unsat"] == 1)
h = hdr_for("E16_G0", G0); h["budget"] = 138
mkq("E16_G0", {G0[0]: row(G0[0], "ALL_REFUTED"), G0[1]: row(G0[1], "UNSAT")}, G0, hdr=h)
ok("agree: a header with the wrong budget is unclean (exit 2)", M.agree(p14d, snapf, manf) == 2)
h = hdr_for("E16_G0", G0); h["sets_sha256"] = "x"
mkq("E16_G0", {G0[0]: row(G0[0], "ALL_REFUTED"), G0[1]: row(G0[1], "UNSAT")}, G0, hdr=h)
ok("agree: a header with another set digest is unclean (exit 2)", M.agree(p14d, snapf, manf) == 2)
# control
sol = lambda key, sup=138, valid=True: {"verdict": "SOLVED", "scheme": {"key": key, "support": sup, "valid": valid}}
F0 = (0, 1, 2, 3, 4, 5)
mkq("E16_TC", {F0: row(F0, "SOLVED", [sol("KR"), sol("NEW")])})
ok("control passes, a new pattern listed", M.control(p14d, "E16_TC", manf) == 0)
mkq("E16_TC", {F0: row(F0, "UNSAT")})
ok("control fails on an UNSAT row", M.control(p14d, "E16_TC", manf) == 3)
mkq("E16_TC", {F0: row(F0, "SOLVED", [sol("KR"), sol("KR", sup=139)])})
ok("control fails on support above 138", M.control(p14d, "E16_TC", manf) == 3)
mkq("E16_TC", {F0: row(F0, "SOLVED", [sol("KR"), sol("NEW", sup=137)])})
ok("control: a valid support-137 scheme is a hit (exit 4)", M.control(p14d, "E16_TC", manf) == 4)
mkq("E16_PC_L034", {F0: row(F0, "SOLVED", [sol("KR")])})
ok("control on a PC folder (scheme L034) passes", M.control(p14d, "E16_PC_L034", manf) == 0)
mkq("E16_TC", {F0: row(F0, "SOLVED", [sol("KR")])}, hits=["HIT_x.json"])
ok("control: HIT files at budget 138 do not make the folder unclean", M.control(p14d, "E16_TC", manf) == 0)
mkq("E16_TC", {F0: row(F0, "SOLVED", [sol("KR")])})
# strata
mkq("E16_T", {}, [])
mkq("E16_S28", {F: row(F, "UNSAT") for F in S28}, S28)
out = os.path.join(tmp, "strata.json")
rc = M.strata(p14d, snapf, manf, out); st = json.load(open(out))
ok("strata exit 0", rc == 0)
ok("stratum 28 complete (Q3 plus E16_S28, the NOT_EXHAUSTED Q3 row replaced)", st["strata"]["28"]["complete"])
ok("stratum 29 not complete", not st["strata"]["29"]["complete"])
ok("statement says 'exactly', names the stratum and the Q3 count", "keeps exactly" in st["strata"]["28"]["statement"] and "sum to 28" in st["strata"]["28"]["statement"] and "rest on Phase 13 Q3" in st["strata"]["28"]["statement"])
ok("T complete from its Q3-credited representative", st["T"]["complete"])
mkq("E16_S28", {F: row(F, "UNSAT") for F in S28[1:]}, S28)
M.strata(p14d, snapf, manf, out); st = json.load(open(out))
ok("Q3 NOT_EXHAUSTED is not credited: stratum 28 incomplete without its new row", not st["strata"]["28"]["complete"])
d_ = {F: row(F, "UNSAT") for F in S28}; d_[S28[0]] = row(S28[0], "UNSAT", cap="pattern cap"); mkq("E16_S28", d_, S28)
M.strata(p14d, snapf, manf, out); st = json.load(open(out))
ok("a new row with a cap_reason is not credited", not st["strata"]["28"]["complete"])
d_ = {F: row(F, "UNSAT") for F in S28}; d_[S28[0]] = dict(row(S28[0], "UNDECIDED"), reason="second_solver_timeout", cores=2, xcheck_cores="TIMEOUT")
mkq("E16_S28", d_, S28); M.strata(p14d, snapf, manf, out); st = json.load(open(out))
ok("strata counts undecided sets by reason", st["strata"]["28"]["status"].get("undecided: second_solver_timeout") == 1 and not st["strata"]["28"]["complete"])
hx = hdr_for("E16_XT", [S28[0]]); hx["sets_sha256"] = "late"
mkq("E16_XT", {S28[0]: row(S28[0], "UNSAT")}, hdr=hx)
M.strata(p14d, snapf, manf, out); st = json.load(open(out))
ok("XT closes the capped row (closure folder: set digest not checked)", st["strata"]["28"]["complete"] and st["folders"]["E16_XT"]["clean"]
   and "E16_XT" in st["strata"]["28"]["folders"])
shutil.rmtree(os.path.join(p14d, "E16_XT")); del FOLD["E16_XT"]
hx = hdr_for("E16_X", [S28[0]]); hx["sets_sha256"] = "late"
mkq("E16_X", {S28[0]: row(S28[0], "UNSAT")}, hdr=hx)
M.strata(p14d, snapf, manf, out); st = json.load(open(out))
ok("X, read after the strata, replaces the capped stratum row", st["strata"]["28"]["complete"] and "E16_X" in st["strata"]["28"]["folders"])
mkq("E16_S28", {F: row(F, "UNSAT") for F in S28[:2]}, S28, missing=1)
hx = hdr_for("E16_X", [S28[2]]); hx["sets_sha256"] = "late"
mkq("E16_X", {S28[2]: row(S28[2], "UNSAT")}, hdr=hx)
M.strata(p14d, snapf, manf, out); st = json.load(open(out))
ok("a stratum folder with a missing set stays usable; X closes the set", st["strata"]["28"]["complete"] and st["folders"]["E16_S28"]["clean"])
shutil.rmtree(os.path.join(p14d, "E16_X")); del FOLD["E16_X"]
mkq("E16_S28", {F: row(F, "UNSAT") for F in S28}, S28)
mkq("E16_S28", {F: row(F, "UNSAT") for F in S28}, S28, ok_=False)
M.strata(p14d, snapf, manf, out); st = json.load(open(out))
ok("unclean folder: stratum incomplete", not st["strata"]["28"]["complete"])
d_ = {F: row(F, "UNSAT") for F in S28}; d_[S28[0]] = row(S28[0], "SOLVED"); mkq("E16_S28", d_, S28)
ok("strata exit 2 on a SOLVED row", M.strata(p14d, snapf, manf, out) == 2)
mkq("E16_S28", {F: row(F, "UNSAT") for F in S28}, S28, hits=["HIT_x.json"])
ok("strata exit 2 on a HIT file", M.strata(p14d, snapf, manf, out) == 2)
mkq("E16_S28", {F: row(F, "UNSAT") for F in S28}, S28)
mkq("E16_X", {S28[0]: row(S28[0], "SOLVED")}, [S28[0]])
rc = M.strata(p14d, snapf, manf, out); st = json.load(open(out))
ok("conflicting rows across folders: exit 2 and stratum incomplete", rc == 2 and not st["strata"]["28"]["complete"] and st["conflicts"])
shutil.rmtree(os.path.join(p14d, "E16_X")); del FOLD["E16_X"]
mkq("E16_S28", {F: row(F, "ALL_REFUTED", [{"verdict": "infeasible_char0", "excepted_primes": []}]) for F in S28}, S28)
M.strata(p14d, snapf, manf, out); st = json.load(open(out))
ok("field class follows the refuted rows", st["strata"]["28"]["field_class"] == "fields of characteristic 0" and "(field class:" in st["strata"]["28"]["statement"])
mkq("E16_S28", {img(S28[0]): row(img(S28[0]), "UNSAT")} if img(S28[0]) != S28[0] else {}, S28)
try:
    M.strata(p14d, snapf, manf, out); raised = False
except AssertionError:
    raised = True
ok("strata refuses a non-representative", raised or img(S28[0]) == S28[0])
mkq("E16_S28", {F: row(F, "UNSAT") for F in S28}, S28)
man_bad = dict(man); man_bad["q3_snapshot_sha256"] = "x"; mbf = os.path.join(tmp, "sets16", "manifest_bad.json"); json.dump(man_bad, open(mbf, "w"))
try:
    M.strata(p14d, snapf, mbf, out); raised = False
except AssertionError:
    raised = True
ok("strata refuses a snapshot whose digest differs from the manifest", raised)
# project, leftover and cleanq (ratio: G0 and S28 rows at 10 s against 20 s, so 0.5)
mkq("E16_G0", {G0[0]: row(G0[0], "ALL_REFUTED"), G0[1]: row(G0[1], "UNSAT", cpu=1000.0)}, G0)
man["g0_costly"] = [list(G0[1])]; json.dump(man, open(manf, "w"))
mkq("E16_S28", {F: row(F, "UNSAT") for F in S28}, S28)
for f in os.listdir(p14d):
    json.dump({"cpu_s": 3600.0}, open(os.path.join(p14d, f, "cpu_0.json"), "w"))
s29 = [list(F) for F in reps if s_of(F) == 29][:100]
json.dump(s29, open(os.path.join(tmp, "sets16", "E16_S29.json"), "w"))
ok("project: fits with a large cap", M.project(p14d, manf, 1000.0, 29) == 0)
ok("project: does not fit with a small cap", M.project(p14d, manf, 4.0, 29) == 1)
json.dump([list(S28[1]), list(S28[2])], open(os.path.join(tmp, "sets16", "E16_T.json"), "w"))
mkq("E16_T", {S28[1]: row(S28[1], "UNSAT", cpu=3600.0)}, [])
ok("project T: only the undecided set counts, at T-type means, T's own ratio (1.2 h <= 1.3 h)", M.project(p14d, manf, 1000.0, "T", 1.3) == 0)
mkq("E16_S28", {F: row(F, "UNSAT", cpu=100000.0) for F in S28}, S28)
ok("project T: the strata's rows do not enter T's ratio", M.project(p14d, manf, 1000.0, "T", 1.3) == 0)
mkq("E16_S28", {F: row(F, "UNSAT") for F in S28}, S28)
q29 = 1.2 * len(s29) * 30.0 * 0.5 / 3600 * 2
ok("project S29: G0's costliest set is not in the ratio (fits)", M.project(p14d, manf, 1000.0, 29, q29) == 0)
man["g0_costly"] = []; json.dump(man, open(manf, "w"))
ok("project S29: with G0's costliest set in the ratio it does not fit", M.project(p14d, manf, 1000.0, 29, q29) == 1)
man["g0_costly"] = [list(G0[1])]; json.dump(man, open(manf, "w"))
mkq("E16_T", {S28[1]: row(S28[1], "NOT_EXHAUSTED")}, [])
ok("project T: no T data, pooled ratio; two undecided sets do not fit (2.4 h > 1.3 h)", M.project(p14d, manf, 1000.0, "T", 1.3) == 1)
M.leftover(p14d, manf, os.path.join(tmp, "sets16", "lo_unrun.json"), ["E16_T:unrun"])
ok("leftover NAME:unrun skips the NOT_EXHAUSTED row and keeps the set with no row", json.load(open(os.path.join(tmp, "sets16", "lo_unrun.json"))) == [list(S28[2])])
mkq("E16_T", {S28[1]: row(S28[1], "ERROR")}, [])
M.leftover(p14d, manf, os.path.join(tmp, "sets16", "lo_unrun.json"), ["E16_T:unrun"])
ok("leftover NAME:unrun keeps an ERROR row", sorted(json.load(open(os.path.join(tmp, "sets16", "lo_unrun.json")))) == sorted([list(S28[1]), list(S28[2])]))
mkq("E16_T", {S28[1]: row(S28[1], "NOT_EXHAUSTED")}, [])
lo = os.path.join(tmp, "sets16", "E16_XT.json"); M.leftover(p14d, manf, lo, ["E16_T"])
ok("leftover lists the NOT_EXHAUSTED set and the set with no row", sorted(json.load(open(lo))) == sorted([list(S28[1]), list(S28[2])]))
for bad in ("UNDECIDED", "ERROR", "INTERRUPTED", "capped UNSAT"):
    mkq("E16_T", {S28[1]: row(S28[1], "UNSAT", cap="pattern cap") if bad == "capped UNSAT" else row(S28[1], bad),
                  S28[2]: row(S28[2], "UNSAT")}, [])
    M.leftover(p14d, manf, lo, ["E16_T"])
    ok("leftover lists a %s row" % bad, json.load(open(lo)) == [list(S28[1])])
mkq("E16_T", {S28[1]: row(S28[1], "UNSAT"), S28[2]: row(S28[2], "UNSAT")}, [])
ok("cleanq: clean folder exits 0", M.cleanq(p14d, "E16_T", manf) == 0)
mkq("E16_T", {S28[1]: row(S28[1], "UNSAT")}, [], missing=1)
ok("cleanq: missing sets exit 3", M.cleanq(p14d, "E16_T", manf) == 3)
mkq("E16_T", {S28[1]: row(S28[1], "UNSAT")}, [], missing=1, ok_=False)
ok("cleanq: inconsistent headers win over missing sets (exit 2)", M.cleanq(p14d, "E16_T", manf) == 2)
h = hdr_for("E16_T", []); h["budget"] = 138
mkq("E16_T", {S28[1]: row(S28[1], "UNSAT")}, [], hdr=h)
ok("cleanq: a header that does not match exits 4", M.cleanq(p14d, "E16_T", manf) == 4)
mkq("E16_T", {S28[1]: row(S28[1], "UNSAT")}, [], ok_=False)
ok("cleanq: inconsistent headers exit 2", M.cleanq(p14d, "E16_T", manf) == 2)
mkq("E16_T", {S28[1]: row(S28[1], "UNSAT")}, [], hits=["HIT_y.json"])
ok("cleanq: clean except for a HIT file at budget 137 exits 6", M.cleanq(p14d, "E16_T", manf) == 6)
mkq("E16_T", {S28[1]: row(S28[1], "UNSAT")}, [], hits=["HIT_y.json"], ok_=False)
ok("cleanq: a HIT file and inconsistent headers exit 2", M.cleanq(p14d, "E16_T", manf) == 2)
mkq("E16_T", {S28[1]: dict(row(S28[1], "UNSAT"), cores=2, xcheck_cores="SAT")}, [])
ok("cleanq: a row with cores without the second solver's UNSAT exits 2", M.cleanq(p14d, "E16_T", manf) == 2)
print("SYNTH16_OK" if not fails else "SYNTH16_FAILED " + str(fails))
sys.exit(1 if fails else 0)
