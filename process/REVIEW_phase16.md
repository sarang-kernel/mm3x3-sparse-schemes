# Review record: Phase 16 options (concepts_brief.md)

Reviewers are named by neutral labels. Read-only reviews of the brief; replies in prose.

## Round 1 (22 November 2026, brief draft 1)

| reviewer | verdict | score | main findings |
|---|---|---|---|
| A | GO with C, amended | 6 | C must enumerate all SOLVED patterns; SOLVED-set cost can be bounded from the overlaps; C adds nothing at 137 once L5 ends (or move L5 to budget 138); read the per-set time distribution of Q3; no yield model (counting bound); A's rate untested at supports 142 and 143; missing option: k = 6 on R in a registered subfamily |
| B | GO with A at budget 138 | 5 | budget 138 dominates 137; C cost unquantified; rate extrapolation; counting bound makes high-support statements nearly vacuous; library patterns overlap (dedupe); D bounds little and Q3 is not summarised; k = 6 on orbit representatives; no programme-level futility rule; define 'keeps the supports' |
| C | GO with A after amendments | 5 | no hit model; C adds nothing towards 137; D redundant; A cost and redundancy across overlapping patterns; field scope; cap, statement rule, futility rule and schedule missing; missing option: k = 6 freeing heavy products of the lowest-support patterns |

Disposition: brief revised (draft 2, section 'Revision after council round 1'): budget 138 for any new k = 5 question; Q3's
per-set times by removed support added from its rows (8,478 sets); option E (R, k = 6, removed support >= 40) added and
recommended; D dropped as superseded; B deferred until counted; scope, stopping rule, schedule, de-duplication and the
overlap matrix listed as items to settle before registration.

## Round 2 (23 November 2026, brief draft 2)

| reviewer | verdict | score | main findings |
|---|---|---|---|
| A | GO E, strata from the highest removed support down | 7 | the s >= 39 increment was overstated (about 1,380 CPU-h, not 2,400); test removed support as a proxy on known cases; nested strata with a statement each; closure cost of NOT_EXHAUSTED sets and the Phase 14 instrument's rate unpiloted; near-miss identity as an alternative stratum; fold the revision into the body; freeze Q3's decided list |
| B | GO E, gated on a closure pilot | 7 | same arithmetic correction; register s >= 39 as a nested extension; means censored by NOT_EXHAUSTED; no hit model; check the orbit reduction on Q3's mirror pairs; re-cost full k = 6 with orbits (about 8,000 CPU-h); include Q3's decided sets as a check |
| C | GO E with amendments | 6.5 | same arithmetic correction; nested strata with caps; a complete negative covers 5.8 or 13.9 per cent of R's sextuples; stratifier not shown to locate hits; exclude Q3's decided sets but run an agreement sample and all of Q3's open sets |

Disposition (brief draft 3): strata 42, 41, 40, 39 in that order with a statement each; costs recomputed for the sets Q3
has not decided (about 2,430 CPU-h); orbit reduction checked against Q3 (8,967 of 8,967 sets are the lexicographically
smallest orbit member; no mirror pair decided twice, so the mirror-pair check the reviewers proposed is not available and
the representative check takes its place); a stratified agreement sample of 100 Q3-decided sets, run first, halting on
any disagreement; full k = 6 re-costed at about 8,000 CPU-h; the limits of a negative result stated. Not done: a hit model
(no hit exists to fit one) and the proxy test on known transitions (deferred to the pre-registration).

## Round 3 (23 November 2026, brief draft 4)

| reviewer | verdict | score | main findings |
|---|---|---|---|
| A | GO E-up after amendments | 7.5 | the proxy test supports only the cheap bottom strata; coverage per CPU-hour (about 4.4 times that of the top strata) justifies the rest; the 15 rows are not independent and the library favours light-product changes; run first a block of every sextuple that extends a known transition; commit to s <= 36 and make 37 conditional; update the body; freeze Q3's decided list |
| B | GO E-up | 7.5 | the test measured R's side of the transitions; order justified by cost per set; about five distinct signatures, confounded by the flip-built, capped library; start a stratum only if its projection fits; redraw the agreement sample from s <= 37 and add mirror images; a programme-level stopping rule |
| C | GO E-up with amendments | 7 | no s >= 38 sextuple contains a known transition; proxy confounded (n_eff about 5); s <= 36 committed, 37 a stretch; agreement sample over s <= 37, mirror images with identical verdicts, a positive control at k = 6; pin a hash of Q3's decided list; claim complete k = 6 on R only with no set undecided |

