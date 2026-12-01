"""t17_synth.py -- synthetic checks of summarize17.py and make_sets17.py (Phase 17, not scored).  Stubs replace summarize13,
summarize14 and summarize15 so that the logic runs on constructed rows and headers; summarize16.py (pinned) is used as is.
Prints one line per check and SYNTH17_OK if all pass; exit 1 otherwise.
Usage: python t17_synth.py MANIFEST16 (Phase 16's sets16/manifest16.json, for R's supports and automorphisms)."""
import contextlib, gzip, hashlib, io, json, os, sys, tempfile, types
from itertools import combinations

HERE = os.path.dirname(os.path.abspath(__file__))
tmp = tempfile.mkdtemp()
man0 = json.load(open(sys.argv[1])); auts = [tuple(a) for a in man0["automorphisms"]]; sR = man0["R_supports"]
canon = lambda F: min(tuple(sorted(a[i] for i in F)) for a in auts)
reps = sorted({canon(F) for F in combinations(range(len(sR)), 6)})
s_of = lambda F: sum(sR[i] for i in F)
open(os.path.join(tmp, "c16.json"), "w").write('{"code_sha256": "C"}')
open(os.path.join(tmp, "c17.json"), "w").write('{"code_sha256": "C17"}')
os.environ["P16_CONTROLS"] = os.path.join(tmp, "c16.json"); os.environ["P17_CONTROLS"] = os.path.join(tmp, "c17.json")
FOLD = {}
sha_sets = lambda sets: hashlib.sha256(json.dumps([tuple(F) for F in sets]).encode()).hexdigest()


def hdr16(name, sets):
    cap = 5000 if name in ("E16_X", "E16_XT") else 1000
    return {"scheme": "R", "K": 6, "budget": 137, "cap": cap, "code_sha256": "C", "sets_file": name + ".json", "nshards": 1,
            "sets_sha256": sha_sets(sets)}


def hdr17(name, sets, code="C17", cap=5000):
    return {"scheme": "R", "K": 6, "budget": 137, "cap": cap, "code_sha256": code, "sets_file": name + ".json", "nshards": 1,
            "sets_sha256": sha_sets(sets)}


def fake_summarize(qdir):
    f = FOLD[os.path.basename(qdir)]
    return {"params": f["hdr"], "headers_consistent": True, "shards_with_header": [0], "conflicting_duplicates": [],
            "missing_count": f.get("missing", 0), "all": {"status": {}}, "cpu_h_shards": f.get("cpu", 0.0), "hit_files": f.get("hits", [])}


s13 = types.ModuleType("summarize13"); s13.summarize = fake_summarize
s13.field_class = lambda rows: ("every field", {3: True, 5: True, 7: True})
s14 = types.ModuleType("summarize14"); s14.final_rows = lambda qdir: ([], FOLD[os.path.basename(qdir)]["rows"], None)
s15 = types.ModuleType("summarize15"); s15.known_keys = lambda: {"R": "KR", "S139": "KS"}
s15.from_hill = lambda x: x; s15.valid_exact = lambda x: x["valid"]; s15.support = lambda x: x["support"]
s15.X = types.SimpleNamespace(pattern=lambda x: x["key"], SR=types.SimpleNamespace(canon_key=lambda k: k))
sys.modules.update(summarize13=s13, summarize14=s14, summarize15=s15)
sys.path.insert(0, HERE)
import summarize17 as M
import make_sets17 as MS
print("summarize17.py sha256 " + hashlib.sha256(open(M.__file__, "rb").read()).hexdigest())
print("make_sets17.py sha256 " + hashlib.sha256(open(MS.__file__, "rb").read()).hexdigest())
fails = []


def ok(name, cond):
    print(("PASS " if cond else "FAIL ") + name)
    if not cond:
        fails.append(name)


def quiet(f, *a):
    with contextlib.redirect_stdout(io.StringIO()) as b:
        try:
            rc = f(*a)
        except SystemExit as e:
            rc = e.code
    return rc, b.getvalue()


def row(F, st, pats=None, cores=0, cpu=3600.0, reason=None, det=None, wall=None, cegar=None, x=None):
    r = {"freed": list(F), "status": st, "patterns": pats, "cores": cores, "cpu_s": cpu, "cap_reason": None, "detail": det or [],
         "xcheck_cores": x if x is not None else ("UNSAT" if cores else None)}
    if reason:
        r["reason"] = reason
    if wall is not None:
        r["wall_s"], r["cegar_s"] = wall, cegar
    return r


