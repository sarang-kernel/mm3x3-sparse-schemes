"""summarize21.py -- reports and gates of Phase 21 (PREREG_phase21.md Sections 2 to 7).

Usage (P21D = campaign/phase21_cores, CERT = campaign/phase21_cert/cert, P20D = campaign/phase20_cores, P14D, P17D, P16DIR,
P17DIR as in summarize20.py, MAN = campaign/phase21_cert/sets21/manifest21.json, MAN20 = .../sets20/manifest20.json):
  python summarize21.py cleanq P21D NAME MAN          header and unclean rules (Sections 2, 5).  Exit 0 clean, 6 clean but HIT
                                                      files, 3 missing sets, 2 unclean, 4 header mismatch.
  python summarize21.py tc P21D P16DIR MAN            E21_TC.  Exit 0 pass; 4 a hit; 5 a support-138 scheme off R's pattern;
                                                      3 a set decided wrongly (UNSAT, ALL_REFUTED, invalid scheme); 8 a set left
                                                      undecided; 2 unclean.
  python summarize21.py ctl P21D CERT P16DIR MAN P20D E21_CTL (Section 5).  Prints the evaluation with can_start (E21_H may
                                                      start).  Exit 0 pass; 1 not final; 3 disagreement; 8 inconclusive; 2 unclean.
  python summarize21.py hard P21D CERT MAN STRATUM    h_s of E21_H (Section 4) and the C2_Q3 checks.  Prints JSON with final
                                                      (all jobs of the stratum's rows ended).  Exit 0; 3 on a decided C2_Q3 mismatch.
  python summarize21.py pending P21D CERT [--main] [--s MAN S] NAME...   the number of rows of the folders whose pool job has
                                                      not ended (printed); --main: the main pass only; --s: rows of stratum S.
  python summarize21.py undecided P21D CERT MAN STRATUM   undecided sets (joined) in the finished bulk blocks of the stratum.
  python summarize21.py used P21D CERT                "used" in CPU-h (Section 4), printed as JSON.
  python summarize21.py project P21D CERT P16DIR MAN P20D CAP_H W POOL TARGET
                                                      the gate of TARGET (E21_H, E21_P20, or S42, S41, S40, S39 for the stratum's
                                                      remaining blocks).  Exit 0 fits, 1 does not.
  python summarize21.py strata P14D P17D P20D P16DIR P17DIR MAN20 P21D CERT MAN OUT   the report (Section 6).  Exit 3 on an
                                                      invalid SOLVED row or a Phase 21 fault; 5 on input errors; 2 on hits,
                                                      HIT files or conflicts; else 0.
  python summarize21.py regress P14D P17D P20D P16DIR P17DIR MAN20 P21D CERT MAN OUT   with no E21 row, the entries of s = 39
                                                      to 42 equal summarize20's.  Exit 0 if equal, 1 if not.
An error exits 9.
"""
import glob, hashlib, json, math, os, sys
from itertools import combinations

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "phase20_strata"))
import summarize20 as S20  # noqa: E402

S17, S16, S14, S13 = S20.S17, S20.S16, S20.S14, S20.S13
REFUTED, decided, credited = S16.REFUTED, S16.decided, S16.credited
CODE21 = os.environ.get("P21_CODE21") or "07bd5d96226e06c11fd7f9221ce09045c632076e356ada525b791dbea11e729b"
STRATA = (39, 40, 41, 42)
BULK = {42: ["E21_S42"], 41: ["E21_S41"], 40: ["E21_S40" + c for c in "abc"], 39: ["E21_S39" + c for c in "abcdef"]}
BLOCKS = ["E21_TC", "E21_CTL", "E21_H", "E21_P20"] + [b for s in (42, 41, 40, 39) for b in BULK[s]]
CONTROL_ROLES = ("TC", "V1_DECIDED", "V1_PILOT", "G20_U", "G20_A_COST", "G20_A_RAND")
RETRY = ("limit", "crash", "disk", "rejected")
T_FLOOR, H = 43200.0, 3600.0
RESERVE_SHARD_MIN, RESERVE_POOL_MIN, TAIL_RESERVE = 4 * H, 2 * H, 4 * 30 * H
CTL_MAX_UNDECIDED = 3
MIN_STRATUM_ROWS = 30
TIER_I, TIER_II, TIER_III = "one_solver", "two_solver", "checked"


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


key, unkey = S20.key, S20.unkey


def load(manf):
    """manifest21, with E21_P20's entry from manifest21_p20.json once that file exists (Section 7)."""
    m = json.load(open(manf))
    p = os.path.join(os.path.dirname(manf), "manifest21_p20.json")
    if os.path.exists(p):
        m["files"].update(json.load(open(p))["files"])
    return m


def code_controls(p21d):
    return json.load(open(os.environ.get("P21_CONTROLS") or os.path.join(p21d, "controls.json")))["code_sha256"]


def p95(v):
    v = sorted(v)
    return v[min(len(v) - 1, int(math.ceil(0.95 * len(v))) - 1)] if v else 0.0


# ---------------------------------------------------------------------------------------------------- rows and records
def lines(qdir):
    """(headers, [(row, line SHA-256)]) of the complete lines (cert21.read_lines)."""
    hdrs, rows = [], []
    for name in sorted(os.listdir(qdir)) if os.path.isdir(qdir) else []:
        if name.startswith("shard_") and name.endswith(".jsonl"):
            for raw in open(os.path.join(qdir, name), "rb").read().split(b"\n")[:-1]:
                if not raw.strip():
                    continue
                try:
                    d = json.loads(raw)
                except ValueError:
                    continue
                (hdrs if d.get("header") else rows).append((d, hashlib.sha256(raw).hexdigest()))
    return [h for h, _ in hdrs], rows


def finals(qdir):
    """summarize14.final_rows's rule with each row's line SHA-256: {set: (row, sha)}."""
    hdrs, rows = lines(qdir)
    by = {}
    for r, h in rows:
        k = tuple(r["freed"])
        if r.get("status") in ("ERROR", "INTERRUPTED"):
            if k not in by or by[k][0].get("status") in ("ERROR", "INTERRUPTED"):
                by[k] = (r, h)
            continue
        if k in by and by[k][0].get("status") not in ("ERROR", "INTERRUPTED"):
            continue
        by[k] = (r, h)
    return hdrs, by


