# Phase 22 review record

Reviews of PREREG_phase22.md, three reviewers per round, working independently (A: systems robustness; B: statistics,
sampling and the claim licensed; C: correctness of what is certified). The full reports were given in the working session;
this file records their verdicts and blocking findings and what was done about each. Drafts: PREREG_phase22_draft1.md,
PREREG_phase22_draft2.md, and PREREG_phase22.md (draft 3, pinned in ledger entry 645).

## Round 1 (draft 1): A 5/10, B 6/10, C 5/10, all GO WITH CHANGES

Blocking findings: replace the multiprocessing runner by a main-process scheduler with process groups, kills, signal
handling, nice 19, a parent-death signal and at most 96 processes; proof-size and disk control; classify signals and
limits; fresh work folders and a DIMACS hash check; fsync'd records with partial-line tolerance; a retry pass at doubled
limits; enforce the 600 CPU-h cap and record rows not run; a SAT path that verifies and decodes the model; formula
identity with the original runs; statistics with every row without a proof counted as false, per source, no per-stratum
claim; more fields per record; kept proofs; tests; explain the apparent source imbalance of the sample.
Done in draft 2: the runner became Phase 21's pinned pool (cert21.py) with Phase 22's job source, cap and pin; the subset
check (subset22.py) replaced byte-level identity; the imbalance was an addition error in draft 1.

## Round 2 (draft 2): A 7/10, B 7/10, C 7.5/10, all GO WITH CHANGES

Blocking findings and what was done (draft 3, audit22.py v2.1):
- A: a halt did not persist without Phase 21's driver -> the pool refuses to start while POOL_HALT exists or the records
  hold a halting outcome; run22.sh pinned. Test variables could change the pinned run -> refused on the pinned folder.
  The pin was stale and incomplete; tools pinned only against the run's own self-test -> pin regenerated with every
  file; tool SHA-256s hard-coded.
- B: the rehearsals had solved sample rows before the pin -> disclosed in the pre-registration; the pinned run solved
  all 861 again; later rehearsals used non-sample rows. The paper text generated for failures was wrong -> outcome
  classes split (sat, rejected, subset_failed, open). The subset check rested on today's code -> tied to the pinned
  r14x.py digest; wording of the licensed statement and of tier (i') corrected.
- C: the budget was hard-coded -> read per row, enforced, population reported by folder. Stale pin (as above).
Non-blocking findings adopted: controls gate the sample; wall deadline; partial-line repair; fresh attempt folders;
proof-folder lock; zstd alert; DIMACS SHA-256 check in subset22.py; the audited and original formulas stated equivalent
(the dropped clauses are implied); statistical assumptions stated; bounds not simultaneous; no pooled bound.
Not adopted: separate classes for SIGKILL, SIGABRT and rc 0 (all count as open and are retried, so the bound is
unaffected); synthetic unit tests beyond rehearsals C to G.

Rehearsals before the pin (scratch folders on k999): A and B (draft 2), C to G (draft 3); all behaved as registered.