SOLVED = [{"verdict": "SOLVED", "scheme": {"key": "KR", "support": 137, "valid": True}}]
r27 = [F for F in reps if s_of(F) == 27]; r28 = [F for F in reps if s_of(F) == 28]; L = r28[-5:]
low = r27 + r28[:-5]
srows = [[list(F), "UNSAT", 20.0, 0, None, []] for F in low]
srows[0][1] = "ALL_REFUTED"; srows[0][3] = 3; srows[0][5] = [["infeasible_all_fields", []]]
raw = gzip.compress(json.dumps({"header": {}, "clean": True, "rows": srows}).encode(), mtime=0)
p16 = os.path.join(tmp, "p16"); os.makedirs(os.path.join(p16, "sets16"))
open(os.path.join(p16, "q3snap.json.gz"), "wb").write(raw)
man16 = dict(man0); man16["q3_snapshot_sha256"] = hashlib.sha256(raw).hexdigest()
TALL = [L[0], low[3]]
S28SETS = L[1:]
man16["files"] = {"E16_T": {"sets": 1, "sets_sha256": sha_sets([L[0]])}, "E16_S28": {"sets": 4, "sets_sha256": sha_sets(S28SETS)}}
manf16 = os.path.join(p16, "sets16", "manifest16.json"); json.dump(man16, open(manf16, "w"))
json.dump([list(F) for F in TALL], open(os.path.join(p16, "sets16", "E16_T_all.json"), "w"))
p14d = os.path.join(tmp, "p14"); p17d = os.path.join(tmp, "p17"); os.makedirs(p14d); os.makedirs(p17d)
open(os.path.join(p17d, "r14c.py"), "w").write("".join(f"{k} = {v}          # c\n" for k, v in M.LIMITS.items()))


def mk(base, name, rows, hdr, hits=None, missing=0, done=False, shard=None):
    os.makedirs(os.path.join(base, name), exist_ok=True)
    FOLD[name] = dict(rows=rows, hdr=hdr, hits=hits or [], missing=missing)
    open(os.path.join(base, name, "shard_0.jsonl"), "w").write(shard if shard is not None else json.dumps(hdr) + "\n")
    d = os.path.join(base, name, "DONE")
    if done:
        open(d, "w").write("x")
    elif os.path.exists(d):
        os.remove(d)


V1 = [low[i] for i in range(11)]
V1R = ["second_solver_timeout"] * 7 + ["cegar_time_limit_6000_s"] * 3 + ["cegar_timeout_7200_s"]
mk(p14d, "E16_G0", {F: row(F, "UNDECIDED", reason=V1R[i]) for i, F in enumerate(V1)}, hdr16("E16_G0", V1))
mk(p14d, "E16_T", {L[0]: row(L[0], "UNDECIDED", reason="second_solver_timeout", cores=1, x="TIMEOUT")}, hdr16("E16_T", [L[0]]))
S28ROWS = {L[1]: row(L[1], "UNSAT", pats=0), L[2]: row(L[2], "UNDECIDED", reason="cegar_time_limit_6000_s"),
           L[3]: row(L[3], "UNDECIDED", det=[{"verdict": "undecided", "reason": "set_decision_budget"}]),
           L[4]: row(L[4], "UNDECIDED", reason="second_solver_timeout", cores=2, x="TIMEOUT")}
mk(p14d, "E16_S28", dict(S28ROWS), hdr16("E16_S28", S28SETS))
mk(p14d, "E16_X", {L[4]: row(L[4], "INTERRUPTED")}, hdr16("E16_X", [L[4]]))
# V2 candidates: 10 decided near-limit rows in E16_S29, one without a cegar time
r29 = [F for F in reps if s_of(F) == 29][:11]
R29 = {F: row(F, "ALL_REFUTED", pats=2, cores=2, wall=4000, cegar=900 + i) for i, F in enumerate(r29[:10])}
R29[r29[10]] = row(r29[10], "ALL_REFUTED", pats=2, cores=2, wall=3500)
R29[r29[10]].pop("cegar_s", None)
mk(p14d, "E16_S29", R29, hdr16("E16_S29", r29))
man16["files"]["E16_S29"] = {"sets": 11, "sets_sha256": sha_sets(r29)}; json.dump(man16, open(manf16, "w"))
sets17 = os.path.join(tmp, "sets17")


def build(outd):
    sys.argv = ["make_sets17.py", p14d, p16, outd]
    rc, out = quiet(MS.main)
    return rc, json.load(open(os.path.join(outd, "manifest17.json")))


rc, m17 = build(sets17)
lj = lambda n, d=sets17: [tuple(F) for F in json.load(open(os.path.join(d, n + ".json")))]
ok("make_sets17: E17_T holds T's second-solver time-out", lj("E17_T") == [L[0]])
ok("make_sets17: E17_S28 holds the cegar time-out and the time-out hidden by X's INTERRUPTED row", sorted(lj("E17_S28")) == sorted([L[2], L[4]]))
ok("make_sets17: V1 is G0's 11 undecided sets with their reasons", lj("E17_V1") == sorted(V1) and len(m17["v1_rows"]) == 11)
ok("make_sets17: a pattern-level undecided set is listed by reason, not run",
   m17["not_run_undecided"].get("patterns_undecided:set_decision_budget", {}).get("list") == [list(L[3])])