Disposition (brief draft 5): E-up adopted; rationale is coverage per CPU-hour, the proxy test is weak evidence (seven distinct
replaced sets up to the automorphism: {1, 2}, {6, 15}, {1, 9, 11}, {1, 2, 4}, {1, 2, 11, 13}, {1, 2, 6, 15}, {1, 2, 4, 6, 17};
upward neighbours only; flip-built library capped at 145); block T (every orbit representative of a sextuple containing one
of the seven replaced sets: 11,806 representatives, all with s <= 37, 2,098 decided by Q3, about 610 CPU-h for the rest) runs
first after the controls; strata 27 to 36 committed, 37 only if the projection from the measured rate fits the remaining cap;
agreement sample redrawn over s <= 37 with mirror images of Q3-decided sets (identical verdicts required); a positive control
at k = 6; Q3's decided list frozen and hashed at registration; a programme-level stopping rule; body updated.

## Pre-registration, round 1 (23 November 2026, PREREG_phase16.md draft 1 with driver, reports and tests)

| reviewer | verdict | score | blockers | main findings |
|---|---|---|---|---|
| A | CHANGES | 6.5, then 7 after the harness fix | P1-01 (harness), P1-02 (involution not checked on the tensor) | failed sums ending silently; T at its cap leaves strata uncompletable; no closure rule for undecided rows; agree passes with nothing compared; hits in G0 and PC treated as failures; weak PC; folder headers and Q3 not checked; no T statement; incomplete pin list; repeated alert files; 'exactly' and 'uncertified' missing; conflicts resolved silently; figures |
| B | CHANGES | 6, then 6.5 | P1-01 (harness), P1-02 (headers, pre-existing folders), P1-03 (G0 power) | failed CPU sum read as cap; cap double counted after a restart; T cap; project errors read as 'does not fit'; PC power; hit rule; snapshot timing and Q3 checks; alert repetition; pin list; T statement; vacuous programme rule; figures |
| C | CHANGES | 6, then 6.5 | P1-01 (harness, and the main body untested) | conflicts resolved toward refuted; header checks; G0 and PC power, symmetry check on R's coefficients, threshold control; hit rule and alerts; decimal cap and T gate; Q3 count and caveats in the statement; pin list; nits |

The harness defect (P15W for P16W) was fixed and t16_yield.sh rerun (YIELD16_OK) during the round. Disposition (draft 2):
exact check of R and of the image of R's coefficients under each automorphism in make_sets16.py; header checks against the
manifest and controls, manifest folder names, halt on E16_ folders before the first start, Q3 header and cleanliness in the
snapshot, credit only refuted rows without cap_reason; G0 needs 95 per cent compared, Q3-UNSAT against ALL_REFUTED counts as
a disagreement, 20 costly sets added; threshold control TC (R at budget 138) and one PC per replaced set; the hit rule in
every folder (halt in controls, go on in T, strata and X); numeric checks of every CPU sum and set count; per-question caps
exclude the question's own CPU; T at the cap halts; a projection gate before every stratum; closure pass X; conflicts make a
representative undecided; T statement; statement text; pin list enforced by pinned16.sha256; snapshot and set files at the
first start; programme rule restated; figures corrected; t16_dry.sh for the main body (DRY16_OK).

## Pre-registration, round 2 (23 November 2026, PREREG_phase16.md draft 2)

| reviewer | verdict | score | blockers | main findings |
|---|---|---|---|---|
| A | CHANGES | 8 | P2-01 (no test on real headers), P2-02 (controls at budget 138 untested) | Q3 ALL_REFUTED against UNSAT here is also a disagreement and patterns here may not exceed Q3's; projection biased by T's selection; project only the undecided sets of a part-run question; T cap and a gate for T; closure of T; TC from G0; G0 cap; snapshot-independent figures asserted; text |
| B | APPROVE, conditional on P2-01 and P2-02 | 8 | none beyond the two conditions | real-header smoke test; pilots of TC and PC at budget 138; cap_reason guard on new rows; HIT files at budget 138 expected; Q3 DONE before the snapshot; library pinned; PC loop from the manifest |
| C | CHANGES | 8 | P2-01, P2-02 | closure for T covering UNDECIDED, ERROR and missing sets; new-pattern alert before the control halts; HIT file blocks completeness; vanishing setting and encoding identical in Q3 and here; dry scenarios for a bad T, a non-numeric CPU sum and an error exit |

