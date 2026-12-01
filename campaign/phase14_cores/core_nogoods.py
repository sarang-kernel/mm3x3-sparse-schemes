"""core_nogoods.py -- certificate-core no-goods for pattern-level rebuilds (Phase 14 draft, 21 November 2026).

A pattern refuted by an R17 certificate cell with D = +-1 is infeasible over every field because of a small part of it: the
contradicting cell and the binomial cells whose rows enter the lattice combinations (the 'lam' of each step) that reduce
the terms of that cell.  Every pattern in which each of these cells has exactly the same set of terms (the same products
contributing to it) satisfies the same binomial equations and the same reduction, so it is refuted by the same
certificate.  The core no-good excludes all of them at once:

    OR over freed slots f and core cells c of  [ the term of slot f in cell c differs from the refuted pattern ].

Kept products are fixed, so only freed slots enter.  The literal 'term absent' is (not y_i or not y_j or not y_k); the
literal 'term present' is a fresh variable v with v -> y_i, v -> y_j, v -> y_k.  Both directions are sound: a clause can
only be satisfied by a pattern that differs from the refuted one in some core cell.

cegar() replaces the enumerate-then-decide loop of r14x.close_set for one freed set: find an admissible pattern; if it has
a certificate cell with D = +-1, add its smallest core no-good; otherwise keep it as a residual pattern (plain no-good)
for the full decision of r14x (R17 moduli test, pattern solver).  verify_core() re-derives the certificate on other
patterns that satisfy a core, as a soundness check.
"""
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "phase13_patterns"))
import r14x  # noqa: E402  (sets up the campaign paths)
from r14x import SR, cnf_x, nogood  # noqa: E402
import r17_decide as R17  # noqa: E402
import family138 as F138  # noqa: E402
from pysat.solvers import Solver  # noqa: E402


def row_cells(P):
    """Cells of the binomial rows of R17.binomial_data(P), in row order.  Each row is rebuilt from its cell's terms
    (+1 for the coordinates of the first term, -1 for those of the second; right-hand side 0 for a target cell, 1 for a
    zero cell) and must equal the row and right-hand side of binomial_data, so a misaligned order fails here."""
    Pr, nt = R17.renumber(P)
    sk = [[0] * 27 for _ in range(nt)]
    for t, c in Pr:
        sk[t][c] = 1
    cl = F138.cells(sk)
    B = R17.binomial_data(P)
    pos = {tuple(tc): i for i, tc in enumerate(B["coords"])}
    cells = []
    for cell, ts in cl.items():
        tg = cell in F138.TGT
        if (tg and len(ts) == 1) or (not tg and len(ts) == 2):
            cells.append((tuple(cell), tg, list(ts)))
    assert len(cells) == len(B["rows"]), (len(cells), len(B["rows"]))
    for r, (cell, tg, ts) in enumerate(cells):
        row = [0] * B["n"]
        for sgn, t in zip((1, -1), ts):
            for a_ in (pos[(t, cell[0])], pos[(t, 9 + cell[1])], pos[(t, 18 + cell[2])]):
                row[a_] += sgn
        assert row == list(B["rows"][r]) and (0 if tg else 1) == B["rhs"][r], ("row/cell mismatch", r, cell)
    return [c for c, _, _ in cells]


def cert_cores(P):
    """(certificate, cores): cores are (cell, D, sorted core cells) for every certificate cell with D = +-1, smallest first."""
    c = R17.certificate(P)
    if c["status"] != "infeasible_char0":
        return c, []
    rc = row_cells(P)
    cores = []
    for ce in c["certificates"]:
        D = ce["D"]
        if not (isinstance(D, int) or (hasattr(D, "denominator") and D.denominator == 1)) or abs(int(D)) != 1:
            continue
        cells = {tuple(ce["cell"])}
        for st in ce["steps"]:
            for r in (st.get("lam") or {}):
                cells.add(rc[int(r)])
        cores.append((tuple(ce["cell"]), int(D), sorted(cells)))
    cores.sort(key=lambda x: len(x[2]))
    return c, cores


def term(bitsrow, cell):
    i, j, k = cell
    return 1 if (bitsrow[i] and bitsrow[9 + j] and bitsrow[18 + k]) else 0