ok("make_sets17: blocks record completability (S28 has a set outside C17, T none)",
   m17["blocks"]["E17_S28"]["completable"] is False and m17["blocks"]["E17_T"]["completable"] is True)
ok("make_sets17: V2 takes the 10 rows with a cegar time", sorted(lj("E17_V2")) == sorted(r29[:10]))
ok("make_sets17: Phase 16 shard digests recorded", set(m17["phase16_shards"]) >= {"E16_T/shard_0.jsonl", "E16_G0/shard_0.jsonl", "E16_X/shard_0.jsonl"})
FOLD["E16_S28"]["hdr"] = dict(FOLD["E16_S28"]["hdr"], code_sha256="other")
rc, mb = build(os.path.join(tmp, "sets17b"))
ok("make_sets17: an unclean Phase 16 folder lists its sets and does not stop the build",
   rc in (None, 0) and mb["unclean_folders"] == ["E16_S28"] and not lj("E17_S28", os.path.join(tmp, "sets17b"))
   and any(k.startswith("unclean folder: E16_S28") for k in mb["not_run_undecided"]) and lj("E17_T", os.path.join(tmp, "sets17b")) == [L[0]])
FOLD["E16_S28"]["hdr"] = hdr16("E16_S28", S28SETS)
manf = os.path.join(sets17, "manifest17.json")
ok("cls maps the three reasons", M.cls("second_solver_timeout") == "second_solver" and M.cls("cegar_timeout_7200_s") == "cegar")
try:
    M.cls("second_solver_no_output"); strict = False
except ValueError:
    strict = True
ok("cls refuses a reason outside the three", strict)
rc, out = quiet(M.regress, p14d, p16, os.path.join(tmp, "o16.json"), os.path.join(tmp, "o17.json"))
ok("regress: equal without Phase 17 rows (exit 0)", rc == 0 and json.loads(out)["equal"])
FOLD["E16_S28"]["cpu"] = 1.5
rc, out = quiet(M.regress, p14d, p16, os.path.join(tmp, "o16.json"), os.path.join(tmp, "o17.json"))
ok("regress: the folders' CPU is not compared", rc == 0)


def st(name):
    rc, out = quiet(M.strata, p14d, p17d, p16, manf, os.path.join(tmp, name + ".json"))
    return rc, json.load(open(os.path.join(tmp, name + ".json")))


VS = lj("E17_V1"); V2S = lj("E17_V2")
good1 = {F: row(F, "ALL_REFUTED" if F == low[0] else "UNSAT", pats=3 if F == low[0] else 0, cpu=7200.0) for F in V1}
good2 = {F: row(F, "ALL_REFUTED", pats=2, cores=2, cpu=5400.0) for F in V2S}
rc, s0 = st("s0")
ok("strata: T and S28 incomplete before Phase 17; V1 and V2 pending", rc == 0 and not s0["T"]["complete"] and not s0["strata"]["28"]["complete"]
   and s0["phase17"]["v1_state"] == "pending" and s0["phase17"]["v2_state"] == "pending")
mk(p17d, "E17_T", {L[0]: row(L[0], "ALL_REFUTED", pats=1, cores=1, wall=9000, cegar=1000)}, hdr17("E17_T", [L[0]]))
rc, s1 = st("s1")
ok("strata: Phase 17 rows not used before V2 has passed", not s1["T"]["complete"] and s1["phase17"]["phase17_rows_used"] is False)
ok("strata: a listed set whose Phase 17 row is not used is labelled so, with the manifest's reason",
   "undecided: second_solver_timeout (Phase 17 rows not used: V2 not passed)" in s1["T"]["undecided_by_reason"])
T17 = dict(FOLD["E17_T"]["rows"])
mk(p17d, "E17_T", {L[0]: row(L[0], "SOLVED", det=SOLVED)}, hdr17("E17_T", [L[0]]), hits=["HIT_t.json"])
rc, s1h = st("s1h")
ok("strata: SOLVED rows and HIT files of unused Phase 17 folders are still reported (exit 2)", rc == 2 and s1h["solved_rows"]
   and any(h.startswith("E17_T/") for h in s1h["hit_files"]) and s1h["phase17"]["phase17_rows_used"] is False)
