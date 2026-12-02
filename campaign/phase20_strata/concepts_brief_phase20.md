# Phase 20: finishing the k = 6 rebuild of R, strata 37 to 42

* **Author:** mm3x3 project (the lead)
* **Date:** 2026-12-01

## Overview

The k = 6 rebuild of R keeps the supports of 17 of R's 23 products and asks a SAT instrument whether the other six can be
replaced so that the scheme has rank at most 23 and support at most 137. Up to R's symmetry there are 50,601 freed
sextuples, grouped by s, the sum of R's supports of the six freed products. Block T and the strata 27 to 36 are complete
with no hit (Phases 13, 16 and 17). The strata 37 to 42 hold 21,501 representatives, of which 14,964 have no row. Phase 20
runs as many of them as can be decided with evidence of the kind the earlier statements rest on, and prepares the
registered route for the rest. A hit (a valid scheme of support at most 137) is the goal of the campaign; a complete
stratum gives a statement in Phase 16's form.

## Analysis

Four reviewers (Zoom out, Inventive catalyst, Design critic, Implementation readiness) read the concept note and the
Phase 16 and 17 records. Their findings agree on the points below; figures marked provisional are their arithmetic on
recorded numbers, to be replaced by measurements from the node.

1. **The high strata will probably not complete with the present instrument.** The only data at s = 39 to 42 is V1 of
   Phase 17: of 11 hard sets that had timed out at Phase 16's limits, 4 closed at the raised limits (12 h) and 7 stopped at
   the 43,200 s second-solver limit, at 12.5 CPU-h per set. Phase 13's instrument had decided the same 11 sets in 0.6 to
   2.5 CPU-h, so the bottleneck is the independent re-solve of the core-closed formula by glucose4, not the search.
   Time-out rates rose from 0.05 % (S35) to 0.75 % (S36) in the strata and from 0.7 % to 9.6 % over s = 35 to 37 in block T;
   the ALL_REFUTED share of decided rows, the population that meets the re-solve, rises from about 4 % at S36 to 16 to
   40 % at S39 to S42. One undecided set leaves its stratum without a statement.
2. **Three passes waste work.** Running at Phase 16's limits, then a closure pass at pattern cap 5,000, then a raised-limit
   rerun restarts each hard set from zero twice. Phase 17's registration notes that a raised limit changes nothing for a
   set that never reaches the old one. One pass with the raised-limit copy (Phase 17's constants, pattern cap 5,000,
   code SHA-256 d173a4bf...) replaces all three; the cost is a per-set ceiling of about 28 h and costlier interruptions.
3. **The cost model must be built from data on the node.** A single growth factor compounded six times is too uncertain
   (1.3^6 = 4.8 against 1.8^6 = 34). Phase 16's own rule (Q3's mean per stratum times the measured ratio) gives about
   6,700 CPU-h for one pass (provisional), and a two-class model (UNSAT and ALL_REFUTED separately) 7,700 to 10,900; the
   time-out tail can add as much again or be unbounded at s >= 39. Per stratum and status, Q3's final rows give the
   means, tails, ALL_REFUTED shares and pattern counts at no compute cost.
4. **The high strata lack validation.** G0 (agreement with Q3) covered strata 28 to 37 and TC (threshold control) 30 to
   37. Nothing checks the instrument at s = 38 to 42 except V1's 4 decided sets.
5. **The registered route for undecided sets is a proof certificate of the core-closed formula** (PREREG_phase17
   Section 6, ledger 627). The concept note departed from it without saying so. A certificate also removes the glucose4
   bottleneck: a fast proof-producing solver writes a DRAT or LRAT proof of the core-closed formula and an independent
   checker verifies it. The project has run LRAT certification at scale before (reverification/rebuild_lrat: 10,597 instances
   certified, 414 CPU-h, 304 GB of proofs).
6. **Hits do not cluster.** k = 5 on R is complete and negative, so a hit lies in exactly one orbit representative.
   Order changes only what is covered if the run stops early, not the chance of a hit in a completed run. The argument
   that high s has "more slack" is wrong: the new six products must total at most s - 1 in every stratum. The known
   transitions replace sets of products of support 4 to 6, which point to low s, and T already covers them.
7. **Operational points.** The Phase 16 driver counts only its own solver processes, so the 96-process bound is not
   enforced across phases; its automatic yield writes a STOP that discards sets in progress. W is fixed for a block's
   life and shards take sets by position, so small blocks leave workers idle. Memory has been measured only at s = 36
   (0.485 GiB peak); 64 shards times the 32 GB address limit exceeds the node's memory. Phase 16's seed rule 170 + s
   collides with X (208) and XT (209) at S38 and S39. check_cores17.sh admits only E17_ folders, and manifest17 pins the
   E16 shard digests, so Phase 20 needs its own copy and folders.
8. **Statement wording.** Statements keep Phase 16's form: "over F" with F the field class of the ALL_REFUTED rows used,
   "keeps exactly the supports of the 17 products of R outside any freed sextuple ...", rank at most 23 with freed products
   allowed to vanish, uncertified UNSAT answers of one solver where that applies, and the flags of unchecked classes.

## Goals vs. Non-Goals

