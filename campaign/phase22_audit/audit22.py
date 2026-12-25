"""audit22.py -- Phase 22's audit pool (PREREG_phase22.md Section 4), version 2.

Phase 22 reuses Phase 21's pinned certification pool (../phase21_cert/cert21.py, class Pool) unchanged and replaces only
its job source, its cap and its pin check.  So every step runs as Phase 21's did: the builder (cert21.py xcore_build in
mode audit: r14x.cnf_x(masks(R), F, 137, lex=True, redundant=False), clause digest and DIMACS read-back checked), CaDiCaL
3.1.0 with LRAT output, lrat-check, and sha256sum of the proof; one process per running step, in its own session, at
nice 19, with a parent-death signal, RLIMIT_CPU and RLIMIT_AS; the proof watched against its limit; the disk and memory
watchdogs; admission by proof reservations and free space; at most 96 of our processes; a second attempt (pass tail:
24 h solve, 6 h check, 64 GiB, 300 GiB proof) for a row whose first attempt ended limit, crash, disk or rejected; the
model of a satisfiable formula checked and decoded (cert21.py xcore_decode); a halt on a sat outcome, a construction
error, a rejected control, or two rows rejected twice.  Records go to cert/xcert.jsonl (fsync per line).

What differs from Phase 21:
  jobs     the controls (three rows of Phase 21's audit, whose DIMACS and proof SHA-256 are known), then the second
           attempts, then the rows of sample22.json in the order of their hash;
  cap      600 CPU-h in all (admission: used + 15 h <= 600 h; at 600 h running jobs are killed, outcome cap); Phase 21's
           Section 7 caps and driver files (other_used.json, sec7.json) are not used;
  pin      Phase 21's checks (tools against cert/selftest.json, the copy's code SHA-256, pinned21.sha256) and pinned22.sha256;
  records  each record also carries host, nice, load, the SHA-256 of pinned22.sha256 and of the sample, the row's source
           and stratum, and, for the kept rows (hash of "phase22-keep:" + key, mod 20 == 0), a zstd copy of the proof.

Usage (from campaign/phase22_audit; environment: source /ephemeral/sarang/env.sh; PYTHONPATH=/ephemeral/sarang/envs/satlib):
  python audit22.py selftest       Phase 21's tool self-test into cert/selftest.json
  python audit22.py pool           the pool (pool limit: cert/pool_limit; END: end when the queue is empty)
Environment (tests only): P22_CERT_DIR, P22_PROOFS, P22_SAMPLE, P22_CAP_H, P22_CONTROLS (0 = none).
"""
import hashlib, json, os, shutil, socket, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
C21 = os.path.join(os.path.dirname(HERE), "phase21_cert")
os.environ["P21_CERT_DIR"] = os.environ.get("P22_CERT_DIR") or os.path.join(HERE, "cert")
os.environ["P21_PROOFS"] = os.environ.get("P22_PROOFS") or "/ephemeral/sarang/p22proofs"
REAL_CERT = os.path.join(HERE, "cert")
TEST_VARS = ("P21_LIMITS", "P22_CAP_H", "P22_CONTROLS", "P22_SAMPLE", "P22_PROOFS", "P21_TOOLS", "P21_CORES", "P21_OURS",
             "P21_POLL", "P22_CONTROLS_FILE", "P21_CODE21", "P21_MANIFEST", "P21_QROOT", "P21_P17D", "P21_P20D")
if os.path.realpath(os.environ["P21_CERT_DIR"]) == os.path.realpath(REAL_CERT):
    _set = [v for v in TEST_VARS if os.environ.get(v)]
    if _set:                                               # the pinned run takes no test override
        sys.exit("test variables set for the pinned run: %s" % _set)
sys.path.insert(0, C21)
import cert21 as C  # noqa: E402

C.SEC7_CAP_H = {}                                          # Phase 21's Section 7 caps do not apply here
H = C.H
CAP_H = float(os.environ.get("P22_CAP_H", "600"))
SAMPLE = os.environ.get("P22_SAMPLE") or os.path.join(HERE, "sample22.json")
KEEP_MOD = 20
TOOL_SHA = {"cadical": "a00b12a1b2a54044b171cbd70818e77fd459e3e49da9de29c4d7cc589e45a918",
            "lrat-check": "24a561223ea0f61618b6d0d6741cc859d35778fb9d1f13c3fa2a183e0f39dd36"}
WALL_FACTOR = 3                                            # a step is killed after WALL_FACTOR x its CPU limit of wall time
KEEP = os.path.join(C.PROOFS, "kept")
PIN22 = os.path.join(HERE, "pinned22.sha256")
# Phase 21 audit rows used as controls: (folder, key, DIMACS SHA-256, proof SHA-256), from phase21_cert/cert/xcert.jsonl
CONTROLS = [] if os.environ.get("P22_CONTROLS") == "0" else json.load(open(os.environ.get("P22_CONTROLS_FILE") or os.path.join(HERE, "controls22.json")))


