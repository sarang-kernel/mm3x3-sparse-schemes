"""collect22.py -- population and hash sample of Phase 22's audit (PREREG_phase22.md Sections 2 and 3).

Every orbit representative of a freed sextuple of R (strata s = 27 to 42) whose deciding row comes from Phases 13
(credited Q3 snapshot), 16, 17 or 20, by the rules of summarize20.phase20_entries and summarize21.entries21 (Phase 16/17
combined rows first, then the credited Q3 row, then a Phase 20 row), and whose deciding status is UNSAT (not trivial) with no certificate cores (tier (i): an UNSAT answer of the pattern
enumeration alone; an UNSAT row closed with cores is tier (ii) or (iii) and is not audited here).
Phase 21's own rows are excluded: Phase 21's Section 7 audited them.  The sample is the representatives F with
int(sha256("phase22:" + key(F)), 16) % MOD == 0.

Usage:  python collect22.py MOD OUT.json
"""
import gzip, hashlib, json, os, sys
from itertools import combinations
HERE = os.path.dirname(os.path.abspath(__file__))
C = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(C, "phase20_strata"))
import summarize20 as S20  # noqa: E402
S17, S16 = S20.S17, S20.S16
P14D, P17D, P20D = (os.path.join(C, d) for d in ("phase14_cores", "phase17_cores", "phase20_cores"))
P16DIR, P17DIR = os.path.join(C, "phase16_r6"), os.path.join(C, "phase17_closure")
MAN20 = os.path.join(C, "phase20_strata", "sets20", "manifest20.json")


def key(F):
    return ",".join(map(str, F))


def main(mod, outp):
    man16, canon, q3, snapsha, s_of = S20.ctx(P16DIR)
    qhdr = json.loads(gzip.decompress(open(os.path.join(P16DIR, "q3snap.json.gz"), "rb").read()))["header"]
    assert qhdr["scheme"] == "R" and qhdr["budget"] == 137, qhdr
    man17 = S17.load17(os.path.join(P17DIR, "sets17", "manifest17.json"))
    new, *_ = S17.combine(P14D, P17D, man16, man17, canon, True)
    m20 = S20.load20(MAN20)
    roles = m20["roles"]
    new20, budgets = {}, {}
    for name in S20.BLOCKS:
        qdir = os.path.join(P20D, name)
        by = S20.rows20(P20D, name)
        budgets[name] = m20["files"].get(name, {}).get("budget")
        for F, r in by.items():
            if roles.get(key(F)) in S20.CONTROL_ROLES:
                continue
            c = canon(F)
            if c != tuple(sorted(F)) or S16.credited(q3, c) or (c in new and S16.decided(new[c][1])):
                continue
            new20[c] = (name, r)
    reps = sorted({canon(F) for F in combinations(range(23), 6)})
    pop, counts, excluded = [], {}, {"phase21_or_undecided": 0, "trivial": 0, "closed_with_cores": 0, "budget_not_137": 0}
    for F in reps:
        s = s_of(F)
        if F in new and S16.decided(new[F][1]):
            src, r = new[F]
        elif S16.credited(q3, F):
            src, r = "Q3", q3[F]
        elif F in new20 and S16.decided(new20[F][1]):
            src, r = new20[F]
        else:
            excluded["phase21_or_undecided"] += 1
            continue
        if r.get("status") != "UNSAT":
            continue
        if r.get("trivial"):
            excluded["trivial"] += 1
            continue
        budget = qhdr["budget"] if src == "Q3" else (r.get("budget") if r.get("budget") is not None else budgets.get(src))
        if budget != 137:                          # the audited formula is at budget 137 (scheme R in every source)
            excluded["budget_not_137"] += 1
            continue
        if r.get("cores"):                         # closed with certificate cores: tier (ii) or (iii), not tier (i)
            excluded["closed_with_cores"] += 1
            continue
        grp = "Q3" if src == "Q3" else src.split("_")[0]
        counts.setdefault(grp, {}).setdefault(s, 0)
        counts[grp][s] += 1
        pop.append(dict(freed=list(F), s=s, src=src, budget=budget, status=r["status"], cores=r.get("cores"),
                        hit=int(hashlib.sha256(("phase22:" + key(F)).encode()).hexdigest(), 16) % mod == 0))
    sample = [p for p in pop if p["hit"]]
    out = dict(mod=mod, population=len(pop), sample=len(sample), excluded=excluded,
               population_by_source_stratum={g: dict(sorted(v.items())) for g, v in sorted(counts.items())},
               sample_by_source={g: sum(1 for p in sample if (("Q3" if p["src"] == "Q3" else p["src"].split("_")[0]) == g)) for g in counts},
               population_by_folder={f: sum(1 for p in pop if p["src"] == f) for f in sorted({p["src"] for p in pop})},
               q3_header=qhdr, e20_budgets=budgets, sample_rows=sample)
    json.dump(out, open(outp, "w"), indent=1)
    print(json.dumps({k: v for k, v in out.items() if k != "sample_rows"}, indent=1))


if __name__ == "__main__":
    main(int(sys.argv[1]), sys.argv[2])