* **In-Scope Goals:**
  1. A calibration slice, run first: all 80 sets of S42, a seeded sample of 40 sets from each of S38 to S41, an agreement
     sample G20 (credited Q3 representatives of s = 38 to 42, including ALL_REFUTED ones, compared by G0's rule) and a
     threshold control TC20 (one set per stratum 38 to 42 at budget 138, which must be SOLVED on R's pattern). Rows of the
     slice's unrun sets are credited to their strata.
  2. S37 and S38 in full, one pass each with a fresh copy of the raised-limit instrument (folders E20_*), in ascending s,
     with per-block gates (used + 1.2 x projection + one wave <= cap) computed from measured rows.
  3. S39 to S41 (their remaining sets) only if the calibration slice projects that the stratum can complete within the
     cap; the gate rule and threshold are registered in advance.
  4. An unscored feasibility pilot of the certificate route: dump the core-closed formula of V1's 7 undecided sets and of
     about 10 sets with known closures, solve with a proof-producing solver (CaDiCaL or kissat from the satlib
     environment), check the proof with an independent checker, and record solve time, check time and proof size against
     43,200 s. It decides whether Phase 21 registers the certificate route for the residue and the high strata.
  5. A class check V20 that can pass: credited Q3 ALL_REFUTED representatives of s = 37 to 42 chosen by a fixed rule, run
     with the Phase 20 instrument; membership in the second-solver and cegar classes is assigned from the recorded times
     against the old limits by a rule pinned before the run; a class counts as checked when at least 5 members agree with
     Q3. This is a new Phase 20 statement; Phase 17's programme rule stays "not met" as issued.
  6. A rehearsal before the pin: peak memory of both solver children on the 3 to 5 costliest S42 sets and on one
     cegar-class V1 set; W chosen by Phase 17's rule (W x 1.5 x peak <= a quarter of node memory), W <= 64, leaving at
     least 32 process slots for other work.
  7. summarize20.py reads E16, E17, C2_Q3 and E20 rows each with its own rules; its regression without E20 rows reproduces
     the Phase 17 report field by field; any E20 row for a set already decided elsewhere is a conflict.
* **Out-of-Scope Non-Goals:**
  1. Rerunning V1's three undecided second-solver sets at limits above 12 h (a third instrument variant for three sets).
  2. Changing Phase 16 or Phase 17 records, folders or statements.
  3. A scored certificate-route instrument (Phase 21, after the pilot).
  4. Rebuilds around other schemes and split moves for Theorem 19 (possible uses of idle slots, separately registered).

## Alternatives Weighed

1. Three passes (Phase 16 limits, closure at cap 5,000, raised-limit rerun): rejected by the lead after review; it runs
   each hard set up to three times and mixes two code SHA-256s in one stratum.
2. Pure descending order (S42 first because of "more slack"): rejected; the slack is the same in every stratum, the top
   strata hold 4.3 % of the sets and the highest risk of time-outs. Their measurement value is kept in the calibration slice.
3. One phase cap of 10,000 CPU-h with no decidability gate: rejected; projected totals with the tail range from about
   7,000 to over 25,000 CPU-h, and a block cut by its cap gives no statement.
4. Deciding the residue with Phase 13's instrument (no second-solver re-solve): weighed, not adopted as the primary
   route; it is cheap and its evidence class is already credited (3,409 representatives of T rest on it), but the weaker
   check would land exactly on the sets where the stronger one failed. Kept as a fallback to be argued in Phase 21 if the
   certificate pilot fails.
5. Replacing glucose4 by a faster second solver without proofs: weighed; superseded by the certificate pilot, which gives
   speed and a checkable proof in one change.
6. Rerunning V1's three sets at higher limits to meet Phase 17's rule (open choice 3 of the note): rejected; it needs a
   new instrument variant, checks one class only, and Phase 17's rule was evaluated and recorded at its end.

## Key Decisions & Staging for Next Steps

1. Phase 20 = calibration slice, S37, S38 (committed), S39 to S41 (gated), certificate pilot (unscored), V20, rehearsal.
   Residual undecided sets go to the registered certificate route (Phase 21), not to a cap increase.
2. Instrument: a fresh copy phase20_cores of the Phase 17 raised-limit copy, byte-identical, code SHA-256 checked equal to
   d173a4bf...; folders E20_*; pattern cap 5,000; no automatic yield; a process count over all our compute processes.
3. Cap: one phase cap approved once, sized from the node data (Q3 rows per stratum and status) before drafting the
   registration; per-block gates with a one-wave margin; registered amendment band as in Phase 17.
4. Seeds from a fresh range (220 upward), recorded in the manifest.
5. Failure rules registered in advance: a G20 or V20 disagreement, a second-solver disagreement or a SAT answer on a
   core-closed formula stops Phase 20, uses no Phase 20 row and opens a ledger review entry on the issued statements;
   issued records stay as they are.
6. Data to compute on the node before drafting: per stratum 37 to 42 and status, Q3's mean and 95th-percentile CPU,
   ALL_REFUTED share, pattern counts and capped rows; the number of sets with only time-out rows (C2_Q3); the C2_Q3 and
   E16/E17 rows at s >= 37; the Phase 16 CPU spent on the 120 sets Phase 17 reran.