def core_clause(core_cells, y, bits, newvar):
    """Clause excluding every pattern that agrees with BITS on the terms of the freed slots in CORE_CELLS.
    newvar() returns a fresh variable id.  Returns (clause, extra clauses)."""
    clause, extra = [], []
    for f in range(len(y)):
        for (i, j, k) in core_cells:
            yi, yj, yk = y[f][i], y[f][9 + j], y[f][18 + k]
            if term(bits[f], (i, j, k)):
                clause += [-yi, -yj, -yk]
            else:
                v = newvar()
                extra += [[-v, yi], [-v, yj], [-v, yk]]
                clause.append(v)
    return clause, extra


def agree_clauses(core_cells, y, bits):
    """Clauses that force agreement with BITS on the core (for verify_core)."""
    out = []
    for f in range(len(y)):
        for (i, j, k) in core_cells:
            yi, yj, yk = y[f][i], y[f][9 + j], y[f][18 + k]
            if term(bits[f], (i, j, k)):
                out += [[yi], [yj], [yk]]
            else:
                out.append([-yi, -yj, -yk])
    return out


def maxvar(cl):
    return max((abs(l) for c in cl for l in c), default=0)


def cegar(s, freed, budget, cap_resid, time_limit, stop=None, solver="cadical153", lex=True, cert_limit=900, max_patterns=20000,
          hard_end=None):
    """One freed set.  Returns dict(state, cores, residual, patterns_seen, cert_s, cert_errors, cert_timeouts, seconds) with
    state EXHAUSTED, CAP (more than CAP_RESID residual patterns, or more than MAX_PATTERNS patterns in all), TIME
    (TIME_LIMIT seconds passed, checked before each SAT call) or INTERRUPTED.  cores lists, for every core no-good added, the
    certificate cell, its D, the core cells and the freed rows of the refuted pattern; residual lists the patterns (bit rows)
    without a certificate cell with D = +-1 (an exception in the certificate, or a certificate that takes longer than
    min(CERT_LIMIT, seconds left before HARD_END) seconds, also makes a pattern residual).  The second-solver check of a
    set closed with cores is second_solver(), run by the caller in its own child."""
    t0 = time.time()
    cl, y, _ = cnf_x(s, freed, budget, lex=lex, redundant=True)
    out = dict(state=None, cores=[], residual=[], cert_s=0.0, patterns_seen=0, cert_errors=0, cert_timeouts=0)
    if cl is None:
        out.update(state="EXHAUSTED", trivial=True, seconds=round(time.time() - t0, 2))
        return out
    top = [maxvar(cl)]

    def newvar():
        top[0] += 1
        return top[0]
    with Solver(name=solver, bootstrap_with=cl) as S:
        while True:
            if stop is not None and stop():
                out["state"] = "INTERRUPTED"
                break
            if time.time() - t0 > time_limit:
                out["state"] = "TIME"
                break
            if not S.solve():
                out["state"] = "EXHAUSTED"
                break
            if out["patterns_seen"] >= max_patterns:
                out["state"] = "CAP"
                out["cap_reason"] = "patterns"
                break
            m = set(v for v in S.get_model() if v > 0)
            bits = [[1 if y[f][c] in m else 0 for c in range(27)] for f in range(len(y))]
            out["patterns_seen"] += 1
            P = [tuple(p) for p in SR.positions(s, freed, bits)]
            t1 = time.time()
            try:
                lim = cert_limit if hard_end is None else max(0.001, min(cert_limit, hard_end - time.time()))
                with time_limit_s(lim):
                    _, cores = cert_cores(P)
            except CertTimeout:
                cores = []
                out["cert_timeouts"] += 1
            except Exception:
                cores = []
                out["cert_errors"] += 1
            out["cert_s"] += time.time() - t1
            if cores:
                cell, D, cells = cores[0]
                clause, extra = core_clause(cells, y, bits, newvar)
                for e in extra:
                    S.add_clause(e)
                S.add_clause(clause)
                out["cores"].append(dict(cell=list(cell), D=D, cells=[list(c) for c in cells],
                                         freed_rows=["".join(map(str, b)) for b in bits]))
            else:
                if len(out["residual"]) >= cap_resid:
                    out["state"] = "CAP"
                    out["cap_reason"] = "residual"
                    break
                out["residual"].append(bits)
                S.add_clause(nogood(y, bits))
    out["cert_s"] = round(out["cert_s"], 2)
    out["seconds"] = round(time.time() - t0, 2)
    return out