mk(p17d, "E17_T", T17, hdr17("E17_T", [L[0]]))
mk(p17d, "E17_V2", dict(good2), hdr17("E17_V2", V2S), done=True)
rc, s2 = st("s2")
ok("strata: with V2 passed and V1 pending, T's statement is provisional", s2["T"]["complete"] and s2["T"]["source"]["p17"] == 1
   and s2["T"]["statement"].startswith("PROVISIONAL (V1 pending): ") and s2["phase17"]["provisional"])
ok("strata: provisional flags on the entry and the programme rule", s2["T"]["provisional"] is True and s2["phase17"]["programme_rule"]["provisional"] is True
   and s2["phase17"]["programme_rule"]["met"] is False)
os.makedirs(os.path.join(p17d, "E17_V1"), exist_ok=True); open(os.path.join(p17d, "E17_V1", "FAILED"), "w").write("x run failed")
rc, s2f = st("s2f")
ok("strata: a FAILED file in E17_V1 makes V1 failed and Phase 17 rows unused", s2f["phase17"]["v1_state"] == "failed"
   and s2f["phase17"]["phase17_rows_used"] is False and not s2f["T"]["complete"])
os.remove(os.path.join(p17d, "E17_V1", "FAILED")); os.rmdir(os.path.join(p17d, "E17_V1"))
mk(p17d, "E17_V1", dict(good1), hdr17("E17_V1", VS), done=True)
rc, s3 = st("s3")
ok("strata: with V1 passed, T complete from Phase 17, no flag", s3["T"]["complete"] and not s3["T"]["statement"].startswith("PROVISIONAL")
   and "XCORE_TIMEOUT 43200" in s3["T"]["statement"] and "closed without an agreement check" not in s3["T"]["statement"])
ok("strata: closed table with time after the cegar step", s3["phase17"]["closed_table"][0]["time_after_cegar_s"] == 8000.0)
mk(p17d, "E17_T", T17, hdr17("E17_T", [L[0]]), shard=json.dumps(hdr17("E17_T", [L[0]])) + "\n" + json.dumps({"note": "second solver disagrees"}) + "\n")
rc, s3d = st("s3d")
ok("strata: a recorded second-solver disagreement in a C17 folder: no Phase 17 row used, reason stated", not s3d["T"]["complete"]
   and s3d["phase17"]["phase17_rows_used"] is False and s3d["phase17"]["second_solver_disagreements_in"] == ["E17_T"]
   and s3d["phase17"]["rows_unused_reason"].startswith("a second-solver disagreement in Phase 17"))
mk(p17d, "E17_T", T17, hdr17("E17_T", [L[0]]))
g = dict(good1)
for F in V1[3:7]:
    g[F] = row(F, "UNDECIDED", reason="second_solver_timeout")
mk(p17d, "E17_V1", g, hdr17("E17_V1", VS), done=True)
rc, s4 = st("s4")
ok("strata: a V1 second-solver shortfall flags T's closure in the statement", s4["T"]["complete"]
   and "closed without an agreement check of their class in V1: 1 second-solver-class sets" in s4["T"]["statement"])
ok("strata: the programme rule is not met with a closure of an unchecked class", s4["phase17"]["programme_rule"]["met"] is False
   and s4["phase17"]["programme_rule"]["closures_of_unchecked_class_used"] == {"second_solver": 1} and s4["T"]["unchecked_classes"] == ["second_solver"])
g = dict(good1); g[V1[1]] = row(V1[1], "ALL_REFUTED", pats=1)
mk(p17d, "E17_V1", g, hdr17("E17_V1", VS), done=True)
rc, s5 = st("s5")
ok("strata: after a V1 disagreement Phase 17 rows are not used", not s5["T"]["complete"] and s5["phase17"]["v1_state"] == "failed")
mk(p17d, "E17_V1", dict(good1), hdr17("E17_V1", VS), done=True)
mk(p17d, "E17_S28", {L[2]: row(L[2], "UNDECIDED", reason="cegar_time_limit_42000_s"), L[4]: row(L[4], "INTERRUPTED")}, hdr17("E17_S28", [L[2], L[4]]))
rc, s6 = st("s6")
u = s6["strata"]["28"]["undecided_by_reason"]
ok("strata: labels: raised limit, interrupted, pattern-level", "undecided: cegar_time_limit_42000_s (at the raised limits)" in u
   and any(k.startswith("undecided: interrupted or errored in Phase 17, not at a limit") for k in u)
   and "undecided: patterns_undecided:set_decision_budget" in u)
ok("strata: a C17 row replacing Phase 16's INTERRUPTED row is no conflict", not s6["conflicts"])
ok("strata: undecided replaced rows go to the undecided table", len(s6["phase17"]["undecided_table"]) == 2)
os.remove(os.path.join(p17d, "E17_S28", "shard_0.jsonl")); os.rmdir(os.path.join(p17d, "E17_S28")); del FOLD["E17_S28"]
rc, s7 = st("s7")
u7 = s7["strata"]["28"]["undecided_by_reason"]
s17d = os.path.join(tmp, "sets17d"); os.makedirs(s17d)
for n in os.listdir(sets17):
    open(os.path.join(s17d, n), "w").write(open(os.path.join(sets17, n)).read())
