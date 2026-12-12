"""patch21.py -- the registered lines of Phase 21's r14c.py (PREREG_phase21.md Section 2).

Usage:
  python patch21.py apply PINNED TARGET   write TARGET = the pinned r14c.py with the four registered replacements
  python patch21.py check PINNED TARGET   exit 0 if TARGET is byte-equal to the pinned file with the replacements applied
Each old text must occur exactly once in the pinned file, else the script exits 2 and writes nothing.

P1 adds the switch P21_PENDING (environment variable P21_CERT_PENDING = "1"; exported by p21_driver.sh for Phase 21's shards
only; the copy's controls run without it).  P2 marks a set whose cegar child ended EXHAUSTED with at least one pattern (a core
or a residual pattern) as pending when the switch is on, and skips the glucose4 second solver for it.  P3 writes a pending
set's row with its cores and residual patterns as the cegar child returned them, and, when r14c's status would be
ALL_REFUTED, as UNDECIDED with reason certificate_pending and status_if_certified ALL_REFUTED (cert21.py then certifies the
formula second_solver would solve, rebuilt from the row).  A residual pattern SOLVED stays a SOLVED row; a residual pattern
undecided stays the UNDECIDED row r14c writes.  P4 adds p21_switch true to every row close_set_c writes when the switch is on.
"""
import hashlib, sys

PINNED_SHA = "28f6a1153ac36fea66428e7276ba4e186b620e3c841bc5986824dbadcc43ad9c"   # ../phase17_cores/r14c.py in pinned17

P1_OLD = ("XCORE_TIMEOUT = 43200         # seconds, hard limit of the second-solver child of a set closed with cores (as r14x's)\n")
P1_NEW = (P1_OLD +
          "P21_PENDING = os.environ.get(\"P21_CERT_PENDING\") == \"1\"   # Phase 21: no second solver; cert21.py certifies the row\n")

P2_OLD = ("    xc = None\n"
          "    if e[\"state\"] == \"EXHAUSTED\" and e[\"cores\"]:\n")
P2_NEW = ("    xc = None\n"
          "    pending = P21_PENDING and e[\"state\"] == \"EXHAUSTED\" and bool(e[\"cores\"] or e[\"residual\"])   # Phase 21\n"
          "    if e[\"state\"] == \"EXHAUSTED\" and e[\"cores\"] and not pending:\n")

P3_OLD = ("    return row(status=status, patterns=len(pats), verdicts=sorted(set(vs)),\n"
          "               excepted_primes=sorted({q for p in pats for q in p.get(\"excepted_primes\", [])}), detail=pats,\n"
          "               cores=len(e[\"cores\"]), residual=len(bits_list), patterns_seen=e[\"patterns_seen\"], cert_errors=e.get(\"cert_errors\", 0),\n"
          "               cert_timeouts=e.get(\"cert_timeouts\", 0), xcheck_cores=xc, cegar_s=e.get(\"seconds\"), cap_reason=e.get(\"cap_reason\"))\n")
P3_NEW = ("    extra = {}\n"
          "    if pending:                                           # Phase 21: the row carries what cert21.py needs\n"
          "        extra = dict(cores_list=e[\"cores\"], residual_list=e[\"residual\"], xcheck_skipped=True)\n"
          "        if status == \"ALL_REFUTED\":\n"
          "            extra.update(reason=\"certificate_pending\", status_if_certified=\"ALL_REFUTED\")\n"
          "            status = \"UNDECIDED\"\n" + P3_OLD[:-2] + ", **extra)\n")

P4_OLD = ("        kw.update(freed=list(freed), budget=budget, wall_s=round(time.time() - t0, 2), cpu_s=round(cpu_now() - c0, 2))\n"
          "        return kw\n")
P4_NEW = ("        kw.update(freed=list(freed), budget=budget, wall_s=round(time.time() - t0, 2), cpu_s=round(cpu_now() - c0, 2))\n"
          "        if P21_PENDING:                                   # Phase 21: every row of close_set_c records the switch\n"
          "            kw[\"p21_switch\"] = True\n"
          "        return kw\n")

REPLACEMENTS = [("P1", P1_OLD, P1_NEW), ("P2", P2_OLD, P2_NEW), ("P3", P3_OLD, P3_NEW), ("P4", P4_OLD, P4_NEW)]


def patched(text):
    for name, old, new in REPLACEMENTS:
        n = text.count(old)
        if n != 1:
            sys.stderr.write("%s: old text occurs %d times\n" % (name, n))
            sys.exit(2)
        text = text.replace(old, new)
    return text


def main():
    mode, pinned, target = sys.argv[1:4]
    raw = open(pinned, "rb").read()
    if hashlib.sha256(raw).hexdigest() != PINNED_SHA:
        sys.stderr.write("the pinned r14c.py differs from pinned17\n")
        return 2
    new = patched(raw.decode("utf-8")).encode("utf-8")
    if mode == "apply":
        with open(target, "wb") as f:
            f.write(new)
        print(hashlib.sha256(new).hexdigest())
        return 0
    if mode == "check":
        ok = open(target, "rb").read() == new
        print("patch21 check:", "OK" if ok else "DIFFERS")
        return 0 if ok else 1
    return 2


if __name__ == "__main__":
    sys.exit(main())