def second_solver(s, freed, budget, cores, residual, lex=True):
    """glucose4 on cnf_x without the redundant clauses, plus the core clauses and residual no-goods: 'UNSAT' or 'SAT'."""
    cl, y, _ = cnf_x(s, freed, budget, lex=lex, redundant=False)
    if cl is None:
        return "UNSAT"
    top = [maxvar(cl)]

    def newvar():
        top[0] += 1
        return top[0]
    extra = []
    for c in cores:
        bits = [[int(ch) for ch in row] for row in c["freed_rows"]]
        clause, ex = core_clause([tuple(x) for x in c["cells"]], y, bits, newvar)
        extra += ex + [clause]
    for bits in residual:
        extra.append(nogood(y, bits))
    with Solver(name="glucose4", bootstrap_with=cl + extra) as S:
        return "SAT" if S.solve() else "UNSAT"


class CertTimeout(BaseException):
    """Raised by time_limit_s; a BaseException so that an except Exception inside the certificate does not swallow it."""


class time_limit_s:
    """Wall-clock limit for a block (SIGALRM; Linux); raises CertTimeout."""
    def __init__(self, seconds):
        self.seconds = seconds

    def __enter__(self):
        import signal
        self.old = signal.signal(signal.SIGALRM, self._raise)
        signal.setitimer(signal.ITIMER_REAL, self.seconds)
        return self

    def _raise(self, *a):
        raise CertTimeout()

    def __exit__(self, *a):
        import signal
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, self.old)
        return False


def agrees(bits, core_cells, ref_bits):
    """True if BITS has the same term as REF_BITS in every core cell for every freed slot (the core no-good excludes it)."""
    return all(term(bits[f], c) == term(ref_bits[f], c) for f in range(len(bits)) for c in core_cells)


def clause_excludes(core_cells, ref_bits, bits):
    """Whether the clause of core_clause(core_cells, ., ref_bits, .) excludes the assignment BITS, decided by a solver on
    the clause and its extra clauses with the y variables fixed to BITS (a direct test of core_clause)."""
    nf = len(bits)
    y = [[1 + 27 * f + c for c in range(27)] for f in range(nf)]
    top = [27 * nf]

    def newvar():
        top[0] += 1
        return top[0]
    clause, extra = core_clause(core_cells, y, ref_bits, newvar)
    units = [[y[f][c] if bits[f][c] else -y[f][c]] for f in range(nf) for c in range(27)]
    with Solver(name="cadical153", bootstrap_with=[clause] + extra + units) as S:
        return not S.solve()


def verify_core(s, freed, budget, bits, core, nsamples=20, solver="cadical153"):
    """Patterns other than BITS that agree with it on CORE (cell, D, cells): each must have a certificate cell CELL with
    D = +-1.  Returns (checked, failures, exhausted)."""
    cell, D, cells = core
    cl, y, _ = cnf_x(s, freed, budget, lex=True, redundant=True)
    checked, fails = 0, []
    with Solver(name=solver, bootstrap_with=cl + agree_clauses(cells, y, bits)) as S:
        S.add_clause(nogood(y, bits))
        while checked < nsamples:
            if not S.solve():
                return checked, fails, True
            m = set(v for v in S.get_model() if v > 0)
            b2 = [[1 if y[f][c] in m else 0 for c in range(27)] for f in range(len(y))]
            P = [list(p) for p in SR.positions(s, freed, b2)]
            c = R17.certificate(P)
            ok = any(tuple(ce["cell"]) == tuple(cell) and abs(int(ce["D"])) == 1 for ce in c.get("certificates", [])
                     if isinstance(ce["D"], int) or getattr(ce["D"], "denominator", 0) == 1)
            checked += 1
            if not ok:
                fails.append(b2)
            S.add_clause(nogood(y, b2))
    return checked, fails, False