md = json.load(open(manf)); md["not_run_undecided"] = {"NOT_EXHAUSTED:patterns (manifest)": md["not_run_undecided"].pop("patterns_undecided:set_decision_budget")}
json.dump(md, open(os.path.join(s17d, "manifest17.json"), "w"))
rc, out = quiet(M.strata, p14d, p17d, p16, os.path.join(s17d, "manifest17.json"), os.path.join(tmp, "s7d.json"))
ok("strata: a set listed as not run is labelled with the manifest's reason",
   "undecided: NOT_EXHAUSTED:patterns (manifest)" in json.load(open(os.path.join(tmp, "s7d.json")))["strata"]["28"]["undecided_by_reason"])
ok("strata: listed sets without a Phase 17 row are labelled not run, by the manifest's reason (not X's INTERRUPTED row)",
   "undecided: cegar_time_limit_6000_s (not run in Phase 17)" in u7 and "undecided: second_solver_timeout (not run in Phase 17)" in u7)
mk(p17d, "E17_S28", {L[1]: row(L[1], "UNSAT", pats=0), L[2]: row(L[2], "UNSAT", pats=0)}, hdr17("E17_S28", [L[2], L[4]]))
rc, s8 = st("s8")
ok("strata: a C17 row for a set Phase 16 decided is a conflict (exit 2)", rc == 2 and len(s8["conflicts"]) == 1)
mk(p17d, "E17_S28", {L[2]: row(L[2], "SOLVED", det=SOLVED)}, hdr17("E17_S28", [L[2], L[4]]), hits=["HIT_x.json"])
rc, s9 = st("s9")
ok("strata: a SOLVED row and a HIT file exit 2", rc == 2 and s9["solved_rows"] and s9["hit_files"])
mk(p17d, "E17_S28", {L[2]: row(L[2], "UNSAT", pats=0)}, hdr17("E17_S28", [L[2], L[4]], code="C"))
rc, s10 = st("s10")
ok("strata: a Phase 17 folder with Phase 14's code SHA is unclean, its stratum incomplete", not s10["folders"]["E17_S28"]["clean"])
os.remove(os.path.join(p17d, "E17_S28", "shard_0.jsonl")); os.rmdir(os.path.join(p17d, "E17_S28")); del FOLD["E17_S28"]
open(os.path.join(p14d, "E16_T", "shard_0.jsonl"), "a").write("{}\n")
rc, s11 = st("s11")
ok("strata: a changed Phase 16 shard file exits 5", rc == 5 and s11["phase17"]["errors"])
mk(p14d, "E16_T", FOLD["E16_T"]["rows"], FOLD["E16_T"]["hdr"])
os.makedirs(os.path.join(p14d, "E16_Z9")); open(os.path.join(p14d, "E16_Z9", "shard_0.jsonl"), "w").write("{}\n")
rc, s11b = st("s11b")
ok("strata: a Phase 16 shard file not in manifest17 exits 5", rc == 5 and any("not in manifest17" in e for e in s11b["phase17"]["errors"]))
os.remove(os.path.join(p14d, "E16_Z9", "shard_0.jsonl")); os.rmdir(os.path.join(p14d, "E16_Z9"))
mk(p14d, "E16_T", FOLD["E16_T"]["rows"], FOLD["E16_T"]["hdr"])
open(os.path.join(p17d, "r14c.py"), "w").write("XCORE_TIMEOUT = 3600          # c\nCEGAR_TIME_LIMIT = 42000      # c\nCERT_END = 43000              # c\nCEGAR_TIMEOUT = 43200         # c\n")
rc, s12 = st("s12")
ok("strata: limits of r14c.py differing from the registration exit 5", rc == 5)
open(os.path.join(p17d, "r14c.py"), "w").write("".join(f"{k} = {v}          # c\n" for k, v in M.LIMITS.items()))
os.makedirs(os.path.join(p17d, "E17_S30")); open(os.path.join(p17d, "E17_S30", "STOP"), "w").write("V1 failed: x")
rc, s13s = st("s13s")
ok("strata: a block folder holding only a STOP (stopped before its pass) is skipped", rc == 0 and "E17_S30" not in s13s["folders"])
os.remove(os.path.join(p17d, "E17_S30", "STOP")); os.rmdir(os.path.join(p17d, "E17_S30"))
_v1 = M.v1
def _boom(*a, **k):
    raise RuntimeError("evaluation error (synthetic)")
