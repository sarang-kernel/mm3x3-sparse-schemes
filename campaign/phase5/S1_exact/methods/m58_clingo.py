"""Method 58: answer-set programming (clingo).  Exact dyadic one-hot model (dyadic_model): every Boolean is a choice
atom x(V); clauses become integrity constraints; the scaled identities become #sum constraints with integer weights
(exact over Z[1/2]); symmetry-breaking rules are the scaling/lex clauses of the model."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import common, dyadic_model
import clingo

def solve(fixed, m, budget_freed, timeout_s, rng, kexp=None):
    R = common.residual_target(fixed)
    M = dyadic_model.build(fixed, m, budget_freed, R, kexp=kexp)
    out = [f"{{x(1..{M.nvars})}}."]
    lit = lambda l: f"not x({l})" if l > 0 else f"x({-l})"          # constraint body: clause violated
    for cl in M.clauses: out.append(":- " + ", ".join(lit(l) for l in cl) + ".")
    for terms, rhs in M.lin:
        out.append(":- #sum{ " + "; ".join(f"{c},{i} : x({v})" for i, (c, v) in enumerate(terms)) + f" }} != {rhs}.")
    vars_, bound = M.card
    out.append("card(" + ";".join(map(str, vars_)) + ").")
    out.append(":- #sum{ 1,V : x(V), card(V) } > " + str(bound) + ".")
    prg = "\n".join(out)
    ctl = clingo.Control(["1", f"--seed={rng.randrange(1 << 20)}"])
    ctl.add("base", [], prg); ctl.ground([("base", [])])
    found = {}
    def on_model(mdl):
        found["atoms"] = {s.arguments[0].number for s in mdl.symbols(atoms=True) if s.name == "x"}
    with ctl.solve(on_model=on_model, async_=True) as h:
        if not h.wait(timeout_s): h.cancel()
        res = h.get()
    if res.satisfiable: return "SAT", M.decode(lambda v: v in found["atoms"])
    if res.unsatisfiable: return "UNSAT", None
    return "UNKNOWN", None
