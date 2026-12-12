"""t21_synth.py -- checks of make_sets21.py and summarize21.py (PREREG_phase21.md Section 8; not scored).
Prints one line per check and T21_REAL_OK or T21_SYNTH_OK if all pass; exit 1 otherwise.  Run from campaign/phase21_cert
with the driver's environment.

  python t21_synth.py real SETS21
      on the real rows: manifest21's counts, roles, categories and blocks (make_sets21.py's table and the registered
      selections), the set files' digests, and the regression against summarize20 for s = 39 to 42 (summarize21 regress
      with no E21 row).
  python t21_synth.py synth SETS21
      stub rows and records in a scratch tree (summarize21.py, cert21.py and make_sets21.py copied there, their sha256
      printed and compared): cleanq's unclean rules; TC; CTL (agree, disagree, pattern count, undecided, inconclusive, not
      final); the join (checked, digest mismatch, missing, rejected, sat, limit, tail, last attempt wins, rejected then
      checked with other or the same proof bytes, cap); E21_H (h_s, C2_Q3 mismatch); the projection (Q3 shares, u before and
      after E21_H, measured shares, the joined status, the sources of mU and mA); the gate, the admitted term (a re-gate does
      not count its own blocks), the reserve and Section 7's limit; used; tiers, statements, conflicts and partial outcomes
      (entries21); E21_P20's list (make_sets21.py p20); the audit selection and the pool's job list (cert21.Pool).
"""
import contextlib, hashlib, io, json, os, shutil, sys, tempfile, time
from itertools import combinations

HERE = os.path.dirname(os.path.abspath(__file__))
CAMP = os.path.realpath(os.path.join(HERE, ".."))
P14D, P16DIR, P17DIR, P17D = (os.path.join(CAMP, n) for n in ("phase14_cores", "phase16_r6", "phase17_closure", "phase17_cores"))
P20S, P20D, P21D = (os.path.join(CAMP, n) for n in ("phase20_strata", "phase20_cores", "phase21_cores"))
MAN20 = os.path.join(P20S, "sets20", "manifest20.json")
fails = []


def ok(name, cond):
    print(("PASS " if cond else "FAIL ") + name, flush=True)
    if not cond:
        fails.append(name)


def quiet(f, *a):
    with contextlib.redirect_stdout(io.StringIO()) as b:
        try:
            rc = f(*a)
        except SystemExit as e:
            rc = e.code
    return rc, b.getvalue()


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def finish(tag):
    print(tag if not fails else "FAILED %d: %s" % (len(fails), "; ".join(fails)))
    sys.exit(0 if not fails else 1)


def key(F):
    return ",".join(map(str, F))


def unkey(k):
    return tuple(int(x) for x in k.split(","))


SIZES = {"E21_TC": 4, "E21_CTL": 46, "E21_H": 85, "E21_S42": 75, "E21_S41": 540, "E21_S40a": 498, "E21_S40b": 498, "E21_S40c": 498,
         "E21_S39a": 481, "E21_S39b": 481, "E21_S39c": 480, "E21_S39d": 480, "E21_S39e": 480, "E21_S39f": 480, "E21_RH": 2, "E21_RH_TC": 1}
BULKS = {42: ["E21_S42"], 41: ["E21_S41"], 40: ["E21_S40" + c for c in "abc"], 39: ["E21_S39" + c for c in "abcdef"]}


# ---------------------------------------------------------------------------------------------------- real rows
def real(sets21):
    sys.path.insert(0, HERE)
    import summarize21 as S
    for f in ("summarize21.py", "make_sets21.py", "t21_synth.py"):
        print("DIGEST %s %s" % (f, sha(os.path.join(HERE, f))))
    manf = os.path.join(sets21, "manifest21.json")
    m = S.load(manf)
    m20 = json.load(open(MAN20))
    ok("manifest21: block sizes", {n: f["sets"] for n, f in m["files"].items()} == SIZES)
    ok("manifest21: budgets (TC and RH_TC 138, the rest 137)", all(f["budget"] == (138 if n in ("E21_TC", "E21_RH_TC") else 137) for n, f in m["files"].items()))
    sets = {n: [tuple(F) for F in json.load(open(os.path.join(sets21, n + ".json")))] for n in m["files"]}
    ok("set files: SHA-256 and set digests as in manifest21", all(sha(os.path.join(sets21, n + ".json")) == f["sha256"] for n, f in m["files"].items()))
    ok("manifest21: manifest20's SHA-256 and categories at s = 39 to 42", m["manifest20_sha256"] == sha(MAN20)
       and all(m["categories"][str(s)] == m20["categories"][str(s)] for s in S.STRATA))
    man16, canon, q3, snapsha, s_of = S.S20.ctx(P16DIR)
    kh = {}
    for k, v in m["known_hard"].items():
        kh[v["s"]] = kh.get(v["s"], 0) + 1
    ok("manifest21: known-hard sets 22, 28, 30, 5 at s = 39 to 42, equal to manifest20's", [kh.get(s, 0) for s in S.STRATA] == [22, 28, 30, 5]
       and m["known_hard"] == {k: v for k, v in m20["known_hard"].items() if v["s"] in S.STRATA})
    rc = {}
    for v in m["roles"].values():
        rc[v] = rc.get(v, 0) + 1
    ok("manifest21: roles (TC 4, V1 4 + 7, G20_U 8, G20_A 27, H39 to H42 = 22, 28, 30, 5)",
       (rc.get("TC"), rc.get("V1_DECIDED"), rc.get("V1_PILOT"), rc.get("G20_U"), rc.get("G20_A_COST", 0) + rc.get("G20_A_RAND", 0),
        rc.get("H39"), rc.get("H40"), rc.get("H41"), rc.get("H42")) == (4, 4, 7, 8, 27, 22, 28, 30, 5))
    cred = lambda F: (S.credited(q3, F) or {}).get("status")
    tc = sets["E21_TC"]
    ok("E21_TC: one credited Q3 UNSAT set per stratum", sorted(s_of(F) for F in tc) == [39, 40, 41, 42] and all(cred(F) == "UNSAT" for F in tc))
    ctl = sets["E21_CTL"]
    ok("E21_CTL: 46 sets, each with ctl_expected = its credited Q3 status", len(ctl) == 46 and set(map(key, ctl)) == set(m["ctl_expected"])
       and all(m["ctl_expected"][key(F)] == cred(F) for F in ctl))
    ok("E21_CTL: 2 G20_U sets per stratum, all V1 sets, manifest20's G20_A sets of s = 39 to 42",
       all(sum(1 for F in ctl if m["roles"][key(F)] == "G20_U" and s_of(F) == s) == 2 for s in S.STRATA)
       and sum(1 for F in ctl if m["roles"][key(F)].startswith("V1_")) == 11
       and {key(F) for F in ctl if m["roles"][key(F)].startswith("G20_A")} == {k for k, r in m20["roles"].items() if r.startswith("G20_A") and s_of(unkey(k)) in S.STRATA})
    H = sets["E21_H"]
    ok("E21_H: the known-hard sets in descending s", set(map(key, H)) == set(m["known_hard"]) and [s_of(F) for F in H] == sorted((s_of(F) for F in H), reverse=True))
    bulk = {s: [F for b in BULKS[s] for F in sets[b]] for s in S.STRATA}
    ok("bulk blocks: sets of their stratum, canonical, no credited Q3 row, not known-hard, no role",
       all(s_of(F) == s and canon(F) == F and S.credited(q3, F) is None and key(F) not in m["known_hard"] and key(F) not in m["roles"]
           for s in S.STRATA for F in bulk[s]))
    ok("bulk blocks with E21_H: the 5,076 sets without a deciding row (2,904, 1,522, 570, 80)",
       [len(bulk[s]) + sum(1 for F in H if s_of(F) == s) for s in S.STRATA] == [2904, 1522, 570, 80])
    allb = [F for n in m["files"] if n not in ("E21_RH", "E21_RH_TC") for F in sets[n]]
    ok("blocks are disjoint", len(allb) == len(set(allb)))
    rh, rhtc = sets["E21_RH"], sets["E21_RH_TC"]
    ok("rehearsal: credited ALL_REFUTED sets of s = 40 and 41 and a credited UNSAT set of s = 42, outside every role and block",
       [s_of(F) for F in rh] == [40, 41] and all(cred(F) == "ALL_REFUTED" for F in rh) and s_of(rhtc[0]) == 42 and cred(rhtc[0]) == "UNSAT"
       and not ({key(F) for F in rh + rhtc} & set(m["roles"])) and not (set(rh + rhtc) & set(allb))
       and m["rehearsal"] == dict(h=[list(F) for F in rh], tc=list(rhtc[0])))
    nb = sum(len(v) for v in bulk.values())
    na = sum(1 for v in bulk.values() for F in v if int(hashlib.sha256(key(F).encode()).hexdigest(), 16) % 50 == 0)
    print("audit selection on the bulk sets (if all were UNSAT): %d of %d" % (na, nb))
    tmp = tempfile.mkdtemp(prefix="t21_real.")
    os.makedirs(os.path.join(tmp, "cert"))
    assert not [d for d in os.listdir(P21D) if d.startswith("E21_")], "phase21_cores holds E21_ folders"
    rcg, out = quiet(S.regress, P14D, P17D, P20D, P16DIR, P17DIR, MAN20, P21D, os.path.join(tmp, "cert"), manf, os.path.join(tmp, "regress.json"))
    ok("regress: with no E21 row, the entries of s = 39 to 42 equal summarize20's", rcg == 0 and json.loads(out.strip().splitlines()[-1])["equal"])
    shutil.rmtree(tmp, ignore_errors=True)
    finish("T21_REAL_OK")


