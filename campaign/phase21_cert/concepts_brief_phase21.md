# Phase 21: certified closures for strata 39 to 42 of the k = 6 rebuild of R

* **Author:** the lead
* **Date:** 2026-12-02

Input: campaign/phase21_cert/concept21.md and four Goldfish reviews in brainstorm mode (Zoom out, Inventive catalyst,
Design critic, Implementation readiness), each with a fresh context, the concept, the pilot rows, r14c.py,
core_nogoods.py, cert20.py and the Phase 17 and 20 records. Facts checked by the lead after the reviews: r14x.run gives a
set to shard (position mod W) after an optional seeded shuffle (r14x.py 505-507, 552-553); the live CPU of a child is its
own utime + stime only (_proc_cpu, 295-301); instrument children have RLIMIT_AS 32 GB and die with their shard (279-288);
Phase 20's driver measures free memory as MemAvailable; Phase 20's threshold control passed (9 of 9 SOLVED with valid
support-138 schemes on R's pattern, 23.0 CPU-h) and E20_CAL started at 18:39Z with 64 shards.

## Overview

Finish the k = 6 rebuild of R at s = 39 to 42 (5,076 sets without a deciding row, 85 of them known hard) and close the sets
that Phase 20 leaves undecided because its second solver timed out. The change from the Phase 20 instrument is one step:
a set closed with cores is not re-solved by glucose4; its core-closed formula is solved by CaDiCaL 3.1.0 with an LRAT proof
and the proof is checked by lrat-check, as in the pilot (ledger 634). The value is the statement: with S37 and S38 from
Phase 20, a complete S39 to S42 gives the full k = 6 statement around R's pattern. As a hit search the expected yield is
below one hit, although these strata give the six new products the most room (patterns exist in 16 to 35 % of Q3's sets
there, against 6.5 % at s = 37).

## Analysis

1. The pilot showed the certificate on s <= 40 only, and only for one undecided reason (second-solver time-out). The route
   does nothing for cegar TIME (42,000 s), CAP (5,000 residual or 20,000 patterns), the 4 h residual budget or ps_timeout.
   Q3's undecided share is about 14 % at s = 41 and 42; one undecided set loses its stratum's statement. So the known-hard
   sets go first, and the bulk of a stratum runs only while its statement is still reachable (Design critic B3, all four).
2. Certificate inside the shard or afterwards. Inside the shard, CaDiCaL and lrat-check would be grandchildren of the shard:
   r14x's live CPU and kill do not see them, they inherit the 32 GB address limit, disk admission would be spread over
   independent shards, and a shard would hold its slot through up to 24 h of solve. Afterwards (Readiness F0): the shard
   writes the set's row with its cores and residual patterns in full and the status "pending certificate"; one pool process,
   derived from cert20.py (its Step, tree CPU, kill, self-test, disk admission, digests), certifies pending rows from their
   own detail with no cegar rerun. Taken: afterwards.
3. Phase 20's block-start check counts our process-tree roots whose command lines name our run trees and a registered
   program. Shards keep the command line `r14c.py run` in a sibling copy (counted once each); the pool's CaDiCaL and
   lrat-check stay under /ephemeral/sarang/p20tools/bin (counted once per job). Phase 21 holds at most 32 roots until
   driver20.log's last line is "driver end" (a halted Phase 20 exits without that line and still counts as running).
   A dry test runs Phase 20's own count against live Phase 21 trees in every step.
4. Disk: proofs grew at 8 to 12 GB per hour of solve (1 GB per 298 to 440 s). The pilot's admission rule allows 6 jobs;
   dropping it risks /ephemeral, which Phase 20 also uses. One admission point (the pool) reserves a per-job proof limit,
   keeps total reservations within 3 TB and at least 1 TB free, and kills the newest solve below 0.75 TB free.
5. Costs. The concept's model (re-derived by three reviewers: 4,870 to 6,230 CPU-h without certifying the zero-pattern UNSAT
   sets) is dominated by the unknown cost of undecided sets. Projections are made from measured rows (Phase 20's E20_CAL
   rows at s = 39 to 42 and Phase 21's own first blocks), not from the rho/u/T model.
6. What a proof certifies: only the core-closed formula. Trusted outside it: the cnf_x encoding with lex symmetry breaking,
   the R17 certificates and core construction, the residual-pattern decisions, the orbit reduction, the DIMACS writer. The
   wording is registered; "fully certified" is not used.
7. Certifying the zero-pattern UNSAT sets (about 40 % more CPU) would not raise the k = 6 statement's weakest tier (strata
   27 to 38 rest on uncertified one-solver UNSAT answers). A small random audit certifies some of them and measures what
   certifying all strata later would cost. The catalyst's certify-first probe (solve cnf_x with LRAT before the pinned path)
   could certify everything at about the uncertified cost if the probe's ratio r is near 1; the audit measures r.
8. Existing closures. Decided ALL_REFUTED rows keep their cores and residual patterns in the row detail, so their formulas
   can be rebuilt and certified without a cegar rerun. Phase 17's 120 closures (flagged in the statements of T, S35, S36 and
   to be used in S37's) cost about 100 CPU-h (10 already certified in the pilot at 0.4 to 1.6 CPU-h each with the rerun).
   This is the cheapest improvement to statements already issued.

## Goals vs. Non-Goals