def records(cert):
    out = {}
    f = os.path.join(cert, "xcert.jsonl")
    if os.path.exists(f):
        for l in open(f):
            if l.strip():
                r = json.loads(l)
                out.setdefault(r["job"], []).append(r)
    for v in out.values():
        v.sort(key=lambda r: r["attempt"])
    return out


def job_id(mode, q, F, h):
    return "%s:%s:%s:%s" % (mode, q, key(F), h[:16])


class Digests:
    """The clause digest of a pending row's formula, recomputed from the row (Section 2), cached by row digest and CODE21."""
    def __init__(self, cert, p21d):
        self.f = os.path.join(cert, "digest_cache.json")
        try:
            self.c = json.load(open(self.f)) if os.path.exists(self.f) else {}
        except ValueError:                                 # an unreadable cache is recomputed
            self.c = {}
        self.p21d, self.inst, self.dirty = p21d, None, False

    def get(self, r, h, budget, scheme):
        k = h + ":" + CODE21
        if k not in self.c:
            if self.inst is None:
                sys.path.insert(0, os.path.join(HERE))
                import cert21 as C21
                C21.CORES = self.p21d
                self.inst = (C21,) + C21.instrument()
            C21, RC, X, CN = self.inst
            sch = X.load_txt(X.SCHEMES[scheme])
            s = json.loads(json.dumps(X.masks(sch)))
            cl, _ = C21.captured_formula(CN, s, r["freed"], budget, C21.norm_cores(r["cores_list"]),
                                         [[list(b) for b in x] for x in r["residual_list"]])
            self.c[k] = C21.clause_digest(cl)
            self.dirty = True
        return self.c[k]

    def save(self):
        if self.dirty:                                     # a per-process temporary name: concurrent runs replace, never interleave
            tmp = "%s.%d.part" % (self.f, os.getpid())
            json.dump(self.c, open(tmp, "w")); os.replace(tmp, self.f)
            self.dirty = False


def join_row(q, F, r, h, recs, dig, budget, scheme, tools=None):
    """dict(status, reason, ended, pool_cpu_s, tier, event): a row joined with its job's records (Section 2)."""
    out = dict(status=r["status"], reason=r.get("reason"), ended=True, pool_cpu_s=0.0, tier=None, event=None)
    if r.get("reason") != "certificate_pending" or r.get("status_if_certified") != "ALL_REFUTED":
        if r["status"] == "UNSAT":
            out["tier"] = TIER_I
        return out
    att = recs.get(job_id("pending", q, F, h), [])
    out["pool_cpu_s"] = sum(a.get("cpu_s") or 0 for a in att)
    if not att:
        out.update(status="UNDECIDED", reason="certificate_pending", ended=False)
        return out
    last = att[-1]
    if last["outcome"] == "halt":                          # killed by a pool halt: the pool runs the attempt again after the halt
        out.update(status="UNDECIDED", reason="certificate_pending", ended=False)
        return out
    if last["outcome"] in RETRY and last["attempt"] == 1:
        out.update(status="UNDECIDED", reason="certificate_tail_pending", ended=False)
        return out
    if last["outcome"] != "checked":
        out.update(status="UNDECIDED", reason="certificate_" + last["outcome"])
        return out
    if last["row_sha256"] != h or (dig is not None and (last.get("build") or {}).get("captured_digest") != dig.get(r, h, budget, scheme)):
        out.update(status="UNDECIDED", reason="certificate_digest_mismatch", event="digest mismatch")
        return out
    b = last.get("build") or {}
    if (not last.get("build_ok") or b.get("readback_digest") != b.get("captured_digest") or b.get("own_digest") != b.get("captured_digest")
            or last.get("check") != "verified" or last.get("code21") != CODE21 or (tools is not None and last.get("tools") != tools)):
        out.update(status="UNDECIDED", reason="certificate_record_mismatch", event="record fields differ from a checked build")
        return out
    done = [a for a in att if a["outcome"] != "halt"]         # a halt record does not end an attempt
    if len(done) == 2 and done[0]["outcome"] == "rejected":
        if done[0].get("proof_sha256") and done[0].get("proof_sha256") == last.get("proof_sha256"):
            out.update(status="UNDECIDED", reason="checker_inconsistent", event="same proof rejected and checked")
            return out
        out["event"] = "rejected proof, then a different proof checked"
    out.update(status="ALL_REFUTED", reason=None, tier=TIER_III)
    return out


def joined(p21d, cert, names, dig=None, recs=None):
    """{name: (header, {set: dict(row, sha, joined...)})} for the E21_ folders given."""
    recs = records(cert) if recs is None else recs
    st = os.path.join(cert, "selftest.json")
    tools = json.load(open(st)).get("tools") if os.path.exists(st) else None
    out = {}
    for n in names:
        qd = os.path.join(p21d, n)
        if not glob.glob(os.path.join(qd, "shard_*.jsonl")):
            continue
        hdrs, by = finals(qd)
        hp = hdrs[0] if hdrs else {}
        d = {}
        for F, (r, h) in by.items():
            j = join_row(n, F, r, h, recs, dig, hp.get("budget"), hp.get("scheme"), tools)
            d[F] = dict(row=r, sha=h, **j, cpu_s=(r.get("cpu_s") or 0) + j["pool_cpu_s"])
        out[n] = (hp, d)
    return out


def finished(x):
    return x["row"]["status"] not in ("ERROR", "INTERRUPTED") and x["ended"]


def is_decided(x):
    return x["status"] in REFUTED or x["status"] == "SOLVED"


# ---------------------------------------------------------------------------------------------------- cleanq
def clean21(qdir, man):
    name = os.path.basename(qdir)
    S = S13.summarize(qdir)
    hdrs, rows = lines(qdir)
    hp = S["params"] or {}
    f = man["files"].get(name)
    code = code_controls(os.path.dirname(qdir))
    hdr_ok = bool(f) and code == CODE21 and (hp.get("scheme") == "R" and hp.get("K") == 6 and hp.get("budget") == f["budget"]
                                              and hp.get("cap") == 5000 and hp.get("code_sha256") == code
                                              and hp.get("sets_file") == name + ".json" and hp.get("sets_sha256") == f["sets_sha256"])
    bad = dict(no_switch=0, xcheck_cores=0, all_refuted=0, pending_without_lists=0)
    for r, _ in rows:
        if r.get("status") not in ("ERROR", "INTERRUPTED") and not r.get("p21_switch"):
            bad["no_switch"] += 1
        if r.get("xcheck_cores") is not None:
            bad["xcheck_cores"] += 1
        if r.get("status") == "ALL_REFUTED":
            bad["all_refuted"] += 1
        if r.get("reason") == "certificate_pending" and ("cores_list" not in r or "residual_list" not in r):
            bad["pending_without_lists"] += 1
    ok_nohit = (bool(hp) and hdr_ok and S["headers_consistent"] and S["shards_with_header"] == list(range(hp.get("nshards", 0)))
                and not S["conflicting_duplicates"] and not any(bad.values()))
    ok = ok_nohit and ((bool(f) and f["budget"] == 138) or not S["hit_files"])
    return ok, S, dict(header_ok=hdr_ok, code_sha256=code, unclean_rows=bad, clean_but_hit_files=ok_nohit and not ok)