M.v1 = _boom
rc, s13e = st("s13e")
M.v1 = _v1
ok("strata: an exception of V1's evaluation gives V1 'pending' with the error, not 'failed', and the report is written",
   rc == 0 and s13e["phase17"]["v1_state"] == "pending" and s13e["phase17"]["provisional"] is True)
rc, s13r = st("s13")
ok("strata: programme rule records V1 and V2", s13r["phase17"]["programme_rule"]["v1_passed"] and s13r["phase17"]["programme_rule"]["v2_passed"])
# cleanq
for kw, want in (({}, 0), ({"hits": ["HIT_y.json"]}, 6), ({"missing": 1}, 3)):
    mk(p17d, "E17_T", FOLD["E17_T"]["rows"], hdr17("E17_T", [L[0]]), **kw)
    ok(f"cleanq: {kw or 'clean'} exits {want}", quiet(M.cleanq, p17d, "E17_T", manf)[0] == want)
mk(p17d, "E17_T", FOLD["E17_T"]["rows"], hdr17("E17_T", [L[0]], cap=1000))
ok("cleanq: pattern cap 1,000 is a header mismatch (exit 4)", quiet(M.cleanq, p17d, "E17_T", manf)[0] == 4)
mk(p17d, "E17_T", FOLD["E17_T"]["rows"], hdr17("E17_T", [L[0]]))
# V1
def v1rc(rows, **kw):
    mk(p17d, "E17_V1", rows, kw.get("hdr") or hdr17("E17_V1", VS), done=True)
    rc, out = quiet(M.v1, p17d, p16, manf)
    return rc, json.loads(out)
rc, o = v1rc(dict(good1))
ok("v1: all decided and agreeing (exit 0), both classes checked", rc == 0 and o["second_class_checked"] and o["cegar_class_checked"])
g = dict(good1)
for F in V1[2:7]:
    g[F] = row(F, "UNDECIDED", reason="second_solver_timeout")
rc, o = v1rc(g)
ok("v1: a shortfall passes with the second-solver class unchecked", rc == 0 and not o["second_class_checked"])
g = dict(good1); g[V1[1]] = row(V1[1], "ALL_REFUTED", pats=1)
ok("v1: a status disagreement with Q3 exits 3", v1rc(g)[0] == 3)
g = dict(good1); g[V1[0]] = row(V1[0], "ALL_REFUTED", pats=4)
ok("v1: more patterns than Q3 exits 3", v1rc(g)[0] == 3)
g = dict(good1); g[V1[2]] = row(V1[2], "SOLVED", det=SOLVED)
ok("v1: a support-137 scheme exits 4", v1rc(g)[0] == 4)
g = dict(good1); del g[V1[3]]
rc, o = v1rc(g)
ok("v1: a missing set counts as not decided (exit 0, listed)", rc == 0 and o["missing"] == [list(V1[3])])
ok("v1: the Phase 14 code SHA in the header exits 2", v1rc(dict(good1), hdr=hdr17("E17_V1", VS, code="C"))[0] == 2)
def v1p(rows, hdr=None, shard=None):
    mk(p17d, "E17_V1", rows, hdr or hdr17("E17_V1", VS), shard=shard)
    rc, out = quiet(M.v1, p17d, p16, manf, True)
    return rc
ok("v1 --partial: rows so far agreeing exit 0, an unclean header is not judged", v1p({F: good1[F] for F in V1[:4]}) == 0
   and v1p({F: good1[F] for F in V1[:4]}, hdr=hdr17("E17_V1", VS, code="C")) == 0)
g = {F: good1[F] for F in V1[:4]}; g[V1[1]] = row(V1[1], "ALL_REFUTED", pats=1)
ok("v1 --partial: a disagreement among the rows so far exits 3", v1p(g) == 3)
g = {F: good1[F] for F in V1[:4]}; g[V1[2]] = row(V1[2], "SOLVED", det=SOLVED)
ok("v1 --partial: a hit among the rows so far exits 4", v1p(g) == 4)
h = hdr17("E17_V1", VS)
ok("v1: a recorded second-solver disagreement exits 3 (partial and final)",
   v1p({F: good1[F] for F in V1[:4]}, shard=json.dumps(h) + "\n" + json.dumps({"note": "second solver disagrees with the first"}) + "\n") == 3
   and quiet(M.v1, p17d, p16, manf)[0] == 3)
emp = os.path.join(tmp, "p17empty"); os.makedirs(emp)
ok("v1 --partial: no E17_V1 folder yet exits 0", quiet(M.v1, emp, p16, manf, True)[0] == 0)
s17c = os.path.join(tmp, "sets17c"); os.makedirs(s17c)
for n in os.listdir(sets17):
    open(os.path.join(s17c, n), "w").write(open(os.path.join(sets17, n)).read())