def key(F):
    return ",".join(map(str, F))


def khash(F):
    return hashlib.sha256(("phase22:" + key(F)).encode()).hexdigest()


def kept(F):
    """The kept-proof subset: its own salt, so it is independent of the sample's hash (which is 0 mod 50 on every row)."""
    return int(hashlib.sha256(("phase22-keep:" + key(F)).encode()).hexdigest(), 16) % KEEP_MOD == 0


def group(src):
    return "Q3" if src == "Q3" else src.split("_")[0]


def repair_tail(resf):
    """A partial last line (a crash during a write) is cut off before the pool reads the records; returns the bytes cut."""
    if not os.path.exists(resf):
        return 0
    b = open(resf, "rb").read()
    if not b or b.endswith(b"\n"):
        return 0
    keep = b[:b.rfind(b"\n") + 1]
    open(resf + ".partial", "ab").write(b[len(keep):] + b"\n")
    with open(resf, "r+b") as f:
        f.truncate(len(keep))
    return len(b) - len(keep)


class Pool22(C.Pool):
    def __init__(self):
        cut = repair_tail(os.path.join(C.CERT, "xcert.jsonl"))
        super().__init__()
        if cut:
            self.alert("PARTIAL_LINE", "%d bytes of a partial last record moved to xcert.jsonl.partial" % cut)
        self.sample = json.load(open(SAMPLE))["sample_rows"]
        bad = [r for r in self.sample if r.get("budget") != 137]
        if bad:                                            # the audited formula is R at budget 137; refuse anything else
            raise SystemExit("sample rows not at budget 137: %s" % [r["freed"] for r in bad[:5]])
        self.sample_sha = C.sha(SAMPLE)
        self.pin_sha = C.sha(PIN22) if os.path.exists(PIN22) else None
        self.host = socket.gethostname()

    # --- the cap: 600 CPU-h; no other-campaign term
    def cap_s(self):
        return CAP_H * H

    def other_used_s(self):
        return 0.0

    def sec7_limit_s(self):
        return None

    # --- the pin
    def digests_ok(self):
        bad = super().digests_ok()
        if bad:
            return bad
        for t in (C.CADICAL, C.LRATCHECK):                 # the tools themselves, not only against the run's self-test
            if not os.path.isfile(t) or C.sha(t) != TOOL_SHA[os.path.basename(t)]:
                return "tool differs from its pinned SHA-256: " + t
        if not os.path.exists(PIN22):
            return "pinned22.sha256 is missing"
        for line in open(PIN22):
            h, p = line.rstrip("\n").split("  ", 1)
            q = os.path.join(HERE, p)
            if not os.path.isfile(q) or C.sha(q) != h:
                return "a file differs from pinned22.sha256: " + p
        return None

    # --- the jobs
    def mk(self, q, F, row, control=False):
        j = self.job(q, F, row, khash(F), "audit", 137, "R", src=SAMPLE)
        j["control"] = control
        return j

    def source_jobs(self):
        first = [self.mk("P22_CTL", c["freed"], dict(ctl=c), control=True) for c in CONTROLS]
        rows = sorted(self.sample, key=lambda r: khash(r["freed"]))
        first += [self.mk("P22_" + group(r["src"]), r["freed"], dict(s=r["s"], src=r["src"], cpu_s=None)) for r in rows]
        out, tail = [], []
        for j in first:
            last = self.last.get(j["id"])
            if last is None:
                out.append(j)
            elif last["outcome"] in ("limit", "crash", "disk", "rejected") and last["attempt"] == 1:
                tail.append(dict(j, attempt=2, pass_="tail", prev=last))
            elif last["outcome"] == "halt":
                f1 = next((r for r in self.records if r["job"] == j["id"] and r["attempt"] == 1 and r["outcome"] != "halt"), None)
                (tail if last["attempt"] == 2 else out).append(
                    dict(j, attempt=2, pass_="tail", prev=f1) if last["attempt"] == 2 else dict(j))
        ctl = [j for j in out if j["control"]]
        ctl_done = all((self.last.get(self.mk("P22_CTL", c["freed"], {}, True)["id"]) or {}).get("outcome") == "checked"
                       for c in CONTROLS)
        if not ctl_done:                                   # the sample waits until every control has ended checked
            return ctl + [j for j in tail if j["control"]]
        return ctl + tail + [j for j in out if not j["control"]]

    # --- a halt persists: the pool does not start while POOL_HALT exists or the records hold a halting outcome
    def halting_record(self):
        fin = {}
        for r in self.records:
            if r["outcome"] != "halt":
                fin[r["job"]] = r
        for r in fin.values():
            if r["outcome"] in ("sat", "construction"):
                return "%s outcome on %s" % (r["outcome"], r["job"])
            if r.get("control") and r["outcome"] not in ("checked", "limit", "crash", "disk", "cap"):
                return "control %s ended %s" % (r["key"], r["outcome"])
            e = r.get("control_expect")
            if r.get("control") and r["outcome"] == "checked" and e and (
                    r["build"].get("dimacs_sha256") != e["dimacs_sha256"] or r.get("proof_sha256") != e["proof_sha256"]):
                return "control %s differs from Phase 21" % r["key"]
        rej = [r for r in fin.values() if r["outcome"] == "rejected" and r["attempt"] == 2]
        if len(rej) >= 2:
            return "two rows rejected at their final attempt"
        return None

    def run(self):
        import fcntl
        if self.flag("POOL_HALT"):
            print("POOL_HALT exists: " + open(os.path.join(C.CERT, "POOL_HALT")).read().strip())
            return 5
        why = self.halting_record()
        if why:
            self.do_halt("at start: " + why)
            return 5
        self.plock = open(os.path.join(C.PROOFS, ".pool22.lock"), "w")   # one pool per proof folder too
        try:
            fcntl.flock(self.plock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            print("another pool uses " + C.PROOFS)
            return 4
        if subprocess.run(["zstd", "--version"], capture_output=True).returncode != 0:
            print("zstd is missing")
            return 4
        return super().run()

    # --- a wall deadline for every step
    def step(self, j, name):
        super().step(j, name)
        lim = C.LIMITS[j["pass_"]]
        cpu = {"xcore_build": 2 * H, "solve": lim["solve"], "check": lim["check"], "digest": 4 * H, "xcore_decode": 2 * H}[name]
        j["wall_deadline"] = time.time() + WALL_FACTOR * cpu

    def advance(self, j):
        s = j.get("step")
        if s is not None and s.rc is None and time.time() > j.get("wall_deadline", float("inf")):
            s.kill()
            j["wall_killed"] = j.get("name")
        super().advance(j)

    # --- a fresh work folder for every attempt (a tail attempt reads the kept DIMACS file of attempt 1's folder)
    def start(self, j):
        d = os.path.join(C.WORK, j["q"], key(j["F"]).replace(",", "_"), "%s_a%d" % (j["mode"], j["attempt"]))
        if os.path.isdir(d):
            shutil.rmtree(d)
        super().start(j)

    # --- the records
    def close(self, j, outcome, **kw):
        if outcome == "checked" and kept(j["F"]) and os.path.exists(j["proof"]):
            os.makedirs(KEEP, exist_ok=True)
            z = os.path.join(KEEP, os.path.basename(j["proof"]) + ".zst")
            r = subprocess.run(["nice", "-n", "19", "zstd", "-q", "-f", "-T8", "-3", j["proof"], "-o", z],
                               capture_output=True, text=True)
            kw["proof_zst"] = z if r.returncode == 0 else None
            kw["proof_zst_sha256"] = C.sha(z) if r.returncode == 0 else None
            if r.returncode != 0:
                self.alert("ZSTD", "zstd failed on %s: %s" % (j["proof"], r.stderr[-500:]))
        row = j.get("row") or {}
        if j.get("wall_killed"):
            kw["wall_killed"] = j["wall_killed"]
        kw.update(limits=C.LIMITS[j["pass_"]], cap_h=CAP_H, step_nice=19, controls=len(CONTROLS))
        kw.update(phase="22", host=self.host, nice=os.nice(0), load=[round(x, 1) for x in os.getloadavg()],
                  pinned22_sha256=self.pin_sha, sample_sha256=self.sample_sha, s=row.get("s"),
                  row_src=row.get("src"), group=j["q"][4:])
        if j["control"]:
            c = row["ctl"]
            kw["control_expect"] = dict(dimacs_sha256=c["dimacs_sha256"], proof_sha256=c["proof_sha256"])
        super().close(j, outcome, **kw)

    def after_record(self, rec):
        super().after_record(rec)
        if rec.get("control") and rec["outcome"] == "checked":
            e = rec.get("control_expect") or {}
            if rec["build"].get("dimacs_sha256") != e.get("dimacs_sha256") or rec.get("proof_sha256") != e.get("proof_sha256"):
                self.do_halt("control %s differs from Phase 21 (DIMACS or proof SHA-256)" % rec["key"])
        elif rec.get("control") and rec["outcome"] not in ("checked", "halt"):
            self.do_halt("control %s ended %s" % (rec["key"], rec["outcome"]))


if __name__ == "__main__":
    a = sys.argv
    if len(a) > 1 and a[1] == "selftest":
        os.makedirs(C.CERT, exist_ok=True)
        sys.exit(C.selftest("selftest.json"))
    if len(a) > 1 and a[1] == "pool":
        os.makedirs(C.CERT, exist_ok=True)
        sys.exit(Pool22().run())
    sys.exit(__doc__)