def cleanq(p21d, name, manf):
    ok, S, info = clean21(os.path.join(p21d, name), load(manf))
    print(json.dumps(dict(qdir=name, clean=ok, **info, missing=S["missing_count"], status=S["all"]["status"])))
    if not info["header_ok"]:
        return 4
    if not (ok or info["clean_but_hit_files"]):
        return 2
    if S["missing_count"]:
        return 3
    return 6 if info["clean_but_hit_files"] else 0


# ---------------------------------------------------------------------------------------------------- TC
def tc(p21d, p16dir, manf):
    m = load(manf)
    qdir = os.path.join(p21d, "E21_TC")
    ok, S, info = clean21(qdir, m)
    by = {F: r for F, (r, h) in finals(qdir)[1].items()}
    sets = [tuple(F) for F in json.load(open(os.path.join(os.path.dirname(manf), "E21_TC.json")))]
    res = dict(qdir="E21_TC", clean=ok, **info, rows=[], hits=[], off_pattern=[], wrong=[], undecided=[])
    for F in sets:
        r = by.get(F)
        kinds = S16.solved_kinds(r) if r and r["status"] == "SOLVED" else []
        row = dict(freed=list(F), status=r["status"] if r else None, reason=(r or {}).get("reason"), kinds=[[k, s, v] for k, s, v in kinds])
        res["rows"].append(row)
        if any(v and s <= 137 for k, s, v in kinds):
            res["hits"].append(row)
        if any(v and k == "new" and s <= 138 for k, s, v in kinds):
            res["off_pattern"].append(row)
        if any(v and k == "R" and s == 138 for k, s, v in kinds):
            continue
        if r is not None and (r["status"] in REFUTED or (r["status"] == "SOLVED")
                              or (r["status"] == "UNDECIDED" and r.get("reason") == "certificate_pending")):
            res["wrong"].append(row)                       # decided wrongly: UNSAT, ALL_REFUTED (pending), or a failing scheme
        else:
            res["undecided"].append(row)
    print(json.dumps(res))
    if res["hits"]:
        return 4
    if res["off_pattern"]:
        return 5
    if not ok:
        return 2
    if res["wrong"]:
        return 3
    return 8 if res["undecided"] else 0


# ---------------------------------------------------------------------------------------------------- CTL
def ctl_eval(p21d, cert, p16dir, manf, p20d):
    m = load(manf)
    man16, canon, q3, snapsha, s_of = S20.ctx(p16dir)
    J = joined_saved(p21d, cert, ["E21_CTL"])
    hp, rows = J.get("E21_CTL", ({}, {}))
    ok, S, info = clean21(os.path.join(p21d, "E21_CTL"), m) if rows else (False, None, {})
    cal = S20.rows20(p20d, "E20_CAL") if p20d and os.path.isdir(p20d) else {}
    out = dict(sets=0, decided=0, agree=0, disagree=[], undecided=[], pattern_count=[], cores_compare=[], pilot_digest=[],
               ended=True, clean=ok)
    exp = m["ctl_expected"]
    for k, want in sorted(exp.items()):
        F = unkey(k); out["sets"] += 1
        x = rows.get(F)
        if x is None or not finished(x):
            out["ended"] = False
            if x is None or x["row"]["status"] in ("ERROR", "INTERRUPTED"):
                out["undecided"].append(dict(freed=k, why="no final row"))
            else:
                out["undecided"].append(dict(freed=k, why=x["reason"]))
            continue
        if not is_decided(x):
            out["undecided"].append(dict(freed=k, why=x["reason"] or x["status"])); continue
        out["decided"] += 1
        if x["status"] != want:
            out["disagree"].append(dict(freed=k, phase21=x["status"], q3=want)); continue
        q = credited(q3, canon(F))
        if q is not None and q.get("cap_reason") is None and (x["row"].get("patterns") or 0) > (q.get("patterns") or 0):
            out["disagree"].append(dict(freed=k, phase21_patterns=x["row"].get("patterns"), q3_patterns=q.get("patterns")))
            out["pattern_count"].append(k); continue
        out["agree"] += 1
        c = cal.get(F)
        if c is not None and c.get("xcheck_cores") == "UNSAT":
            out["cores_compare"].append(dict(freed=k, cores=[x["row"].get("cores"), c.get("cores")], residual=[x["row"].get("residual"), c.get("residual")]))
    recs = records(cert)
    for k in m.get("pilot_v1", []):
        F = unkey(k); x = rows.get(F)
        pb = os.path.join(HERE, "..", "phase20_strata", "cert", "work", k, "build.json")
        pilot = json.load(open(pb))["digest"] if os.path.exists(pb) else None
        mine = None
        if x is not None:
            att = recs.get(job_id("pending", "E21_CTL", F, x["sha"]), [])
            mine = (att[-1].get("build") or {}).get("captured_digest") if att else None
        out["pilot_digest"].append(dict(freed=k, equal=(mine == pilot) if mine and pilot else None))
    n_und = len(out["undecided"])
    if out["disagree"]:
        res = "disagree"
    elif not ok and rows:
        res = "unclean"
    elif not out["ended"]:
        res = "not final"
    else:
        res = "pass" if n_und <= CTL_MAX_UNDECIDED else "inconclusive"
    out["result"] = res
    out["can_start"] = not out["disagree"] and (out["ended"] or out["agree"] >= out["sets"] - CTL_MAX_UNDECIDED)
    return out


def ctl(p21d, cert, p16dir, manf, p20d):
    e = ctl_eval(p21d, cert, p16dir, manf, p20d)
    print(json.dumps(e))
    return {"pass": 0, "not final": 1, "disagree": 3, "inconclusive": 8, "unclean": 2}[e["result"]]