mc = json.load(open(manf)); mc["v1_rows"] = [dict(x, reason="second_solver_timeout") for x in mc["v1_rows"]]
json.dump(mc, open(os.path.join(s17c, "manifest17.json"), "w"))
mk(p17d, "E17_V1", dict(good1), hdr17("E17_V1", VS), done=True)
rc, out = quiet(M.v1, p17d, p16, os.path.join(s17c, "manifest17.json")); o = json.loads(out)
ok("v1: a class with no V1 set is unchecked", rc == 0 and o["total"]["cegar"] == 0 and o["cegar_class_checked"] is False and o["second_class_checked"])
mc["files"]["E17_V1"]["sets"] = 0; json.dump(mc, open(os.path.join(s17c, "manifest17.json"), "w"))
ok("v_state: no V1 set gives 'none'", M.v_state(p17d, p14d, p16, os.path.join(s17c, "manifest17.json"))["v1"][0] == "none")
ca = os.path.join(tmp, "cap17_amendment")
rec = {}
for txt in ("3000 ledger=P17.cap1\n", "3000", "2000 ledger=P17.cap1\n", "5000 ledger=P17.cap1\n", "3000 ledger=P17 cap1\n", "3000 ledger=a\n\n"):
    open(ca, "w", newline="").write(txt); rec[txt] = M.cap_record(ca)
ok("cap_record: a valid amendment is in force with its digest; malformed, lowered, too high or two-line ones are invalid",
   rec["3000 ledger=P17.cap1\n"]["cap_in_force_h"] == 3000.0 and rec["3000 ledger=P17.cap1\n"]["cap_amendment"]["valid"]
   and len(rec["3000 ledger=P17.cap1\n"]["cap_amendment"]["sha256"]) == 64
   and all(rec[k]["cap_amendment"]["valid"] is False and rec[k]["cap_in_force_h"] is None for k in rec if k != "3000 ledger=P17.cap1\n")
   and M.cap_record(os.path.join(tmp, "none"))["cap_in_force_h"] == 2500.0)
mk(p17d, "E17_V1", dict(good1), hdr17("E17_V1", VS), done=True)
# V2
src2 = {F: R29[F] for F in r29[:10]}
def v2rc(rows):
    mk(p17d, "E17_V2", rows, hdr17("E17_V2", V2S), done=True)
    rc, out = quiet(M.v2, p17d, p14d, p16, manf)
    return rc, json.loads(out)
rc, o = v2rc({F: row(F, "ALL_REFUTED", pats=2 if i else 3, cores=2) for i, F in enumerate(V2S)})
ok("v2: same status with a count differing passes (counts reported, 9 equal)", rc == 0 and o["equal_counts"] == 9)
ok("v2: a status disagreement exits 3", v2rc({F: row(F, "UNSAT" if i == 0 else "ALL_REFUTED", pats=2, cores=2) for i, F in enumerate(V2S)})[0] == 3)
ok("v2: 7 of 10 decided exits 2", v2rc({F: row(F, "UNDECIDED" if i < 3 else "ALL_REFUTED", pats=2, cores=2,
                                              reason="second_solver_timeout" if i < 3 else None) for i, F in enumerate(V2S)})[0] == 2)
ok("v2: a missing set exits 2", v2rc({F: row(F, "ALL_REFUTED", pats=2, cores=2) for F in V2S[1:]})[0] == 2)
mk(p17d, "E17_V2", dict(good2), hdr17("E17_V2", V2S), done=True)
# pilot
P = [json.loads(l) for l in open(os.path.join(HERE, "pilot", "E17_P_rows.jsonl")) if '"header"' not in l]
pf = os.path.join(tmp, "pilot.jsonl")
open(pf, "w").write("".join(json.dumps(p) + "\n" for p in P))
PS = [tuple(sorted(p["freed"])) for p in P]
mk(p17d, "E17_T", {F: row(F, "ALL_REFUTED", pats=p["patterns"], cores=p["cores"]) for F, p in zip(PS, P)}, hdr17("E17_T", [L[0]]))
ok("pilot: same status exits 0", quiet(M.pilot, p17d, manf, pf)[0] == 0)
FOLD["E17_T"]["rows"][PS[1]] = row(PS[1], "UNSAT", pats=0)
ok("pilot: a status disagreement exits 3", quiet(M.pilot, p17d, manf, pf)[0] == 3)
del FOLD["E17_T"]["rows"][PS[1]]
ok("pilot: a pilot set not run exits 1", quiet(M.pilot, p17d, manf, pf)[0] == 1)
# project and interrupted
for n in list(FOLD):
    if n.startswith("E17_") and n != "E17_V2":
        d = os.path.join(p17d, n)
        for f in os.listdir(d):
            os.remove(os.path.join(d, f))
        os.rmdir(d); del FOLD[n]