Pilots during the round (23 November, 03:19 to 03:40Z, three extra worker processes, approved): G0 smoke (two s = 28 sets,
UNSAT as in Q3), TC (s = 37 at budget 138, SOLVED on R's pattern, 902 CPU-s) and PC L012 (SOLVED on R's pattern); agree,
control and cleanq accepted the real headers. The pilot headers' code SHA-256 differs from controls.json only through the
file name of the pilot copy of r14c.py (reproduced). Disposition (draft 3): exact status agreement and the pattern bound in
agree; a row decides its set only without cap_reason, and such rows are replaced by later deciding rows (closure folders);
the snapshot waits for Q3's DONE and make_sets16.py refuses an earlier one; r14x.py identity between the trees checked;
manifest figures asserted; G0 cap 200; TC drawn from G0; PC loop over the manifest's seven controls, the new-pattern alert
before the halts; T with a projection gate (T-type means, undecided sets only), cap 1,200, a missing-set check (cleanq) and
the closure XT; X over the strata folders; HIT files make a budget-137 folder unclean; the library folder pinned; tests
rerun on the node: t16_yield.sh 12 checks (YIELD16_OK), t16_dry.sh 20 checks with D11 to D16 for the Q3 wait, missing sets
in T, a non-numeric CPU sum, an error exit, T's gate and the r14x identity (DRY16_OK), t16_synth.py 45 checks (SYNTH16_OK).

## Pre-registration, round 3 (23 November 2026, PREREG_phase16.md draft 3)

| reviewer | verdict | score | blockers | main findings |
|---|---|---|---|---|
| A | APPROVE, once P3-01 is fixed | 9 | none | P3-01 T unclean for reasons other than HIT files lets the strata run (halt; same rule after XT); P3-02 the pattern bound never tested on real ALL_REFUTED rows (pilot one); nits: XT missing from the alert list, P16_CONTROLS left set, UNDECIDED rows rarely closed by the closure passes, a false new-pattern alert on a control report error, Q3's header code SHA not compared, ratio weighted by G0's costliest sets |
| B | APPROVE | 9 | none | XT missing from the alert list; P16_CONTROLS not unset; T unclean through exit 2 lets the strata run; a set with no row makes a folder unclean so a closure cannot complete it; XT without its own cap; checks not repeated after the Q3 wait; text (G0 detection sentence, XT in docstrings, the two Q3 row counts, where the pilot folders are) |
| C | APPROVE | 8.5 | none | P3-01 ratio calibrated on G0's cost-selected sets; P3-02 agree never compared on real ALL_REFUTED rows; P3-03 XT without its own cap; P3-04 cleanq exit 2 accepted; nits: counts fall at Q3's cap and S37 may fit, no limit on the Q3 wait, Q3's header code SHA not compared |

Disposition (draft 4): cleanq exits 6 when a folder is clean except for HIT files; after T and after XT any other unclean
exit halts (XT at its own cap with unrun sets goes on, its sets going to X); a set with no row no longer makes a folder
unclean (it is undecided and a closure folder may decide it; cleanq still halts on missing sets in T); XT capped at 150
CPU-h and its undecided sets included in X; E16_XT in the alert list; P16_CONTROLS unset by the driver; the control
report's new-pattern check only on exits 0, 3 and 4; Q3's header code SHA-256 compared with r14x.code_sha() of the Phase 13
run tree (feadfa51..., equal on 23 November); the pin, controls and r14x checks repeated after the Q3 wait, with an alert
after 48 h; the projection ratio without G0's 20 costliest sets (manifest g0_costly) and with T's deciding rows against
the T-type means; a pilot of three Q3 ALL_REFUTED sets (s = 34 to 36) through agree; text as listed by the reviewers.