# ---------------------------------------------------------------------------------------------------- E21_H
def joined_saved(p21d, cert, names):
    """joined() with the digest cache saved afterwards."""
    dig = Digests(cert, p21d)
    J = joined(p21d, cert, names, dig)
    dig.save()
    return J


DECIDING = set(REFUTED) | {"SOLVED"}


def hard_eval(p21d, cert, manf, s):
    """h_s: the E21_H sets of stratum s without a deciding joined row (no row, ERROR or INTERRUPTED, undecided, or a job not
    ended, e.g. kept back by a cap), with reasons; a C2_Q3 mismatch is any two deciding statuses that differ (Section 5)."""
    m = load(manf)
    hp, rows = joined_saved(p21d, cert, ["E21_H"]).get("E21_H", ({}, {}))
    hs = [unkey(k) for k, v in m["known_hard"].items() if v["s"] == s]
    out = dict(stratum=s, sets=len(hs), decided=0, undecided=[], final=True, c2_mismatch=[], c2_reported=[])
    for F in hs:
        x = rows.get(F)
        c2 = m["known_hard"][key(F)].get("c2") or {}
        if x is None or not finished(x):
            out["final"] = False
            why = "no row" if x is None else x["row"]["status"] if x["row"]["status"] in ("ERROR", "INTERRUPTED") else (x["reason"] or x["status"])
            out["undecided"].append(dict(freed=key(F), reason=why))
            continue
        if is_decided(x):
            out["decided"] += 1
            if c2.get("status") in DECIDING and c2["status"] != x["status"]:
                out["c2_mismatch"].append(dict(freed=key(F), phase21=x["status"], c2=c2["status"]))
        else:
            out["undecided"].append(dict(freed=key(F), reason=x["reason"] or x["status"]))
            if c2.get("status") in DECIDING:
                out["c2_reported"].append(dict(freed=key(F), c2=c2["status"]))
    out["h"] = len(out["undecided"])
    return out


def hard(p21d, cert, manf, s):
    e = hard_eval(p21d, cert, manf, int(s))
    print(json.dumps(e))
    return 3 if e["c2_mismatch"] else 0


def pending(p21d, cert, args):
    """Rows whose job has not ended (both passes).  Options before the names: --main (rows whose main-pass job has not ended),
    --s MAN S (only rows of stratum S)."""
    main, s, manf = False, None, None
    while args and args[0].startswith("--"):
        if args[0] == "--main":
            main, args = True, args[1:]
        elif args[0] == "--s":
            manf, s, args = args[1], int(args[2]), args[3:]
        else:
            raise SystemExit("unknown option " + args[0])
    sR = load(manf)["R_supports"] if manf else None
    J = joined(p21d, cert, args, None)
    n = sum(1 for hp, d in J.values() for F, x in d.items() if not x["ended"] and (not main or x["reason"] == "certificate_pending")
            and (s is None or sum(sR[i] for i in F) == s))
    print(n)
    return 0


def undecided(p21d, cert, manf, s):
    """Undecided sets of the stratum's bulk blocks that have finished (DONE): every set of those blocks without a deciding
    joined row (no row, ERROR or INTERRUPTED, undecided, a main-pass job not ended), except rows waiting for the tail pass."""
    names = [b for b in BULK[int(s)] if os.path.exists(os.path.join(p21d, b, "DONE"))]
    J = joined_saved(p21d, cert, names)
    n = 0
    for b in names:
        sets = [tuple(F) for F in json.load(open(os.path.join(os.path.dirname(manf), b + ".json")))]
        d = J.get(b, ({}, {}))[1]
        for F in sets:
            x = d.get(F)
            if x is not None and x["reason"] == "certificate_tail_pending":
                continue
            if x is None or not finished(x) or not is_decided(x):
                n += 1
    print(n)
    return 0


# ---------------------------------------------------------------------------------------------------- used, projection, gate
def cpu_files_h(d, pat="E21_*"):
    return sum(json.load(open(f))["cpu_s"] for f in glob.glob(os.path.join(d, pat, "cpu_*.json"))) / H


def used_h(p21d, cert):
    shards = cpu_files_h(p21d)
    pool = json.load(open(os.path.join(cert, "cpu.json")))["cpu_s"] / H if os.path.exists(os.path.join(cert, "cpu.json")) else 0.0
    rhd = os.path.join(HERE, "..", "phase21_rehearsal")
    rh = cpu_files_h(rhd) if os.path.isdir(rhd) else 0.0
    for rhc in sorted(glob.glob(os.path.join(HERE, "rh", "cert*", "cpu.json"))):     # the rehearsal's pool runs (rh21.sh, rh21b.sh)
        rh += json.load(open(rhc))["cpu_s"] / H
    for rhp in sorted(glob.glob(os.path.join(HERE, "rh", "pilot_cpu*.json"))):    # its re-solves of the pilot formula
        rh += json.load(open(rhp))["cpu_s"] / H
    mf = os.path.join(HERE, "results", "measurements21.json")
    meas = json.load(open(mf))["cpu_h"] if os.path.exists(mf) else 0.0
    return dict(shards=round(shards, 2), pool=round(pool, 2), rehearsal=round(rh, 2), measurements=round(meas, 2),
                total=round(shards + pool + rh + meas, 2))


def used(p21d, cert):
    print(json.dumps(used_h(p21d, cert)))
    return 0


def stratum_of(F, sR):
    return sum(sR[i] for i in F)