mk(p17d, "E17_V2", {F: row(F, "ALL_REFUTED", pats=2, cores=2, cpu=3600.0) for F in V2S}, hdr17("E17_V2", V2S), done=True)
json.dump({"cpu_s": 10 * 3600.0}, open(os.path.join(p17d, "E17_V2", "cpu_0.json"), "w"))
mk(p17d, "E17_V1", {F: row(F, "UNSAT", pats=0, cpu=7200.0) for F in V1}, hdr17("E17_V1", VS))
json.dump({"cpu_s": 11 * 7200.0}, open(os.path.join(p17d, "E17_V1", "cpu_0.json"), "w"))
pooled = (sum(p["cpu_s"] for p in P) + 7 * 7200) / 10 / 3600
pm = max(pooled, sum(p["cpu_s"] for p in P) / len(P) / 3600)
rc, out = quiet(M.project, p17d, p16, manf, 2100.0, 53, "E17_T"); o = json.loads(out)
ok("project: E17_T's mean from the pilot and V1 second-solver rows (not V2's), at least the pilot mean; V1's CPU not counted", rc == 0
   and abs(o["mean_cpu_h"]["second_solver"] - pm) < 0.01 and o["reference_rows"] == {"second_solver": 10, "cegar": 4}
   and o["reference_rows_c17"] == {"second_solver": 0, "cegar": 0} and o["used_h_without_V1"] == 10.0)
need = 10.0 + 1.2 * pm + pm
ok("project: fits just above used + 1.2 x projection + one wave", quiet(M.project, p17d, p16, manf, need + 0.01, 53, "E17_T")[0] == 0
   and quiet(M.project, p17d, p16, manf, need - 0.01, 53, "E17_T")[0] == 1)
rc, out = quiet(M.project, p17d, p16, manf, 2100.0, 53, "E17_S28"); o = json.loads(out)
ok("project: without a C17 cegar row the cegar mean is at least 28 h", o["sets_by_class"] == {"second_solver": 1, "cegar": 1} and o["mean_cpu_h"]["cegar"] == 28.0)
mk(p17d, "E17_S28", {L[2]: row(L[2], "UNDECIDED", reason="cegar_timeout_43200_s", cpu=36000.0)}, hdr17("E17_S28", [L[2], L[4]]))
rc, out = quiet(M.project, p17d, p16, manf, 2100.0, 53, "E17_T"); o = json.loads(out)
ok("project: with a C17 cegar row the cegar mean is the pooled mean of V1's and C17's rows", abs(o["mean_cpu_h"]["cegar"] - 3.6) < 1e-9
   and o["reference_rows_c17"] == {"second_solver": 0, "cegar": 1})
os.remove(os.path.join(p17d, "E17_S28", "shard_0.jsonl")); os.rmdir(os.path.join(p17d, "E17_S28")); del FOLD["E17_S28"]
d = os.path.join(p17d, "E17_V1")
for f in os.listdir(d):
    os.remove(os.path.join(d, f))
os.rmdir(d); del FOLD["E17_V1"]
rc, out = quiet(M.project, p17d, p16, manf, 2100.0, 53, "E17_S28"); o = json.loads(out)
ok("project: a class without reference rows uses 28 h", o["mean_cpu_h"]["cegar"] == 28.0)
mk(p17d, "E17_T", {L[0]: row(L[0], "ALL_REFUTED", pats=1, cores=1, cpu=36000.0)}, hdr17("E17_T", [L[0]]),
   shard=json.dumps({"header": True}) + "\n" + json.dumps(row(L[0], "INTERRUPTED", cpu=7200.0)) + "\n" + json.dumps(row(L[0], "ALL_REFUTED", cpu=36000.0)) + "\n")
ok("project: a block's finished sets are not counted again", json.loads(quiet(M.project, p17d, p16, manf, 2100.0, 53, "E17_T")[1])["sets"] == 0)
ok("interrupted: CPU of INTERRUPTED rows from the shard files", json.loads(quiet(M.interrupted, p17d, "E17_T")[1]) == {"qdir": "E17_T", "rows": 1, "cpu_h": 2.0})
ok("reason_of: pattern-level, NOT_EXHAUSTED and missing rows", M.reason_of(None) == "no row"
   and M.reason_of({"status": "NOT_EXHAUSTED", "cap_reason": "patterns"}) == "NOT_EXHAUSTED:patterns"
   and M.reason_of({"status": "UNDECIDED", "detail": [{"verdict": "undecided", "reason": "ps_timeout"}]}) == "patterns_undecided:ps_timeout")
print("SYNTH17_OK" if not fails else "SYNTH17_FAILED %d" % len(fails))
sys.exit(1 if fails else 0)