* **In-Scope Goals:**
  - A sibling copy campaign/phase21_cores of the Phase 17 instrument with registered lines in r14c.py: a set closed with
    cores is written "pending certificate" with its detail, cegar_s and the status it would have if its formula is UNSAT;
    a residual SOLVED pattern is a hit at once, as before.
  - A pool, cert21.py, that certifies pending rows (formula rebuilt from the row, clause digest equal to what second_solver
    would pass to its solver), keeps each DIMACS file, deletes proofs after the check and records their SHA-256 and size.
  - Blocks: threshold control; agreement controls through the certificate route; the 85 known-hard sets; S42; S41; S40 and
    S39 in blocks of at most about 500 sets; Phase 20's second-solver time-outs; the audit; Phase 17's closures.
  - One cap with a gate before each block and a registered rule for when a stratum's statement is out of reach.
* **Out-of-Scope Non-Goals:**
  - Certifying every zero-pattern UNSAT set; certifying strata 27 to 38; a new cegar that writes its own proof.
  - Sets that Phase 20 leaves undecided for reasons other than the second solver (they would recur at the same limits);
    S38 sets that Phase 20 does not run (cap or decision).
  - Proof streaming into the checker, binary LRAT, a formally verified checker (not piloted).

## Alternatives Weighed

* Certificate inside the shard (registered lines in child_xcore): rejected by the lead for grandchildren outside kill, CPU
  and memory accounting, spread disk admission and slots held through the solve (Readiness F0, F2, F3; Design critic M4).
* Extending cert20.py's loop into the whole driver with no r14x shard rows: rejected (Zoom out 1) because headers, resume,
  STOP, cap files, HIT files and the summarize readers would all need re-validation; the shards stay r14x's.
* A job-level pool for the shards (one-set shards started on demand): rejected by the lead as new scheduling code on the
  instrument side; blocks of bounded size with W fixed per block give the step from 32 to 96 within about a day.
* Certify every set (concept choice 1, about +40 % CPU): rejected (all four reviewers) for the tier argument above.
* Certify-first probe (catalyst 1): deferred; the audit measures its ratio.
* Descending versus ascending order: descending after the hard sets (risk first; the smallest strata fit 32 processes);
  ascending (Zoom out) would keep completed strata contiguous with S38 if the cap cuts, but S39 alone is not the goal.
* A second registration for the bulk: rejected (Design critic, Readiness) in favour of one registration with a gate.
* Pilot limits 24 h solve, 48 h check for every job: rejected; the check limit is out of scale (3.7 to 5.2 % of the solve)
  and a 24 h solve reaches the 300 GB proof kill at about the same time. Main pass with lower limits, tail pass with the
  pilot's solve limit.
* Spending the time elsewhere: rejected for now; stage one runs on 32 slots Phase 20 cannot use, and the gate decides the
  bulk on measured costs.

## Key Decisions & Staging for Next Steps

1. Registration: a delta to PREREG_phase20.md (instrument, sets machinery, statements and threshold rules by reference);
   registered here only what changes.
2. Order: E21_TC (4 sets at budget 138, one per stratum 39 to 42); E21_CTL (G20's ALL_REFUTED sets of s = 39 to 42 from
   manifest20 and V1's 4 decided sets; status equal to Q3's and to V1's, cores equal where a glucose4 closure exists); E21_H
   (85 known-hard sets, descending s; V1's 7 pilot sets among them, whose formula digests must equal the pilot's); E21_S42;
   E21_S41; then S40 and S39 in blocks of at most 500 sets; Phase 20's second-solver time-outs as each Phase 20 block ends;
   the audit and Phase 17's closures fill idle pool slots.
3. Processes: at most 32 roots (for example 24 shards and 8 pool jobs) until "driver end"; then shards and pool within 96.
4. Limits: cegar and residual limits as pinned; pool main pass solve 12 h CPU, check 3 h CPU, proof 100 GB; tail pass solve
   24 h, check 6 h, proof 300 GB, at most 4 at a time; DIMACS kept so a tail retry re-solves only.
5. Cap about 7,500 CPU-h over Phase 21 (amendment band 6,000 to 9,000, Phase 20's one-line rule); gate before each block:
   used + 1.2 x projection + reserve <= cap, reserve = shards x 16 h + pool jobs x 15 h; projections from measured means.
   After E21_H and E21_S42: a stratum with an undecided H set after the tail pass has no reachable statement; its bulk then
   runs only by a recorded decision (decision file, as Phase 20's s38_decision).
6. Faults: SAT on a pending formula is ERROR and halts (the model is checked against the DIMACS); a rejected proof is
   re-checked once, alerted and the set undecided; any rejection on a control, or two in all, halts. A Phase 20 halt or
   disagreement alert halts Phase 21 too (same cegar code).
7. Rehearsal before the pin (at most 80 CPU-h, rows not credited): re-solve two pilot formulas (proof SHA-256 equal to the
   pilot's, peak memory of CaDiCaL and lrat-check), one known-hard set of s = 41 and one of s = 42 through shard and pool,
   Phase 20's count against live Phase 21 trees, Phase 20's own checks after Phase 21's setup.
8. Statement wording in three tiers, registered: uncertified one-solver UNSAT answers (Q3, Phases 16, 20 bulk); glucose4
   closures (Phases 17, 20; flagged by class); Phase 21's closures, each with a checked LRAT proof of its core-closed formula,
   with the trusted base listed.