def proj_terms(J, m, q3, s_of, p20d, s, n, rows_e20_g20u):
    """Section 4's projection of n sets of stratum s (CPU-h) with its terms."""
    qs = S20.q3_stats(q3, s_of, s)
    a, q = qs["a"], qs["u"]
    bulk = [x for b in BULK[s] if b in J for x in J[b][1].values() if finished(x)]
    hrows = [x for F, x in J.get("E21_H", ({}, {}))[1].items() if s_of(F) == s and finished(x)]
    hall = [x for x in J.get("E21_H", ({}, {}))[1].values() if finished(x)]
    Hs = sum(1 for v in m["known_hard"].values() if v["s"] == s)
    h_final = len(hrows) == Hs and Hs > 0
    terms = dict(s=s, n=n, q3_a=a, q3_q=q, bulk_rows=len(bulk), h_rows=len(hrows), H=Hs)
    if len(bulk) >= MIN_STRATUM_ROWS:                     # the stratum's own measured rows
        a = sum(1 for x in bulk if x["status"] == "ALL_REFUTED") / len(bulk)
        u = (sum(1 for x in bulk if not is_decided(x)) + 1) / (len(bulk) + 2)
        qq = u
        terms["shares"] = "measured"
    else:
        h = sum(1 for x in hrows if not is_decided(x))
        u = q * (h + 1) / (Hs + 2) if h_final else q
        qq = q
        terms["shares"] = "Q3" + (" with E21_H" if h_final else "")
    U = [x["cpu_s"] for x in bulk if x["status"] == "UNSAT"]
    if len(U) >= 10:
        mU, src = sum(U) / len(U), "phase21"
    elif rows_e20_g20u.get(s):
        mU, src = sum(rows_e20_g20u[s]) / len(rows_e20_g20u[s]), "e20_g20u"
    else:
        mU, src = 1.4 * qs["mean"]["UNSAT"], "1.4 x q3"
    terms["mU"] = dict(value=round(mU, 1), source=src)
    A = [x["cpu_s"] for x in bulk if x["status"] == "ALL_REFUTED"]
    C = [x["cpu_s"] for F, x in J.get("E21_CTL", ({}, {}))[1].items() if s_of(F) == s and finished(x) and x["status"] == "ALL_REFUTED"]
    if len(A) >= 5:
        mA, src = sum(A) / len(A), "phase21"
    elif C:
        mA, src = sum(C) / len(C), "e21_ctl (conservative)"
    else:
        mA, src = 2.75 * qs["mean"]["ALL_REFUTED"], "2.75 x q3"
    terms["mA"] = dict(value=round(mA, 1), source=src)

    def mean_or(v, w):
        return sum(v) / len(v) if len(v) >= 3 else (sum(w) / len(w) if w else T_FLOOR)
    mH = mean_or([x["cpu_s"] for x in hrows if is_decided(x)], [x["cpu_s"] for x in hall if is_decided(x)])
    T = mean_or([x["cpu_s"] for x in hrows if not is_decided(x)], [x["cpu_s"] for x in hall if not is_decided(x)])
    terms.update(a=a, q=qq, u=u, mH=round(mH, 1), T=round(T, 1))
    per = (1 - a - qq) * mU + a * mA + (qq - u) * mH + u * T
    terms.update(per_set_s=round(per, 1), projection_h=round(n * per / H, 1))
    return terms


def left_sets(J, manf, name):
    sets = [tuple(F) for F in json.load(open(os.path.join(os.path.dirname(manf), name + ".json")))] if os.path.exists(
        os.path.join(os.path.dirname(manf), name + ".json")) else []
    done = {F for F, x in J.get(name, ({}, {}))[1].items() if x["row"]["status"] not in ("ERROR", "INTERRUPTED")}
    return [F for F in sets if F not in done]


def projection(p21d, cert, p16dir, manf, p20d, target, J=None):
    m = load(manf)
    man16, canon, q3, snapsha, s_of = S20.ctx(p16dir)
    J = J if J is not None else joined_saved(p21d, cert, BLOCKS)
    m20 = None
    g20u = {}
    cal = S20.rows20(p20d, "E20_CAL") if p20d and os.path.isdir(p20d) else {}
    m20f = os.path.join(HERE, "..", "phase20_strata", "sets20", "manifest20.json")
    if os.path.exists(m20f):
        m20 = json.load(open(m20f))
        for k, role in m20["roles"].items():
            F = unkey(k)
            if role == "G20_U" and F in cal and cal[F]["status"] == "UNSAT":
                g20u.setdefault(s_of(F), []).append(cal[F].get("cpu_s") or 0)
    if target == "E21_H":
        n = len(left_sets(J, manf, "E21_H"))
        return dict(target=target, n=n, projection_h=round(n * T_FLOOR / H, 1))
    if target == "SEC7":                                   # Section 7's limit: the cap less the admitted term and the reserve
        return dict(target=target, n=0, projection_h=0.0)
    if target == "E21_P20":
        n = len(left_sets(J, manf, "E21_P20"))
        hall = [x["cpu_s"] for x in J.get("E21_H", ({}, {}))[1].values() if finished(x) and is_decided(x)]
        per = sum(hall) / len(hall) if hall else T_FLOOR
        return dict(target=target, n=n, mH=round(per, 1), projection_h=round(n * per / H, 1))
    s = int(target[1:])
    n = sum(len(left_sets(J, manf, b)) for b in BULK[s])
    t = proj_terms(J, m, q3, s_of, p20d, s, n, g20u)
    t["target"] = target
    return t


def project(p21d, cert, p16dir, manf, p20d, cap_h, w, pool, target):
    J = joined_saved(p21d, cert, BLOCKS)
    t = projection(p21d, cert, p16dir, manf, p20d, target, J)
    u = used_h(p21d, cert)
    adm = 0.0
    af = os.path.join(HERE, "results", "admitted.json")
    admitted = json.load(open(af)) if os.path.exists(af) else []
    for a in admitted:                                     # blocks admitted by an earlier gate and not yet finished
        if a == target or (target[:1] == "S" and target[1:].isdigit() and a in BULK.get(int(target[1:]), [])):
            continue
        if os.path.exists(os.path.join(p21d, a, "DONE")):     # shards ended: the unended jobs of its rows
            d = J.get(a, ({}, {}))[1]
            un = sum(1 for x in d.values() if not x["ended"])
            pj = [x["pool_cpu_s"] for hp, dd in J.values() for x in dd.values() if x["pool_cpu_s"]]
            adm += 1.2 * un * max(H, sum(pj) / len(pj) if pj else 0.0) / H
            continue
        sa = next((s for s, bs in BULK.items() if a in bs), None)
        if sa is not None:
            tt = projection(p21d, cert, p16dir, manf, p20d, "S%d" % sa, J)
            share = len(left_sets(J, manf, a)) / max(1, sum(len(left_sets(J, manf, b)) for b in BULK[sa]))
            adm += 1.2 * tt["projection_h"] * share
        else:
            adm += 1.2 * projection(p21d, cert, p16dir, manf, p20d, a, J)["projection_h"]
    shard = [x["row"].get("cpu_s") or 0 for hp, d in J.values() for x in d.values() if finished(x)]
    poolj = [x["pool_cpu_s"] for hp, d in J.values() for x in d.values() if x["pool_cpu_s"]]
    reserve = (w * max(RESERVE_SHARD_MIN, p95(shard)) + pool * max(RESERVE_POOL_MIN, p95(poolj)) + TAIL_RESERVE) / H
    fits = u["total"] + adm + 1.2 * t["projection_h"] + reserve <= cap_h
    t.update(used=u, admitted_h=round(adm, 1), reserve_h=round(reserve, 1), cap_h=cap_h, w=w, pool=pool, fits=fits)
    print(json.dumps(t))
    return 0 if fits else 1


