"""Gate B: python corrupt_gate.py PROOFDIR SEED ID1 ID2 ...
For each instance: (1) delete one seeded-random CORE lemma (core lemmas from drat-trim -l) from the proof -> must be
NOT VERIFIED; (2) delete one seeded-random line (any line, informational: DRAT proofs are redundant, so this may
still verify).  Writes <id>_corrupt_core.drat / <id>_corrupt_rand.drat (text DRAT) and prints one JSON line per id."""
import sys, os, json, random, subprocess, time
HERE = os.path.dirname(os.path.abspath(__file__)); DRAT = os.path.join(os.path.dirname(HERE), "drat-trim", "drat-trim.exe")
def bin2text(b):
    out = []; i = 0; n = len(b)
    while i < n:
        c = b[i]; assert c in (97, 100), (i, c)
        lits = ["d"] if c == 100 else []; i += 1
        while True:
            if b[i] == 0: i += 1; break
            lit = 0; sh = 0
            while True:
                byte = b[i]; i += 1; lit |= (byte & 0x7f) << sh; sh += 7
                if byte >> 7 == 0: break
            lits.append(str((1 if lit % 2 == 0 else -1) * (lit >> 1)))
        out.append(" ".join(lits + ["0"]))
    return out
def check(cnf, drat, extra=()):
    r = subprocess.run([DRAT, cnf, drat, "-t", "7200"] + list(extra), capture_output=True, text=True); o = r.stdout + r.stderr
    return "VERIFIED" if "s VERIFIED" in o else ("NOT VERIFIED" if "s NOT VERIFIED" in o else "NO VERDICT"), [l for l in o.splitlines() if l.strip()][-3:]
def write(lines, path):
    with open(path, "w", newline="\n") as f: f.write("\n".join(lines) + "\n")
pdir, seed = sys.argv[1], int(sys.argv[2]); rng = random.Random(seed)
for sid in sys.argv[3:]:
    t0 = time.time(); cnf, drat = os.path.join(pdir, sid + ".cnf"), os.path.join(pdir, sid + ".drat")
    lines = bin2text(open(drat, "rb").read()); rec = {"id": sid, "lines": len(lines)}
    core = os.path.join(pdir, sid + "_core.lemmas"); v0, _ = check(cnf, drat, ["-l", core]); rec["original"] = v0
    core_lemmas = [l.strip() for l in open(core) if l.strip() and not l.startswith("d")]
    rec["core_lemmas"] = len(core_lemmas)
    # (1) delete one random core lemma (match as a literal set among addition lines)
    target = frozenset(rng.choice(core_lemmas).split()[:-1]); pos = None
    for i, l in enumerate(lines):
        if not l.startswith("d") and frozenset(l.split()[:-1]) == target: pos = i; break
    assert pos is not None, "core lemma not found in proof"
    rec["deleted_core_line"] = pos; rec["deleted_core_lemma"] = lines[pos]
    cc = lines[:pos] + lines[pos + 1:]; pc = os.path.join(pdir, sid + "_corrupt_core.drat"); write(cc, pc)
    rec["corrupt_core"], rec["corrupt_core_tail"] = check(cnf, pc)
    # (2) delete one uniformly random line (informational)
    j = rng.randrange(len(lines)); rec["deleted_rand_line"] = j; rec["deleted_rand_text"] = lines[j][:80]
    cr = lines[:j] + lines[j + 1:]; pr = os.path.join(pdir, sid + "_corrupt_rand.drat"); write(cr, pr)
    rec["corrupt_rand"], rec["corrupt_rand_tail"] = check(cnf, pr)
    for f in (pc, pr, core):
        try: os.remove(f)
        except OSError: pass
    rec["sec"] = round(time.time() - t0, 1); print(json.dumps(rec), flush=True)