Found by the lead during the fixes (sent to the reviewers in round 4): the ALL_REFUTED pilot (04:07 to 05:01Z) agreed with
Q3 on all three sets (1, 5 and 1 patterns against Q3's 1, 34 and 1) and two UNSAT sets of s = 35 and 36 agreed as well;
the CPU ratio to Q3 is 1.0 to 1.3 for UNSAT sets and 3.1 to 5.5 for ALL_REFUTED sets (the second-solver re-solve of the
cores, limit 3,600 s). r14c.py turns a second-solver time-out into an UNDECIDED row with cores, which the draft-3 rule
"every row with cores re-solved UNSAT" would have counted as unclean, halting G0 or T; the rule now applies to UNSAT and
ALL_REFUTED rows only. G0's 95 per cent is counted outside its 20 costliest sets, which may end UNDECIDED at the cegar or
second-solver limits. The phase cap is raised from 3,000 to 3,600 CPU-h so that the committed strata 30 to 36 fit at the
expected ratios (about 2,650 CPU-h in all).

## Pre-registration, round 4 (23 November 2026, PREREG_phase16.md draft 4, a confirmation round)

| reviewer | verdict | score | blockers | main findings |
|---|---|---|---|---|
| A | APPROVE, once P4-01 is fixed | 9 | none | P4-01 G0's 95 per cent counted over the rows present, so a G0 ended at its cap passes on a partial sample; nits: the synthetic output without the digest of summarize16.py, the SAT libraries and env.sh not recorded, second-solver time-outs not reported, a grep on an absent log in D20, pin16.sh not in the ledger |
| B | APPROVE, on condition of P4-01 and a decision on P4-02 | 8.5 | none | P4-01 as A; P4-02 T's gate calibrated on G0's sets of mostly other strata (ratio about 1.7, gate about 1,070 to 1,280 against 1,200); P4-03 second-solver time-outs leave strata without a statement and their rate is not given; nits: X reruns XT's undecided rows at the same limits, pooled ratio, costs at Q3's means, three pilot folders, D20 |
| C | CHANGES (one small fix) | 8.5 | none | P4-01 as A; nits: 'S37 may then fit' contradicts the expectation, X reruns XT's undecided rows, the pooled ratio projects the strata about 20 per cent low, cleanq's missing-set exit before the cleanliness check, record who approved the larger cap |

Disposition (draft 5): agree's 95 per cent is taken over the sets of E16_G0.json outside the 20 costliest, a set without a
row counting as not compared (synthetic case added); projection ratios by group (T: G0's T-type sets and T's rows; a
stratum: G0's other sets and the strata's rows; pooled only for a group without data) and T's gate and cap raised to 1,500
CPU-h (the phase gate still applies); X takes XT's sets with no row or an ERROR or INTERRUPTED row only (leftover
NAME:unrun); cleanq reports an unclean folder (exit 2) before missing sets; the strata report counts undecided sets by
reason; the PREREG gives the pilot's post-cegar times (712, 1,224 and 2,548 s against the 3,600 s instrument limit), says
that a second-solver time-out leaves its stratum without a statement in this phase, removes 'S37 may then fit', marks the
costs at Q3's means and names the three pilot folders; t16_synth.py prints the digest of summarize16.py; the absent-log
greps of t16_dry.sh are silent; pin16.sh writes env16.txt (env.sh, the SAT library folder, the solvers' versions, its own
digest) for the ledger pin entry. The larger caps (phase 3,600, T 1,500 CPU-h) rest on the pilots' CPU ratios, not on
any outcome; they were set by the lead and noted by the reviewers (Reviewer C recorded the raise as a resource decision
needing the project owner's sign-off; see the confirmation below). Tests on the node with driver 4b0237db...: t16_synth.py 60 checks (SYNTH16_OK), t16_dry.sh 27 checks
(DRY16_OK), t16_yield.sh 12 checks (YIELD16_OK).

Confirmation (Reviewer C, on draft 5): APPROVE, 9. P4-01 resolved; the nits check out. Two should-level items without code
change: the cap raise is a resource decision to be confirmed by the project owner (the worker bound limits concurrency, not
CPU-hours), and the PREREG should state plainly that T and the strata 35 and 36 may not complete because of the
second-solver limit. Disposition: the expectation and its consequence for the programme rule are stated in Section 5; the
project owner's confirmation of the CPU budget is recorded below and in the ledger pin entry.

Project owner (23 November 2026, asked about the CPU budget of 3,600 CPU-h and the pin): left the decision to the lead.
The lead chose 3,600 CPU-h (64 of at most 96 worker processes at nice 19; expected use about 2,650 CPU-h) and the pin.