# ---------------------------------------------------------------------------------------------------- report
def section7(cert, manf):
    """Section 7's results from the pool's records: the audit (jobs, outcomes, r) and the earlier closures by source; the 10
    Phase 17 closures of the pilot against the pilot's clause digests."""
    recs = [r for v in records(cert).values() for r in v]
    last = {}
    for r in recs:
        last[r["job"]] = r                                 # the last attempt's record is the job's outcome
    out = dict(audit=dict(selected=0, run=0, not_run_cap=0, outcomes={}, r=[]), closures={}, pilot_digest=[],
               ended=os.path.exists(os.path.join(cert, "END")))
    for r in last.values():
        if r["mode"] == "audit":
            a = out["audit"]
            a["selected"] += 1                                # every audit job with a record (the 2 % sample as far as it went)
            if r["outcome"] == "cap" and not r.get("steps"):   # recorded at END, never started (Section 4)
                a["not_run_cap"] += 1
                continue
            a["run"] += 1
            a["outcomes"][r["outcome"]] = a["outcomes"].get(r["outcome"], 0) + 1
            if r.get("audit_r") is not None:
                a["r"].append(r["audit_r"])
        elif r["mode"] == "closure":
            c = out["closures"].setdefault(r["src"], {})
            c[r["outcome"]] = c.get(r["outcome"], 0) + 1
    v = sorted(out["audit"]["r"])
    out["audit"]["r"] = dict(n=len(v), median=v[len(v) // 2] if v else None, max=v[-1] if v else None)
    out["audit"]["discrepancies"] = out["audit"]["outcomes"].get("sat", 0)
    out["audit"]["checked"] = out["audit"]["outcomes"].get("checked", 0)
    out["audit"]["undecided"] = out["audit"]["run"] - out["audit"]["checked"] - out["audit"]["discrepancies"]   # limits, cap kills, crashes
    plan = os.path.join(HERE, "..", "phase20_strata", "cert", "plan.json")
    pilot = sorted({e["key"] for e in json.load(open(plan))["order"] if e["role"] == "control"}) if os.path.exists(plan) else []
    for k in pilot:
        rr = [r for r in last.values() if r["mode"] == "closure" and r["key"] == k and "phase17_cores" in r["src"]]
        pb = os.path.join(HERE, "..", "phase20_strata", "cert", "work", k, "build.json")
        want = json.load(open(pb)).get("captured_digest") if os.path.exists(pb) else None
        got = (rr[-1].get("build") or {}).get("captured_digest") if rr else None
        out["pilot_digest"].append(dict(freed=k, equal=None if got is None or want is None else got == want))
    out["pilot_digest_differs"] = [x["freed"] for x in out["pilot_digest"] if x["equal"] is False]
    return out


def audit_clause(a):
    """Section 6's audit clause: before the pool's END, or with no audit job, the first form; after it, the counts."""
    if a is None or not a["ended"] or not a["audit"]["selected"]:
        return "UNSAT rows are uncertified answers of one solver (the audit of a 2 % sample has not ended)"
    x = a["audit"]
    return ("UNSAT rows are uncertified answers of one solver; audit of a 2 %% sample of %d rows: %d re-solved on the pattern "
            "formula alone (%d with a checked proof, %d discrepancies, %d without a decision), %d not run (cap)"
            % (x["selected"], x["run"], x["checked"], x["discrepancies"], x["undecided"], x["not_run_cap"]))


def stmt21(s, fc, src, tiers, audit=None):
    scope = "over every field" if fc == "every field" else f"(field class: {fc})"
    return (f"no scheme of rank at most 23 (freed products may vanish) and support at most 137 {scope} keeps exactly the supports of "
            f"the 17 products of R outside any freed sextuple whose supports in R sum to {s} ({src['q3']} of the representatives rest "
            f"on Phase 13 Q3's rows and instrument, {src['p16']} on Phase 16's rows, {src['p17']} on Phase 17's rows and {src['p21']} on "
            f"Phase 21's rows (limits of PREREG_phase17.md Section 2, code SHA-256 {CODE21[:16]}...); by tier: {tiers[TIER_I]} one-solver "
            f"exhaustion, {tiers[TIER_II]} two-solver closures, {tiers[TIER_III]} checked closures; every Phase 21 ALL_REFUTED row has a "
            f"checked proof (CaDiCaL 3.1.0, lrat-check of drat-trim commit 2e3b2dc0...) that no admissible pattern exists outside those "
            f"excluded by its core clauses and its refuted residual patterns; the encoding, the R17 certificates, the cores, the "
            f"residual decisions and the orbit reduction are trusted code covered by controls; {audit_clause(audit)})")


def tier_of_old(r):
    if r["status"] == "UNSAT":
        return TIER_I
    if (r.get("cores") or 0) > 0 and r.get("xcheck_cores") == "UNSAT":
        return TIER_II
    return TIER_I


def entries21(p14d, p17d, p20d, p16dir, p17dir, man20f, p21d, cert, manf, with21=True):
    m = load(manf)
    man17 = S17.load17(os.path.join(p17dir, "sets17", "manifest17.json"))
    man16, canon, q3, snapsha, s_of = S20.ctx(p16dir)
    new, folders17, hits17, solved17, conflicts17, replaced = S17.combine(p14d, p17d, man16, man17, canon, True)
    reps = sorted({canon(F) for F in combinations(range(23), 6)})
    roles = m["roles"]
    dig = Digests(cert, p21d) if with21 else None
    J = joined(p21d, cert, BLOCKS, dig) if with21 else {}
    s7 = section7(cert, manf) if with21 else None
    folders, hits, solved, conflicts, new21, invalid, events = {}, [], [], [], {}, [], []
    for x in conflicts17:
        conflicts.append(dict(freed=sorted(x["freed"]), rows=x.get("rows"), note="Phase 17 conflict"))
    for name, (hp, d) in J.items():
        qdir = os.path.join(p21d, name)
        ok, S, info = clean21(qdir, m)
        folders[name] = dict(clean=ok, **info, rows=len(d), status=S["all"]["status"], cpu_h_shards=S["cpu_h_shards"],
                             hit_files=S["hit_files"], stopped_at_cap=S20.is_stop_cap(qdir))
        if m["files"].get(name, {}).get("budget") == 137:
            hits += [name + "/" + h for h in S["hit_files"]]
        for F, x in d.items():
            r = x["row"]; role = roles.get(key(F))
            if x.get("event"):
                events.append(dict(qdir=name, freed=list(F), event=x["event"]))
            if r["status"] == "SOLVED":
                for h in S20.hits_of(r):
                    solved.append(dict(qdir=name, freed=list(F), role=role, support=h["support"], kind=h["kind"]))
                invalid += [dict(y, qdir=name, role=role) for y in S20.invalid_of(r)]
            if role in CONTROL_ROLES or name in ("E21_TC", "E21_CTL"):
                continue
            c = canon(F)
            if name != "E21_P20" and (credited(q3, c) or (c in new and decided(new[c][1]))):
                conflicts.append(dict(freed=list(F), rows=[new[c][0] if c in new else "Q3", name], note="Phase 21 row for a decided set"))
                continue
            new21[c] = (name, x)
    cset = {tuple(sorted(x["freed"])) for x in conflicts}
    entries = {}
    for s in STRATA:
        group = [F for F in reps if s_of(F) == s]
        src = {"q3": 0, "p16": 0, "p17": 0, "p21": 0, "none": 0}; st = {}; refuted = []; used = set()
        tiers = {TIER_I: 0, TIER_II: 0, TIER_III: 0}; why = {}; closed17 = []
        for F in group:
            if F in cset:
                src["none"] += 1; st["conflict"] = st.get("conflict", 0) + 1; continue
            if F in new and decided(new[F][1]):
                name, r = new[F]; used.add(name); t = tier_of_old(r)
                if name.startswith("E17_"):
                    src["p17"] += 1; closed17.append((F, r))
                else:
                    src["p16"] += 1
            elif credited(q3, F):
                r = q3[F]; src["q3"] += 1; t = TIER_I
            elif F in new21 and new21[F][1]["status"] == "SOLVED":
                name, x = new21[F]; used.add(name); src["p21"] += 1
                st["SOLVED"] = st.get("SOLVED", 0) + 1         # a hit keeps the stratum incomplete (reported)
                continue
            elif F in new21 and is_decided(new21[F][1]):
                name, x = new21[F]; used.add(name); src["p21"] += 1; r = dict(x["row"], status=x["status"]); t = x["tier"] or TIER_I
            else:
                src["none"] += 1; st["undecided"] = st.get("undecided", 0) + 1
                if F in new21:
                    x = new21[F][1]
                    w = ("interrupted or errored in Phase 21 (%s)" % x["row"]["status"]) if x["row"]["status"] in ("ERROR", "INTERRUPTED") \
                        else str(x["reason"] or x["status"]) + " (Phase 21 row)"
                elif os.path.isfile(os.path.join(HERE, "results", "NOT_RUN_DECISION_S%d" % s)):
                    w = "not run (decision)"
                elif os.path.isfile(os.path.join(HERE, "results", "NOT_RUN_CAP_S%d" % s)):
                    w = "not run (cap)"
                else:
                    w = "no row yet"
                why.setdefault("undecided: " + w, []).append(list(F))
                continue
            st[r["status"]] = st.get(r["status"], 0) + 1
            tiers[t] += 1
            if r["status"] == "ALL_REFUTED":
                refuted.append(r)
        ndec = sum(v for k, v in st.items() if k in REFUTED)
        assert sum(tiers.values()) == ndec, ("tiers do not add up", s, tiers, ndec)
        complete = (src["none"] == 0 and set(st) <= set(REFUTED)
                    and all((folders17.get(u) or {}).get("clean") if u in folders17 else S20.usable(folders.get(u) or {}) for u in used))
        fc, covers = S13.field_class(refuted)
        entries[s] = dict(representatives=len(group), source=src, status=st, folders=sorted(used), complete=complete,
                          field_class=fc if complete else None, tiers=tiers, closed_by_phase17=len(closed17),
                          statement=None, statement_if_controls_pass=stmt21(s, fc, src, tiers, s7) if complete else None,
                          undecided_by_reason={k: dict(sets=len(v), list=v) for k, v in sorted(why.items())})
    p20add = {}
    for s in (37, 38):                                     # Section 7: E21_P20's sets of S37 and S38
        dec = sorted(list(F) for F, (name, x) in new21.items() if name == "E21_P20" and s_of(F) == s and is_decided(x) and x["status"] in REFUTED)
        und = sorted(list(F) for F, (name, x) in new21.items() if name == "E21_P20" and s_of(F) == s and not (is_decided(x) and x["status"] in REFUTED))
        p20add[s] = dict(decided=dec, undecided=und, tiers={TIER_I: sum(1 for F, (n, x) in new21.items() if n == "E21_P20" and s_of(F) == s and x["status"] == "UNSAT"),
                                                              TIER_III: sum(1 for F, (n, x) in new21.items() if n == "E21_P20" and s_of(F) == s and x["status"] == "ALL_REFUTED")})
    if dig is not None:
        dig.save()
    return dict(entries=entries, p20_additions=p20add, folders=folders, hits=hits, solved=solved, conflicts=conflicts, invalid=invalid, events=events, J=J,
                section7=s7)


def strata(p14d, p17d, p20d, p16dir, p17dir, man20f, p21d, cert, manf, outp):
    tmp = outp + ".p20.json"
    rc20, txt = S17.quiet(S20.strata, p14d, p17d, p20d, p16dir, p17dir, man20f, tmp)
    base = json.load(open(tmp)); os.remove(tmp)
    m = load(manf)
    errors = []
    if sha(man20f) != m["manifest20_sha256"]:
        errors.append("manifest20 differs")
    for name, f in m["files"].items():
        if sha(os.path.join(os.path.dirname(manf), name + ".json")) != f["sha256"]:
            errors.append("set file differs: " + name)
    if S17.r14c_limits(p21d) != S17.LIMITS:
        errors.append("limits of phase21_cores/r14c.py differ")
    p = entries21(p14d, p17d, p20d, p16dir, p17dir, man20f, p21d, cert, manf, True)
    rc_tc, txt_tc = S17.quiet(tc, p21d, p16dir, manf) if "E21_TC" in p["J"] else (None, None)
    c = ctl_eval(p21d, cert, p16dir, manf, p20d) if "E21_CTL" in p["J"] else None
    pool_halt = os.path.exists(os.path.join(cert, "POOL_HALT"))
    veto = []
    if rc_tc not in (0, None):
        veto.append("TC not passed (exit %s)" % rc_tc)
    if rc_tc is None:
        veto.append("TC not run")
    if c is None or c["result"] != "pass":
        veto.append("CTL %s" % (c or {}).get("result", "not run"))
    if pool_halt:
        veto.append("pool halt: " + open(os.path.join(cert, "POOL_HALT")).read().strip()[:300])
    uncl = sorted(n for n, f in p["folders"].items() if not S20.usable(f))
    if uncl:
        veto.append("unclean E21_ folders: " + ", ".join(uncl))
    if p["invalid"]:
        veto.append("SOLVED rows of support <= 137 failing the exact re-check: %d" % len(p["invalid"]))
    v20 = (base.get("phase20") or {}).get("veto") or []
    shared = [v for v in v20 if v.startswith(("G20 or H", "second-solver", "SOLVED rows", "unclean E20_ folders", "HIT files without a SOLVED row"))]
    if shared:
        veto.append("Phase 20 faults (Section 5): " + "; ".join(shared))
    hard = {s: hard_eval(p21d, cert, manf, s) for s in STRATA} if "E21_H" in p["J"] else None
    c2m = [x for e in (hard or {}).values() for x in e["c2_mismatch"]]
    if c2m:
        veto.append("C2_Q3 decided mismatches in E21_H: %d" % len(c2m))
    s7 = p["section7"]
    if s7["pilot_digest_differs"]:
        veto.append("Section 7: pilot closures whose clause digest differs from the pilot's: " + ", ".join(s7["pilot_digest_differs"]))
    if s7["audit"]["discrepancies"] or any(c.get("sat") for c in s7["closures"].values()):
        veto.append("Section 7: a sat outcome in the audit or the earlier closures")
    for s, e in p["entries"].items():
        if e["complete"] and not veto and not errors:
            e["statement"] = e["statement_if_controls_pass"]
        base["strata"][str(s)] = e
    for s, add in p["p20_additions"].items():           # S37 and S38: Phase 20's entry with E21_P20's rows beside it
        e = base["strata"][str(s)]
        left = [F for k, v in (e.get("undecided_by_reason") or {}).items() for F in v["list"]]
        e["phase21_p20"] = dict(add, phase20_undecided=len(left), all_phase20_undecided_now_decided=bool(left) and
                                {tuple(F) for F in left} <= {tuple(F) for F in add["decided"]})
    base["complete_strata"] = sorted(int(s) for s, v in base["strata"].items() if v.get("complete"))
    J = p.pop("J")
    base["phase21"] = dict(veto=veto, errors=errors, code_sha256=CODE21, manifest21_sha256=sha(manf), folders=p["folders"],
                           hit_files=p["hits"], solved_rows=p["solved"], conflicts=p["conflicts"], invalid_solved=p["invalid"],
                           events=p["events"], tc=json.loads(txt_tc) if txt_tc else None, ctl=c, used=used_h(p21d, cert),
                           pool_halt=pool_halt, hard=hard, section7=s7,
                           combined_k6=all(base["strata"][str(s)].get("complete") for s in range(27, 43)))
    json.dump(base, open(outp, "w"), indent=1)
    if p["invalid"] or pool_halt or (c and c["result"] == "disagree") or c2m or s7["pilot_digest_differs"] or s7["audit"]["discrepancies"]:
        return 3
    if errors:
        return 5
    return 2 if (p["solved"] or p["hits"] or p["conflicts"]) else 0


def regress(p14d, p17d, p20d, p16dir, p17dir, man20f, p21d, cert, manf, outp):
    """With no E21 row: the entries of s = 39 to 42 equal summarize20's in the common fields."""
    p20 = S20.phase20_entries(p14d, p17d, p20d, p16dir, p17dir, man20f, False)
    p = entries21(p14d, p17d, p20d, p16dir, p17dir, man20f, p21d, cert, manf, False)
    diffs = []
    for s in STRATA:
        e, x = p["entries"][s], p20["entries"][s]
        mine = (e["representatives"], e["complete"], e["field_class"], e["closed_by_phase17"], e["source"]["q3"], e["source"]["p16"],
                e["source"]["p17"], e["source"]["none"], e["status"].get("undecided", 0))
        theirs = (x["representatives"], x["complete"], x["field_class"], x["closed_by_phase17"], x["source"]["q3"], x["source"]["p16"],
                  x["source"]["p17"], x["source"]["none"], x["status"].get("undecided", 0))
        if mine != theirs:
            diffs.append("stratum %d: %s != %s" % (s, mine, theirs))
    json.dump(dict(equal=not diffs, differences=diffs), open(outp, "w"), indent=1)
    print(json.dumps(dict(equal=not diffs, differences=diffs)))
    return 0 if not diffs else 1


if __name__ == "__main__":
    a = sys.argv
    try:
        if a[1] == "cleanq":
            sys.exit(cleanq(a[2], a[3], a[4]))
        if a[1] == "tc":
            sys.exit(tc(a[2], a[3], a[4]))
        if a[1] == "ctl":
            sys.exit(ctl(a[2], a[3], a[4], a[5], a[6]))
        if a[1] == "hard":
            sys.exit(hard(a[2], a[3], a[4], a[5]))
        if a[1] == "pending":
            sys.exit(pending(a[2], a[3], a[4:]))
        if a[1] == "undecided":
            sys.exit(undecided(a[2], a[3], a[4], a[5]))
        if a[1] == "used":
            sys.exit(used(a[2], a[3]))
        if a[1] == "project":
            sys.exit(project(a[2], a[3], a[4], a[5], a[6], float(a[7]), int(a[8]), int(a[9]), a[10]))
        if a[1] == "strata":
            sys.exit(strata(*a[2:12]))
        if a[1] == "regress":
            sys.exit(regress(*a[2:12]))
    except SystemExit:
        raise
    except Exception as e:
        import traceback
        traceback.print_exc()
        sys.exit(9)
    sys.exit("usage: see the docstring")
