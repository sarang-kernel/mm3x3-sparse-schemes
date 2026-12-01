"""build_long_v13.py -- writes the long form of paper version 1.3 (paper and Appendices A to F in one file).

Usage: python build_long_v13.py PAPER_v13.md PAPER_v8.md LONG_v12.md LEDGER.jsonl OUT.md

The long form of version 1.2 (artifacts/PAPER_with_appendices.md) is the paper of version 1.2 (PAPER_v8.md), a newline and
Appendices A to F; this is checked byte for byte. The appendices are generated from the record files of Phases 1 to 8 and
their section references (Sections 4, 5.7, 9, 9.2 and 11, and the '§' references to reports/REPORT.md) keep their numbers in
version 1.3, so they are carried over unchanged. A dated note at the head of Appendix A says what they cover; the ledger
count in it is read from the ledger file.  (17 November 2026)"""
import json
import sys

HEAD = "## Appendix A. Run ledger\n\n"


def main():
    p13, p12, long12, ledger, out = sys.argv[1:6]
    P13 = open(p13, encoding="utf-8", newline="").read()       # exact: no newline translation
    P12 = open(p12, encoding="utf-8", newline="").read()
    L12 = open(long12, encoding="utf-8", newline="").read()
    if not L12.startswith(P12 + "\n" + HEAD):
        raise SystemExit("the long form of version 1.2 is not the paper of version 1.2 followed by the appendices")
    apx = L12[len(P12) + 1:]
    for k in ("## Appendix A.", "## Appendix B.", "## Appendix C.", "## Appendix D.", "## Appendix E.", "## Appendix F."):
        if apx.count(k) != 1:
            raise SystemExit(f"appendix heading {k!r} found {apx.count(k)} times")
    if not P13.startswith("# ") or "Version 1.3" not in P13[:600]:
        raise SystemExit("the paper given is not version 1.3")
    n = sum(1 for line in open(ledger, encoding="utf-8") if line.strip())
    for line in open(ledger, encoding="utf-8"):
        if line.strip():
            json.loads(line)
    note = ("Appendices A to F are carried over unchanged from version 1.2 of 3 November 2026 and cover Phases 1 to 8; "
            "their counts of series, records, failures, open items, files and programs refer to that version. Phases 9 to "
            "12 are described in Sections 13 to 16 and in the reports named there, and their runs are entries of the "
            f"hash-chained ledger phase11_methods/ledger.jsonl ({n:,} entries when this version was built).\n\n")
    text = P13 + "\n" + apx.replace(HEAD, HEAD + note, 1)      # the join of version 1.2
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    print(json.dumps(dict(chars=len(text), paper_chars=len(P13), appendix_chars=len(apx), ledger_entries=n)))


if __name__ == "__main__":
    main()