# ---------------------------------------------------------------------------------------------------- stub rows
CODE21 = "07bd5d96226e06c11fd7f9221ce09045c632076e356ada525b791dbea11e729b"


def core(F):
    return dict(cell=[0, 0, 0], D=1, cells=[[0, 0, 0]], freed_rows=["1" * 27] * len(F))


def r_unsat(F, i, cpu=100.0, **kw):
    r = dict(freed=list(F), budget=137, status="UNSAT", patterns=0, verdicts=[], excepted_primes=[], detail=[], cores=0, residual=0,
             patterns_seen=0, cert_errors=0, cert_timeouts=0, xcheck_cores=None, cegar_s=cpu * 0.9, cap_reason=None, p21_switch=True,
             wall_s=cpu, cpu_s=cpu, rep_index=i, order_pos=i)
    r.update(kw)
    return r


def r_pending(F, i, cpu=500.0, patterns=1, **kw):
    det = [dict(verdict="infeasible_all_fields", core=True, cert_cell=[0, 0, 0], cert_D=[1], core_cells=[[0, 0, 0]],
                freed_rows=["1" * 27] * len(F)) for _ in range(patterns)]
    r = r_unsat(F, i, cpu, status="UNDECIDED", reason="certificate_pending", status_if_certified="ALL_REFUTED", patterns=patterns,
                verdicts=["infeasible_all_fields"], detail=det, cores=patterns, residual=0, cores_list=[core(F) for _ in range(patterns)],
                residual_list=[], xcheck_skipped=True)
    r.update(kw)
    return r


def r_open(F, i, status="NOT_EXHAUSTED", cpu=43200.0, **kw):
    r = r_unsat(F, i, cpu, status=status, patterns=None, detail=[], cap_reason="patterns" if status == "NOT_EXHAUSTED" else None,
                reason=None if status == "NOT_EXHAUSTED" else "cegar_time_limit_42000_s")
    r.update(kw)
    return r


class Tree:
    """A scratch campaign tree: phase21_cert (copies), phase21_cores (stub rows), and links to the real campaign's other
    folders (read only: the earlier phases' modules and rows, Phase 20's pilot)."""
    def __init__(self, sets21):
        self.root = tempfile.mkdtemp(prefix="t21_synth.")
        c = os.path.join(self.root, "campaign")
        self.here = os.path.join(c, "phase21_cert")
        self.p21d = os.path.join(c, "phase21_cores")
        self.cert = os.path.join(self.here, "cert")
        self.sets = os.path.join(self.here, "sets21")
        for d in (self.here, self.p21d, self.cert, os.path.join(self.here, "results")):
            os.makedirs(d)
        for n in os.listdir(CAMP):
            if n not in ("phase21_cert", "phase21_cores", "phase21_rehearsal") and os.path.isdir(os.path.join(CAMP, n)):
                os.symlink(os.path.join(CAMP, n), os.path.join(c, n))
        top = os.path.dirname(CAMP)                        # the run tree's other folders (reverification, ...)
        for n in os.listdir(top):
            if n != "campaign":
                os.symlink(os.path.join(top, n), os.path.join(self.root, n))
        for f in ("summarize21.py", "cert21.py", "make_sets21.py"):
            shutil.copy(os.path.join(HERE, f), self.here)
            same = sha(os.path.join(HERE, f)) == sha(os.path.join(self.here, f))
            print("DIGEST %s %s" % (f, sha(os.path.join(HERE, f))))
            print("copy of %s in the scratch tree: %s" % (f, "equal" if same else "DIFFERS"))
            if not same:
                fails.append("copy of " + f)
        shutil.copytree(sets21, self.sets)
        json.dump(dict(code_sha256=CODE21, all_ok=True), open(os.path.join(self.p21d, "controls.json"), "w"))
        self.manf = os.path.join(self.sets, "manifest21.json")
        self.m = json.load(open(self.manf))
        self.digest = {}

    def write(self, name, rows, header=None, extra_lines=()):
        d = os.path.join(self.p21d, name)
        os.makedirs(d, exist_ok=True)
        f = self.m["files"][name]
        h = dict(header=True, shard=0, scheme="R", K=6, budget=f["budget"], nshards=1, cap=5000, order_seed=f["seed"], reps=f["sets"],
                 sets_file=name + ".json", sets_sha256=f["sets_sha256"], order_sha256="0" * 64, code_sha256=CODE21)
        h.update(header or {})
        shas = {}
        with open(os.path.join(d, "shard_0.jsonl"), "wb") as fo:
            fo.write(json.dumps(h).encode() + b"\n")
            for r in rows:
                line = json.dumps(r).encode()
                fo.write(line + b"\n")
                shas[tuple(r["freed"])] = hashlib.sha256(line).hexdigest()
            for x in extra_lines:
                fo.write(x + b"\n")
        json.dump({"cpu_s": sum(r.get("cpu_s") or 0 for r in rows), "at": time.time()}, open(os.path.join(d, "cpu_0.json"), "w"))
        return shas

    def done(self, name):
        open(os.path.join(self.p21d, name, "DONE"), "w").write("t\n")

    def records(self, recs):
        with open(os.path.join(self.cert, "xcert.jsonl"), "w") as f:
            for r in recs:
                f.write(json.dumps(r) + "\n")

    def cache(self, shas, value=None):
        """The digest cache: the formula digest of each pending row (as if rebuilt), keyed by line SHA-256 and CODE21."""
        for h in shas.values():
            self.digest[h] = value or ("D" + h[:15])
        json.dump({h + ":" + CODE21: v for h, v in self.digest.items()}, open(os.path.join(self.cert, "digest_cache.json"), "w"))

    def sets_of(self, name):
        return [tuple(F) for F in json.load(open(os.path.join(self.sets, name + ".json")))]

    def reset(self):
        for n in os.listdir(self.p21d):
            if n.startswith("E21_"):
                shutil.rmtree(os.path.join(self.p21d, n))
        for f in os.listdir(self.cert):
            os.remove(os.path.join(self.cert, f))
        for f in os.listdir(os.path.join(self.here, "results")):
            os.remove(os.path.join(self.here, "results", f))
        self.digest = {}


