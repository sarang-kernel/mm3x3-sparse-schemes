

## Round 4 (21 November 2026)

Material: the round-3 dispositions, the dry runs (results/dryrun), the third development run of the controls on the
files to be pinned, and the diff since round 3. All three sandboxes started this time: A ran install() and synthetic C
runs through merge and c_sets.py, B ran install() and the k5 checks on two sets, C ran an independent core-sufficiency
and single-cell mutation check on cores of R. The lead told B the verdicts of A and C and asked it to conclude within
about 15 minutes, because the node session was closing; B stopped its reproduction after two of the seven k5 sets.

| reviewer | verdict | score | blockers | should | nits |
|---|---|---|---|---|---|
| A | APPROVE | 9 | 0 | 0 | 6 |
| B | APPROVE | 9 | 0 | 0 | 5 |
| C | APPROVE | 9 | 0 | 0 | 5 |

All eleven round-3 findings of A resolved; B: six resolved, two partly (records overtaken by the third development run;
no core control on a library pattern, accepted as a follow-up); C: all resolved, T3-4 partly (driver shell flow not run).

| topic | findings | disposition |
|---|---|---|
| third development run not in the text or the pin list | A T4-3, B T4-1 | fixed (text): Section 4 names the three runs and the two stopped starts; the pin list holds the third run's files |
| reporting of Q3 and Q4 with their C questions | A T4-4, B T4-2 | fixed (text): counts within and beyond Phase 13's prefix; complete only if every representative has a decided row; Q4's cap stated as an estimate |
| k7 single-cell drops and their meaning | C T4-1 | fixed (text): 282 and 94 drops, none agreeing; part B detects gross defects, not one missing cell; 'k7 included' |
| assert-based checks under python -O | A T4-1 | recorded in the pin entry: PYTHONOPTIMIZE unset, sys.flags.optimize 0 |
| process match and stale files before the start | A T4-2, B T4-3, C T4-3 | recorded in the pin entry: the match lists exactly the running Phase 13 driver; no stale C sets, merge reports or library folders |
| stale code comments | A T4-5, B T4-4, C T4-2 | not changed (instrument files; the gated run would be void); the pin entry says the PREREG governs |
| cert_errors on library patterns | C T4-5 | fixed (text): read as a cost, not a result |
| driver shell flow and summarize14 lib unexecuted | C T4-4 | not changed; the driver's first steps were watched at the start (C1 started with 4 shards) |
| k7 cegar seconds not recorded | A T4-6 | follow-up for the next revision |
| commit of the reviewed blobs | B T4-5 | the pin entry names it |

Phase 14 pinned in ledger entry 597. The driver started on the node at 15:22:22Z.