def checked(q, F, h, digest, attempt=1, outcome="checked", cpu=200.0, **kw):
    r = dict(job="pending:%s:%s:%s" % (q, key(F), h[:16]), q=q, key=key(F), freed=list(F), row_sha256=h, mode="pending", attempt=attempt,
             pass_="main" if attempt == 1 else "tail", outcome=outcome, cpu_s=cpu, control=q == "E21_CTL",
             build=dict(captured_digest=digest, own_digest=digest, readback_digest=digest, ok=True), build_ok=True,
             check="verified" if outcome == "checked" else None, code21=CODE21, tools=None)
    r.update(kw)
    return r


def synth(sets21):
    print("DIGEST t21_synth.py " + sha(os.path.abspath(__file__)))
    T = Tree(sets21)
    sys.path.insert(0, T.here)
    os.environ["P21_CONTROLS"] = os.path.join(T.p21d, "controls.json")
    import summarize21 as S
    assert os.path.dirname(os.path.abspath(S.__file__)) == T.here
    man16, canon, q3, snapsha, s_of = S.S20.ctx(P16DIR)
    m = T.m

    # ---------------------------------------------------------------- the join
    F0 = (0, 1, 2, 3, 4, 5)
    r0 = r_pending(F0, 0)
    h0 = "a" * 64

    class Dig:
        def get(self, r, h, budget, scheme):
            return "DIG"
    J = lambda recs, dig=Dig(): S.join_row("E21_S42", F0, r0, h0, {checked("E21_S42", F0, h0, "")["job"]: recs} if recs else {}, dig, 137, "R")
    c1 = checked("E21_S42", F0, h0, "DIG")
    ok("join: a checked record with the row's digest: ALL_REFUTED, tier III, ended", J([c1]) == dict(status="ALL_REFUTED", reason=None, ended=True,
       pool_cpu_s=200.0, tier=S.TIER_III, event=None))
    x = J([checked("E21_S42", F0, h0, "OTHER")])
    ok("join: digest mismatch: UNDECIDED certificate_digest_mismatch with an event", x["status"] == "UNDECIDED" and x["reason"] == "certificate_digest_mismatch" and x["event"])
    x = J([checked("E21_S42", F0, h0, "DIG", row_sha256="b" * 64)])
    ok("join: a record of another row (line SHA-256): digest mismatch", x["reason"] == "certificate_digest_mismatch")
    x = J([])
    ok("join: no record: UNDECIDED certificate_pending, not ended", x["status"] == "UNDECIDED" and x["reason"] == "certificate_pending" and not x["ended"])
    for oc in ("rejected", "limit", "crash", "disk"):
        x = J([checked("E21_S42", F0, h0, "DIG", outcome=oc)])
        y = J([checked("E21_S42", F0, h0, "DIG", outcome=oc), checked("E21_S42", F0, h0, "DIG", attempt=2, outcome=oc)])
        ok("join: %s at attempt 1: tail pending (not ended); at attempt 2: certificate_%s (ended)" % (oc, oc),
           x["reason"] == "certificate_tail_pending" and not x["ended"] and y["reason"] == "certificate_" + oc and y["ended"] and y["status"] == "UNDECIDED")
    for oc in ("sat", "construction", "cap"):
        x = J([checked("E21_S42", F0, h0, "DIG", outcome=oc)])
        ok("join: %s: UNDECIDED certificate_%s, ended" % (oc, oc), x["status"] == "UNDECIDED" and x["reason"] == "certificate_" + oc and x["ended"])
    x = J([checked("E21_S42", F0, h0, "DIG", outcome="limit"), checked("E21_S42", F0, h0, "DIG", attempt=2)])
    ok("join: the last attempt wins (limit, then checked: ALL_REFUTED; both attempts' CPU)", x["status"] == "ALL_REFUTED" and x["pool_cpu_s"] == 400.0)
    x = J([checked("E21_S42", F0, h0, "DIG", outcome="rejected", proof_sha256="p1"), checked("E21_S42", F0, h0, "DIG", attempt=2, proof_sha256="p2")])
    ok("join: rejected, then other proof bytes checked: ALL_REFUTED with an event", x["status"] == "ALL_REFUTED" and x["event"])
    x = J([checked("E21_S42", F0, h0, "DIG", outcome="rejected", proof_sha256="p1"), checked("E21_S42", F0, h0, "DIG", attempt=2, proof_sha256="p1")])
    ok("join: rejected, then the same proof bytes checked: UNDECIDED checker_inconsistent", x["status"] == "UNDECIDED" and x["reason"] == "checker_inconsistent")
    x = S.join_row("E21_S42", F0, r_unsat(F0, 0), h0, {}, Dig(), 137, "R")
    ok("join: an UNSAT row is tier I, ended, without a record", x["status"] == "UNSAT" and x["tier"] == S.TIER_I and x["ended"])
    x = J([checked("E21_S42", F0, h0, "DIG", outcome="halt")])
    ok("join: a halt record: certificate_pending, not ended (the attempt runs again)", x["status"] == "UNDECIDED" and x["reason"] == "certificate_pending"
       and not x["ended"])
    x = J([checked("E21_S42", F0, h0, "DIG", outcome="limit"), checked("E21_S42", F0, h0, "DIG", attempt=2, outcome="halt")])
    ok("join: a halt record at attempt 2: not ended", not x["ended"] and x["reason"] == "certificate_pending")
    bad = [("build_ok false", dict(build_ok=False)), ("read-back digest differs", dict(build=dict(captured_digest="DIG", own_digest="DIG", readback_digest="X"))),
           ("own digest differs", dict(build=dict(captured_digest="DIG", own_digest="X", readback_digest="DIG"))),
           ("check not verified", dict(check="rejected")), ("another CODE21", dict(code21="0" * 64))]
    for what, mod in bad:
        x = J([checked("E21_S42", F0, h0, "DIG", **mod)])
        ok("join: a checked record with %s: certificate_record_mismatch (ended, with an event)" % what,
           x["status"] == "UNDECIDED" and x["reason"] == "certificate_record_mismatch" and x["ended"] and x["event"])
    tl = dict(cadical="t1", **{"lrat-check": "t2"})
    JT = lambda rec, tools: S.join_row("E21_S42", F0, r0, h0, {rec["job"]: [rec]}, Dig(), 137, "R", tools)
    ok("join: the record's tools equal selftest.json's: ALL_REFUTED; other tools: certificate_record_mismatch",
       JT(checked("E21_S42", F0, h0, "DIG", tools=tl), tl)["status"] == "ALL_REFUTED"
       and JT(checked("E21_S42", F0, h0, "DIG", tools=dict(tl, cadical="t9")), tl)["reason"] == "certificate_record_mismatch")

    # ---------------------------------------------------------------- cleanq
    s42 = T.sets_of("E21_S42")
    rows = [r_unsat(F, i) for i, F in enumerate(s42)]
    T.write("E21_S42", rows)
    rc, out = quiet(S.cleanq, T.p21d, "E21_S42", T.manf)
    ok("cleanq: a clean complete folder exits 0", rc == 0)
    for what, mod in (("a row without p21_switch", dict(p21_switch=None)), ("a row with xcheck_cores", dict(xcheck_cores="UNSAT")),
                      ("an ALL_REFUTED row", dict(status="ALL_REFUTED"))):
        rr = [dict(r) for r in rows]; rr[3].update(mod)
        if mod.get("p21_switch") is None and "p21_switch" in mod:
            rr[3].pop("p21_switch")
        T.write("E21_S42", rr)
        rc, out = quiet(S.cleanq, T.p21d, "E21_S42", T.manf)
        ok("cleanq: %s is unclean (exit 2)" % what, rc == 2)
    rr = [dict(r) for r in rows]; rr[3] = r_pending(s42[3], 3); rr[3].pop("residual_list")
    T.write("E21_S42", rr)
    ok("cleanq: a pending row without its lists is unclean (exit 2)", quiet(S.cleanq, T.p21d, "E21_S42", T.manf)[0] == 2)
    T.write("E21_S42", rows, header=dict(budget=138))
    ok("cleanq: a header budget other than the manifest's exits 4", quiet(S.cleanq, T.p21d, "E21_S42", T.manf)[0] == 4)
    json.dump(dict(code_sha256="0" * 64), open(os.path.join(T.p21d, "controls.json"), "w"))
    T.write("E21_S42", rows)
    ok("cleanq: controls.json of other code exits 4", quiet(S.cleanq, T.p21d, "E21_S42", T.manf)[0] == 4)
    json.dump(dict(code_sha256=CODE21, all_ok=True), open(os.path.join(T.p21d, "controls.json"), "w"))
    T.write("E21_S42", rows[:-1])
    ok("cleanq: a missing set exits 3", quiet(S.cleanq, T.p21d, "E21_S42", T.manf)[0] == 3)
    T.write("E21_S42", rows)
    open(os.path.join(T.p21d, "E21_S42", "HIT_x.json"), "w").write("{}\n")
    ok("cleanq: a HIT file in a budget-137 folder exits 6", quiet(S.cleanq, T.p21d, "E21_S42", T.manf)[0] == 6)
    T.reset()

    # ---------------------------------------------------------------- TC (Phase 20's TC rows: SOLVED with R-138 schemes)
    tc20 = S.S20.rows20(P20D, "E20_TC")
    tcs = sorted(F for F, r in tc20.items() if r["status"] == "SOLVED")[:4]
    json.dump([list(F) for F in tcs], open(os.path.join(T.sets, "E21_TC.json"), "w"))
    import make_sets21 as MS
    assert os.path.dirname(os.path.abspath(MS.__file__)) == T.here
    m["files"]["E21_TC"].update(sha256=sha(os.path.join(T.sets, "E21_TC.json")), sets_sha256=MS.sets_sha(tcs), sets=4)
    json.dump(m, open(T.manf, "w"))
    base = [dict(tc20[F], p21_switch=True, xcheck_cores=None, rep_index=i, order_pos=i) for i, F in enumerate(tcs)]
    T.write("E21_TC", base)
    rc, out = quiet(S.tc, T.p21d, P16DIR, T.manf)
    ok("TC: four SOLVED rows with R-138 schemes pass (exit 0)", rc == 0)
    for what, r2, want in (("an UNSAT row", r_unsat(tcs[1], 1, budget=138), 3), ("a pending row", r_pending(tcs[1], 1, budget=138), 3),
                           ("a NOT_EXHAUSTED row", r_open(tcs[1], 1, budget=138), 8)):
        b2 = list(base); b2[1] = r2
        T.write("E21_TC", b2)
        ok("TC: %s exits %d" % (what, want), quiet(S.tc, T.p21d, P16DIR, T.manf)[0] == want)
    T.reset()

    # ---------------------------------------------------------------- CTL
    ctl = T.sets_of("E21_CTL")
    exp = m["ctl_expected"]

    def ctl_rows(mods=None):
        mods = mods or {}
        rr = []
        for i, F in enumerate(ctl):
            q = S.credited(q3, canon(F)) or {}
            r = r_unsat(F, i) if exp[key(F)] == "UNSAT" else r_pending(F, i, patterns=max(1, min(q.get("patterns") or 1, 3)))
            if key(F) in mods:
                r = mods[key(F)](F, i)
            rr.append(r)
        shas = T.write("E21_CTL", rr)
        T.cache(shas)
        recs = [checked("E21_CTL", tuple(r["freed"]), shas[tuple(r["freed"])], T.digest[shas[tuple(r["freed"])]]) for r in rr
                if r.get("reason") == "certificate_pending" and key(r["freed"]) not in mods]
        return rr, shas, recs

    def ctl_run(mods=None, drop_rec=False):
        rr, shas, recs = ctl_rows(mods)
        T.records(recs[1:] if drop_rec else recs)
        return S.ctl_eval(T.p21d, T.cert, P16DIR, T.manf, P20D)
    ar = [F for F in ctl if exp[key(F)] == "ALL_REFUTED"]
    un = [F for F in ctl if exp[key(F)] == "UNSAT"]
    e = ctl_run()
    ok("CTL: every set agrees: pass, ended, can_start (%d agree)" % e["agree"], e["result"] == "pass" and e["ended"] and e["can_start"] and e["agree"] == 46)
    e = ctl_run({key(un[0]): lambda F, i: r_open(F, i)})
    ok("CTL: one undecided set: still a pass", e["result"] == "pass" and len(e["undecided"]) == 1)
    e = ctl_run({key(F): (lambda F, i: r_open(F, i)) for F in un[:4]})
    ok("CTL: four undecided sets: inconclusive", e["result"] == "inconclusive")
    e = ctl_run({key(un[0]): lambda F, i: r_pending(F, i)})
    ok("CTL: an expected UNSAT set with a pending row is not final while its job has not ended", e["result"] == "not final")
    rr, shas, recs = ctl_rows({key(un[0]): lambda F, i: r_pending(F, i)})
    Fx = un[0]
    T.records(recs + [checked("E21_CTL", Fx, shas[Fx], T.digest[shas[Fx]])])
    e = S.ctl_eval(T.p21d, T.cert, P16DIR, T.manf, P20D)
    ok("CTL: an expected UNSAT set certified ALL_REFUTED: disagree, can_start false", e["result"] == "disagree" and not e["can_start"])
    q = S.credited(q3, canon(ar[0])) or {}
    if q.get("cap_reason") is None and q.get("patterns") is not None:
        rr, shas, recs = ctl_rows({key(ar[0]): lambda F, i: r_pending(F, i, patterns=(q.get("patterns") or 0) + 1)})
        T.records(recs + [checked("E21_CTL", ar[0], shas[ar[0]], T.digest[shas[ar[0]]])])
        e = S.ctl_eval(T.p21d, T.cert, P16DIR, T.manf, P20D)
        ok("CTL: more patterns than Q3's credited row: disagree (pattern count)", e["result"] == "disagree" and e["pattern_count"] == [key(ar[0])])
    e = ctl_run(drop_rec=True)
    ok("CTL: a pending row without a record: not final, can_start (45 agree)", e["result"] == "not final" and e["can_start"] and not e["ended"])
    e = ctl_run({key(un[0]): lambda F, i: dict(r_unsat(F, i), xcheck_cores="UNSAT")})
    ok("CTL: an unclean row: unclean", e["result"] == "unclean")
    T.reset()

    # ---------------------------------------------------------------- E21_H
    kh = m["known_hard"]
    H = T.sets_of("E21_H")
    c2r = [F for F in H if (kh[key(F)].get("c2") or {}).get("status") in S.REFUTED]
    s42h = [F for F in H if kh[key(F)]["s"] == 42]
    rr = [r_unsat(F, i) for i, F in enumerate(H)]
    for F in s42h[:1]:
        rr[H.index(F)] = r_open(F, H.index(F))
    T.write("E21_H", rr)
    e = S.hard_eval(T.p21d, T.cert, T.manf, 42)
    ok("E21_H: s = 42 with one NOT_EXHAUSTED row: h = 1, final", e["h"] == 1 and e["final"] and e["sets"] == 5)
    e = S.hard_eval(T.p21d, T.cert, T.manf, 41)
    ok("E21_H: s = 41 all UNSAT: h = 0", e["h"] == 0 and e["final"] and e["decided"] == 30)
    if c2r:
        F = next((F for F in c2r if kh[key(F)]["c2"]["status"] == "ALL_REFUTED" and F != s42h[0]), None)
        if F is not None:
            s = kh[key(F)]["s"]
            e = S.hard_eval(T.p21d, T.cert, T.manf, s)
            ok("E21_H: a set C2_Q3 refuted ALL_REFUTED and decided UNSAT here: a C2_Q3 mismatch (exit 3)",
               e["c2_mismatch"] and quiet(S.hard, T.p21d, T.cert, T.manf, str(s))[0] == 3)
    rr2 = [dict(r) for r in rr]; rr2[H.index(s42h[1])] = r_pending(s42h[1], H.index(s42h[1]))
    T.write("E21_H", rr2)
    e = S.hard_eval(T.p21d, T.cert, T.manf, 42)
    ok("E21_H: a pending row without a record: not final", not e["final"])
    rc, out = quiet(S.pending, T.p21d, T.cert, ["--s", T.manf, "42", "E21_H"])
    rc2, out2 = quiet(S.pending, T.p21d, T.cert, ["--s", T.manf, "41", "E21_H"])
    rc3, out3 = quiet(S.pending, T.p21d, T.cert, ["--main", "E21_H"])
    ok("pending: --s counts the stratum's own unended rows (s = 42: 1, s = 41: 0); --main: 1", out.strip().splitlines()[-1] == "1"
       and out2.strip().splitlines()[-1] == "0" and out3.strip().splitlines()[-1] == "1")
    rr3 = [dict(r) for r in rr]
    rr3[H.index(s42h[1])] = r_unsat(s42h[1], H.index(s42h[1]), status="ERROR")
    del rr3[H.index(s42h[2])]
    T.write("E21_H", rr3)
    e = S.hard_eval(T.p21d, T.cert, T.manf, 42)
    why = {x["freed"]: x["reason"] for x in e["undecided"]}
    ok("E21_H: an ERROR row and a missing row count in h (h = 3 with the NOT_EXHAUSTED row), not final",
       e["h"] == 3 and not e["final"] and why.get(key(s42h[1])) == "ERROR" and why.get(key(s42h[2])) == "no row")
    c2d = [F for F in H if (kh[key(F)].get("c2") or {}).get("status") in S.REFUTED and F not in s42h[:3]]
    if c2d:
        F = c2d[0]
        rr4 = [dict(r) for r in rr]
        rr4[H.index(F)] = r_unsat(F, H.index(F), status="SOLVED", patterns=1)
        T.write("E21_H", rr4)
        e = S.hard_eval(T.p21d, T.cert, T.manf, kh[key(F)]["s"])
        ok("E21_H: SOLVED here against C2_Q3's deciding %s: a C2_Q3 mismatch" % kh[key(F)]["c2"]["status"],
           any(x["freed"] == key(F) and x["phase21"] == "SOLVED" for x in e["c2_mismatch"]))
    else:
        ok("E21_H: a known-hard set with a deciding C2_Q3 row exists for the SOLVED case", False)
    T.reset()

    # ---------------------------------------------------------------- projection, gate, admitted, reserve, used
    m2 = S.load(T.manf)
    Jx = lambda d: {n: ({}, {F: dict(row=r, status=st, reason=None, ended=True, pool_cpu_s=pc, tier=None, event=None, cpu_s=r["cpu_s"] + pc)
                             for F, (r, st, pc) in v.items()}) for n, v in d.items()}
    qs = S.S20.q3_stats(q3, s_of, 42)
    t = S.proj_terms({}, m2, q3, s_of, P20D, 42, 75, {})
    ok("projection: no Phase 21 row: Q3 shares, u = q, mU 1.4 x and mA 2.75 x Q3's means, mH = T = 43,200 s",
       t["shares"] == "Q3" and abs(t["u"] - qs["u"]) < 1e-12 and abs(t["mU"]["value"] - round(1.4 * qs["mean"]["UNSAT"], 1)) < 0.11
       and abs(t["mA"]["value"] - round(2.75 * qs["mean"]["ALL_REFUTED"], 1)) < 0.11 and t["mH"] == 43200.0 and t["T"] == 43200.0)
    per = (1 - qs["a"] - qs["u"]) * 1.4 * qs["mean"]["UNSAT"] + qs["a"] * 2.75 * qs["mean"]["ALL_REFUTED"] + 0 + qs["u"] * 43200.0
    ok("projection: the per-set value is the registered formula (%.1f s)" % per, abs(t["per_set_s"] - per) < 0.2)
    hrows = {F: (r_unsat(F, i, cpu=20000.0), "UNSAT", 0.0) for i, F in enumerate(s42h[:4])}
    hrows[s42h[4]] = (r_open(s42h[4], 4, cpu=40000.0), "NOT_EXHAUSTED", 0.0)
    t = S.proj_terms(Jx({"E21_H": hrows}), m2, q3, s_of, P20D, 42, 75, {})
    ok("projection: E21_H final for s = 42 with h = 1 of 5: u = q x 2/7, mH and T from E21_H's rows",
       t["shares"] == "Q3 with E21_H" and abs(t["u"] - qs["u"] * 2 / 7) < 1e-12 and t["mH"] == 20000.0 and t["T"] == 40000.0)
    bulk = {}
    for i, F in enumerate(s42[:40]):
        if i < 24:
            bulk[F] = (r_unsat(F, i, cpu=300.0), "UNSAT", 0.0)
        elif i < 34:
            bulk[F] = (r_pending(F, i, cpu=600.0), "ALL_REFUTED", 900.0)
        elif i < 36:
            bulk[F] = (r_pending(F, i, cpu=600.0), "UNDECIDED", 50.0)       # a certificate failure: undecided
        else:
            bulk[F] = (r_open(F, i, cpu=30000.0), "NOT_EXHAUSTED", 0.0)
    t = S.proj_terms(Jx({"E21_S42": bulk, "E21_H": hrows}), m2, q3, s_of, P20D, 42, 35, {})
    ok("projection: 40 measured rows: a = 10/40, u = q = (6 + 1)/42, mU and mA from them (shard and pool CPU)",
       t["shares"] == "measured" and abs(t["a"] - 0.25) < 1e-12 and abs(t["u"] - 7 / 42) < 1e-12 and t["mU"]["source"] == "phase21"
       and t["mU"]["value"] == 300.0 and t["mA"]["source"] == "phase21" and t["mA"]["value"] == 1500.0)
    t = S.proj_terms(Jx({"E21_S42": dict(list(bulk.items())[:5])}), m2, q3, s_of, P20D, 42, 70, {42: [111.0, 333.0]})
    ok("projection: fewer than 10 UNSAT rows: mU from Phase 20's G20_U rows", t["mU"]["source"] == "e20_g20u" and t["mU"]["value"] == 222.0)
    # gate, admitted, reserve, used, Section 7's limit
    T.write("E21_S42", [r_unsat(F, i, cpu=300.0) for i, F in enumerate(s42[:10])], header=dict(nshards=1))
    T.write("E21_H", [r_unsat(F, i, cpu=20000.0) for i, F in enumerate(H[:3])])
    rc, out = quiet(S.project, T.p21d, T.cert, P16DIR, T.manf, P20D, 100000.0, 80, 16, "S41")
    g = json.loads(out.strip().splitlines()[-1])
    res = (80 * max(4 * 3600, S.p95([300.0] * 10 + [20000.0] * 3)) + 16 * 2 * 3600 + 120 * 3600) / 3600
    ok("gate: S41 fits a large cap; reserve = W x max(4 h, p95 shard) + pool x max(2 h, p95 pool) + 4 x 30 h (%.1f h)" % res,
       rc == 0 and g["fits"] and abs(g["reserve_h"] - round(res, 1)) < 0.11 and g["admitted_h"] == 0.0)
    rc2, out2 = quiet(S.project, T.p21d, T.cert, P16DIR, T.manf, P20D, g["used"]["total"] + g["reserve_h"] + 1.2 * g["projection_h"] - 1, 80, 16, "S41")
    ok("gate: S41 does not fit a cap just below used + 1.2 x projection + reserve (exit 1)", rc2 == 1 and not json.loads(out2.strip().splitlines()[-1])["fits"])
    json.dump(["E21_S40a", "E21_S40b", "E21_S40c"], open(os.path.join(T.here, "results", "admitted.json"), "w"))
    r40 = json.loads(quiet(S.project, T.p21d, T.cert, P16DIR, T.manf, P20D, 100000.0, 80, 16, "S40")[1].strip().splitlines()[-1])
    r39 = json.loads(quiet(S.project, T.p21d, T.cert, P16DIR, T.manf, P20D, 100000.0, 80, 16, "S39")[1].strip().splitlines()[-1])
    p40 = S.projection(T.p21d, T.cert, P16DIR, T.manf, P20D, "S40")["projection_h"]
    ok("admitted: S40's re-gate does not count its own admitted blocks; S39's gate counts them (1.2 x %.1f h)" % p40,
       r40["admitted_h"] == 0.0 and abs(r39["admitted_h"] - 1.2 * p40) < 0.2)
    json.dump(["E21_S42"], open(os.path.join(T.here, "results", "admitted.json"), "w"))
    T.write("E21_S42", [r_pending(F, i, cpu=300.0) for i, F in enumerate(s42[:10])])
    T.done("E21_S42")
    r41 = json.loads(quiet(S.project, T.p21d, T.cert, P16DIR, T.manf, P20D, 100000.0, 80, 16, "S41")[1].strip().splitlines()[-1])
    ok("admitted: a block whose shards ended counts its 10 unended jobs at max(1 h, mean pool CPU) x 1.2 = 12 h", abs(r41["admitted_h"] - 12.0) < 0.11)
    r7 = json.loads(quiet(S.project, T.p21d, T.cert, P16DIR, T.manf, P20D, 8000.0, 80, 16, "SEC7")[1].strip().splitlines()[-1])
    ok("Section 7: the SEC7 target has no projection of its own; admitted and reserve are reported", r7["projection_h"] == 0.0
       and abs(r7["admitted_h"] - 12.0) < 0.11 and r7["reserve_h"] > 120)
    os.makedirs(os.path.join(T.root, "campaign", "phase21_rehearsal", "E21_RH"))
    json.dump({"cpu_s": 7200.0}, open(os.path.join(T.root, "campaign", "phase21_rehearsal", "E21_RH", "cpu_0.json"), "w"))
    os.makedirs(os.path.join(T.here, "rh", "cert"))
    json.dump({"cpu_s": 3600.0}, open(os.path.join(T.here, "rh", "cert", "cpu.json"), "w"))
    json.dump({"cpu_h": 2.5}, open(os.path.join(T.here, "results", "measurements21.json"), "w"))
    json.dump({"cpu_s": 36000.0}, open(os.path.join(T.cert, "cpu.json"), "w"))
    u = S.used_h(T.p21d, T.cert)
    sh_h = round((3000.0 + 60000.0) / 3600, 2)
    ok("used: shards (cpu files) + pool (cpu.json) + rehearsal (shards and pool) + measurements", u == dict(shards=sh_h, pool=10.0, rehearsal=3.0,
       measurements=2.5, total=round(sh_h + 10.0 + 3.0 + 2.5, 2)))
    shutil.rmtree(os.path.join(T.root, "campaign", "phase21_rehearsal")); shutil.rmtree(os.path.join(T.here, "rh"))
    T.reset()

    # ---------------------------------------------------------------- entries21: tiers, statements, conflicts, partial outcomes
    rows42 = [r_unsat(F, i) if i % 3 else r_pending(F, i) for i, F in enumerate(s42)]
    sh42 = T.write("E21_S42", rows42)
    rowsH = [r_unsat(F, i) if kh[key(F)]["s"] == 42 or i % 2 else r_open(F, i) for i, F in enumerate(H)]
    shH = T.write("E21_H", rowsH)
    T.cache(sh42)
    recs = [checked("E21_S42", tuple(r["freed"]), sh42[tuple(r["freed"])], T.digest[sh42[tuple(r["freed"])]]) for r in rows42 if r["status"] == "UNDECIDED"]
    s41 = T.sets_of("E21_S41")
    cr = next(F for F in (canon(G) for G in combinations(range(23), 6)) if s_of(F) == 41 and S.credited(q3, F) and key(F) not in m["roles"])
    rows41 = [r_unsat(F, i) for i, F in enumerate(s41[:100])] + [r_pending(F, 100 + i) for i, F in enumerate(s41[100:103])]
    sh41 = T.write("E21_S41", rows41 + [r_unsat(cr, 999)])
    T.records(recs)
    open(os.path.join(T.here, "results", "NOT_RUN_CAP_S40"), "w").write("t\n")
    open(os.path.join(T.here, "results", "NOT_RUN_DECISION_S39"), "w").write("t\n")
    p = S.entries21(P14D, P17D, P20D, P16DIR, P17DIR, MAN20, T.p21d, T.cert, T.manf, True)
    e42 = p["entries"][42]
    ok("entries: s = 42 complete with every Phase 21 row decided; tiers add up (UNSAT tier I, checked closures tier III)",
       e42["complete"] and e42["source"]["p21"] == 80 and e42["source"]["none"] == 0 and e42["tiers"][S.TIER_III] == len(recs)
       and sum(e42["tiers"].values()) == sum(v for k, v in e42["status"].items() if k in S.REFUTED))
    ok("entries: s = 42's statement names the tiers and the checked proofs", e42["statement_if_controls_pass"] is not None
       and ("%d checked closures" % len(recs)) in e42["statement_if_controls_pass"])
    e41 = p["entries"][41]
    ok("entries: s = 41 incomplete; its pending rows without a record undecided ('certificate_pending (Phase 21 row)')",
       not e41["complete"] and e41["undecided_by_reason"].get("undecided: certificate_pending (Phase 21 row)", {}).get("sets") == 3)
    ok("entries: a Phase 21 row of a credited set outside the controls is a conflict", any(tuple(x["freed"]) == cr for x in p["conflicts"]))
    ok("entries: s = 40 'not run (cap)' and s = 39 'not run (decision)' for sets with no row",
       "undecided: not run (cap)" in p["entries"][40]["undecided_by_reason"] and "undecided: not run (decision)" in p["entries"][39]["undecided_by_reason"])
    T.reset()

    # ---------------------------------------------------------------- undecided count; Section 7's report and its vetoes
    rowsU = []
    for i, F in enumerate(s42[:70]):
        rowsU.append(r_unsat(F, i, status="ERROR") if i == 0 else r_pending(F, i) if i in (1, 2) else r_unsat(F, i))
    shU = T.write("E21_S42", rowsU)
    T.records([checked("E21_S42", s42[2], shU[s42[2]], "", outcome="limit")])
    T.done("E21_S42")
    rc, out = quiet(S.undecided, T.p21d, T.cert, T.manf, "42")
    ok("undecided: ERROR row 1 + main-pass pending 1 + 5 missing sets = 7 (the tail-pending row is not counted)", out.strip().splitlines()[-1] == "7")
    T.reset()
    plan = os.path.join(T.here, "..", "phase20_strata", "cert", "plan.json")
    pk = sorted({e["key"] for e in json.load(open(plan))["order"] if e["role"] == "control"}) if os.path.exists(plan) else []
    want = {k: json.load(open(os.path.join(T.here, "..", "phase20_strata", "cert", "work", k, "build.json"))).get("captured_digest") for k in pk}
    def s7rec(mode, k, outcome, digest=None, src="phase17_cores/E17_T", r=None, attempt=1):
        F = tuple(unkey(k))
        x = dict(checked("E21_S41", F, "c" * 64, digest or "", attempt=attempt, outcome=outcome), mode=mode, src=src, key=k,
                 job="%s:%s:%s" % (mode, src, k))
        if r is not None:
            x["audit_r"] = r
        return x
    recs7 = [s7rec("audit", key(s41[0]), "checked", r=1.2), s7rec("audit", key(s41[1]), "checked", r=0.8),
             s7rec("audit", key(s41[2]), "limit"), s7rec("audit", key(s41[2]), "checked", r=3.0, attempt=2),
             dict(s7rec("audit", key(s41[4]), "cap"), steps=[], note="not started: a cap keeps it back"),
             dict(s7rec("audit", key(s41[5]), "cap"), steps=[dict(step="solve", cpu_s=10.0)])]
    recs7 += [s7rec("closure", k, "checked", want[k]) for k in pk]
    T.records(recs7)
    x = S.section7(T.cert, T.manf)
    ok("section7: audit 5 selected, 4 run (one cap-killed), 1 not run (cap), checked 3, no discrepancy, 1 without a decision, "
       "r median 1.2 max 3.0; closures by source; pilot digests equal",
       x["audit"]["selected"] == 5 and x["audit"]["run"] == 4 and x["audit"]["not_run_cap"] == 1 and x["audit"]["checked"] == 3
       and x["audit"]["discrepancies"] == 0 and x["audit"]["undecided"] == 1 and x["audit"]["r"] == dict(n=3, median=1.2, max=3.0)
       and x["closures"] == {"phase17_cores/E17_T": {"checked": len(pk)}} and len(pk) == 10 and all(d["equal"] for d in x["pilot_digest"])
       and x["pilot_digest_differs"] == [])
    open(os.path.join(T.cert, "END"), "w").write("t\n")
    x = S.section7(T.cert, T.manf)
    cl = S.audit_clause(x)
    ok("audit clause after END: the counts (5 of the sample, 4 re-solved, 3 checked, 0 discrepancies, 1 without a decision, 1 not run)",
       "audit of a 2 % sample of 5 rows: 4 re-solved on the pattern formula alone (3 with a checked proof, 0 discrepancies, 1 without "
       "a decision), 1 not run (cap)" in cl and "has not ended" in S.audit_clause(dict(x, ended=False)))
    os.remove(os.path.join(T.cert, "END"))
    T.records([r for r in recs7 if r["mode"] == "audit"] + [s7rec("closure", k, "checked", want[k]) for k in pk[:-1]]
              + [s7rec("closure", pk[-1], "checked", "OTHER")] + [s7rec("audit", key(s41[3]), "sat")])
    x = S.section7(T.cert, T.manf)
    ok("section7: a closure whose digest differs from the pilot's and a sat audit are reported", x["pilot_digest_differs"] == [pk[-1]]
       and x["audit"]["discrepancies"] == 1)
    outp = os.path.join(T.root, "strata21.json")
    shutil.copy(os.path.join(CAMP, "phase21_cores", "r14c.py"), T.p21d)    # the copy's limits, read by strata
    rc, _ = quiet(S.strata, P14D, P17D, P20D, P16DIR, P17DIR, MAN20, T.p21d, T.cert, T.manf, outp)
    v = json.load(open(outp))["phase21"]["veto"] if os.path.exists(outp) else []
    ok("strata: a sat in Section 7 and a pilot digest difference veto every statement (exit 3)", rc == 3
       and any(s.startswith("Section 7: pilot closures") for s in v) and any(s.startswith("Section 7: a sat outcome") for s in v))
    T.reset()

    # ---------------------------------------------------------------- E21_P20's list
    m20 = json.load(open(MAN20))
    h37 = sorted(unkey(k) for k, r in m20["roles"].items() if r == "H37")
    h38 = sorted(unkey(k) for k, r in m20["roles"].items() if r == "H38")
    g20u = sorted(unkey(k) for k, r in m20["roles"].items() if r == "G20_U")
    p20s = os.path.join(T.root, "p20cores")
    s37 = json.load(open(os.path.join(P20S, "sets20", "E20_S37.json")))[:3]
    s38 = json.load(open(os.path.join(P20S, "sets20", "E20_S38.json")))[:2]

    def wq(name, rws):
        os.makedirs(os.path.join(p20s, name), exist_ok=True)
        with open(os.path.join(p20s, name, "shard_0.jsonl"), "w") as f:
            f.write(json.dumps(dict(header=True, shard=0, scheme="R", K=6, budget=137, nshards=1)) + "\n")
            for r in rws:
                f.write(json.dumps(r) + "\n")
    und = lambda F, why: dict(freed=list(F), status="UNDECIDED", reason=why, budget=137)
    wq("E20_CAL", [und(h37[0], "second_solver_timeout"), und(h38[0], "cegar_time_limit_42000_s"), und(g20u[0], "second_solver_timeout"),
                   dict(freed=list(h38[1]), status="UNSAT", budget=137)])
    wq("E20_S37", [und(s37[0], "second_solver_timeout"), dict(freed=s37[1], status="NOT_EXHAUSTED", budget=137), und(s37[2], "second_solver_memory")])
    wq("E20_S38", [und(s38[0], "set_decision_budget")])
    outd = os.path.join(T.root, "p20out")
    rc, out = quiet(MS.main_p20, p20s, P20S, outd)
    got = sorted(tuple(F) for F in json.load(open(os.path.join(outd, "E21_P20.json")))) if rc == 0 else None
    mp = json.load(open(os.path.join(outd, "manifest21_p20.json"))) if rc == 0 else {}
    ok("E21_P20: the second-solver rows of E20_CAL's H37/H38 sets, E20_S37 and E20_S38 only",
       got == sorted([tuple(h37[0]), tuple(s37[0]), tuple(s37[2])]))
    ok("E21_P20: the other undecided rows listed by reason", set(mp.get("other_undecided", {})) == {"cegar_time_limit_42000_s", "set_decision_budget"}
       and mp["files"]["E21_P20"]["sets"] == 3)

    # ---------------------------------------------------------------- the pool's job list and the audit selection
    os.environ.update(P21_CERT_DIR=T.cert, P21_QROOT=T.p21d, P21_P17D=os.path.join(T.root, "nop17"), P21_P20D=os.path.join(T.root, "nop20"),
                      P21_PROOFS=os.path.join(T.root, "proofs"), P21_MANIFEST=T.manf)
    import importlib
    C21 = importlib.import_module("cert21")
    C21 = importlib.reload(C21)                            # the module's paths are read from the environment at import
    assert os.path.dirname(os.path.abspath(C21.__file__)) == T.here and C21.CERT == T.cert and C21.QROOT == T.p21d
    aud = [F for F in s41 if int(hashlib.sha256(key(F).encode()).hexdigest(), 16) % 50 == 0][:2]
    nod = [F for F in s41 if int(hashlib.sha256(key(F).encode()).hexdigest(), 16) % 50 != 0][:3]
    rws = [r_unsat(aud[0], 0), r_unsat(aud[1], 1, trivial=True), r_unsat(nod[0], 2), r_pending(nod[1], 3), r_pending(nod[2], 4)]
    shs = T.write("E21_S41", rws)
    T.records([dict(checked("E21_S41", nod[1], shs[nod[1]], "x", outcome="limit"), mode="pending")])
    P = C21.Pool()
    jobs = P.source_jobs()
    ok("pool: without SECTION7_GO, a pending job and a tail retry (limit at attempt 1), no audit",
       sorted((j["mode"], j["attempt"], tuple(j["F"])) for j in jobs) == sorted([("pending", 2, tuple(nod[1])), ("pending", 1, tuple(nod[2]))])
       and [j["pass_"] for j in jobs if j["attempt"] == 2] == ["tail"])
    open(os.path.join(T.cert, "SECTION7_GO"), "w").write("t\n")
    P = C21.Pool()
    jobs = P.source_jobs()
    ok("pool: with SECTION7_GO, one audit job: the non-trivial UNSAT row whose key is 0 mod 50; order pending, tail, Section 7",
       [(j["mode"], tuple(j["F"])) for j in jobs if j["mode"] == "audit"] == [("audit", tuple(aud[0]))]
       and [j["mode"] for j in jobs] == ["pending", "pending", "audit"] and jobs[1]["attempt"] == 2)
    hr = lambda F, **kw: dict(checked("E21_S41", F, shs[F], "x", **kw), mode="pending")
    os.remove(os.path.join(T.cert, "SECTION7_GO"))
    T.records([hr(nod[1], outcome="halt"), hr(nod[2], outcome="limit"), hr(nod[2], attempt=2, outcome="halt")])
    P = C21.Pool()
    jobs = {tuple(j["F"]): j for j in P.source_jobs()}
    a, b = jobs.get(tuple(nod[1])), jobs.get(tuple(nod[2]))
    ok("pool: a halt at attempt 1 is requeued as attempt 1 (main pass)", a is not None and a["attempt"] == 1 and a["pass_"] == "main")
    ok("pool: limit at attempt 1, then a halt at attempt 2: requeued as attempt 2 (tail) with prev = the limit record",
       b is not None and b["attempt"] == 2 and b["pass_"] == "tail" and (b.get("prev") or {}).get("outcome") == "limit")
    T.records([hr(nod[1], outcome="halt"), hr(nod[1], outcome="rejected", proof_sha256="p1"), hr(nod[1], attempt=2, outcome="halt")])
    P = C21.Pool()
    P.after_record(dict(hr(nod[1], attempt=2, proof_sha256="p1"), control=False))
    ok("pool: halt, rejected (attempt 1), halt, then checked with the same proof bytes (attempt 2): the pool halts (checker inconsistent)",
       bool(P.halt) and "two verdicts" in P.halt and os.path.exists(os.path.join(T.cert, "POOL_HALT")))
    os.remove(os.path.join(T.cert, "POOL_HALT"))
    P = C21.Pool()
    P.after_record(dict(hr(nod[1], attempt=2, proof_sha256="p2"), control=False))
    ok("pool: ... checked with other proof bytes: no halt, an alert", not P.halt and any(n.endswith("_REJECTED_THEN_CHECKED") for n in os.listdir(T.cert)))
    hh = [hr(nod[1], outcome="halt"), hr(nod[1], outcome="rejected", proof_sha256="p1"), hr(nod[1], attempt=2, outcome="halt"),
          hr(nod[1], attempt=2, proof_sha256="p1")]
    x = S.join_row("E21_S41", nod[1], rws[3], shs[nod[1]], {hh[0]["job"]: hh}, None, 137, "R")
    ok("join: halt records between a rejection and a check with the same proof bytes: checker_inconsistent", x["reason"] == "checker_inconsistent")
    shutil.rmtree(T.root, ignore_errors=True)
    finish("T21_SYNTH_OK")


if __name__ == "__main__":
    if sys.argv[1] == "real":
        real(sys.argv[2])
    elif sys.argv[1] == "synth":
        synth(sys.argv[2])
    else:
        sys.exit("usage: python t21_synth.py real|synth SETS21")
