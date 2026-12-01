# Council ledger: Phase 12 plan

Members: Reviewer A, Reviewer B, Reviewer C (read only, independent, score out of 10). Subject: the Phase 12
plan (PREREG_phase12.md) with the controls, code review ledgers and W3 results available on 15 November 2026.

## Round 1 (15 November 2026)

| Delegate | Round 1 |
| --- | --- |
| Reviewer A | 6/10 |
| Reviewer B | 6/10 |
| Reviewer C | 7/10 |

All three worked from the 3-minute G00 controls and the code (G01 was not yet retrieved), so their quantitative claims
about walk behaviour are provisional. Findings shared by at least two members, and the lead's disposition:

| finding | members | disposition |
|---|---|---|
| three named strict starts lie above every cap (bilr_zfzt 201, bilr_addtlone 186, bilr_addtltwo 186), 11.5% of walks immobile | all | ADOPTED: weight 0 in starts_strict_v2.npz and starts_strict_f2_v2.npz for G04 and Block 2 |
| plus probability 0.002 keeps 88% (strict) and 99.4% (R) of walks at rank 24 | all | ADOPTED: G03 uses 0.0005; Block 2 opens with a one-factor plus ladder |
| G01 and G02 differ in three factors; no variance estimate | all | ACCEPTED for G02 (already running); G04 now differs from G01 only in the field and the start weights; Block 2 uses one-factor contrasts in short units |
| W2 lifts only the exact mod-p pattern (no residue-guided or Hensel step), so a true candidate could end undecided | Reviewer A, Reviewer B | ADOPTED: a residue-guided fallback for candidates that are undecided, timed out or in error on the exact pattern and for rank <= 22 candidates (and, as a cross-check, on every rank <= 22 pattern whatever the exact answer; on an infeasible pattern it can only fail), with a control on R and one 139 state |
| R track: the 20,000-step scramble returns walks to R's basin; new 138 patterns are seen only in first-best and final states | all | ADOPTED: G03 runs as short restarts with new seeds and scrambles and stepped caps, with a census of every restart's checkpoint |
| outputs have no time axis, so walk length versus restarts cannot be decided | Reviewer C, Reviewer B | ADOPTED: the driver writes progress.jsonl at every 10-minute checkpoint (one review round, controls rerun) |
| checkpoints are not copied back | all | ADOPTED: each run's ckpt.npz is copied to the persistent folder and harvested |
| cap 145 BFS bounded by time but not memory | all | ACCEPTED for G02 (host had 1,695 GB available, the BFS at most about 104 GB); no BFS in G03 and G04 |
| F2 can add little (rank 23 over F2 by Tomar; the 138 family has 2-power denominators) | all | ADOPTED: G04 kept as the single F2 pilot, shortened to 6 h; F2 dropped from Block 2 unless G04 yields a verified scheme off the known patterns |
| reporting: 262,077 versus 260,353 walks at 138; "walks reaching rank 23" is "walks that moved at rank 23"; only the 200 lowest bests are checked exactly; depth should be stated with acceptance and no-partner fractions; TIMEOUT is not UNSAT; supports are mod p | all | ADOPTED in PREREG and the report |
| pin the pre-registration by hash in the ledger before each scored run | Reviewer C, Reviewer B | ADOPTED from G03 on; the version in force for G01 and G02 is recorded by its git commits |
| candidates from a control_failed run should still go to W2 | Reviewer A | ADOPTED |

## Round 2 (15 November 2026)

| Delegate | Round 1 | Round 2 |
| --- | --- | --- |
| Reviewer A | 6/10 | 7/10 |
| Reviewer B | 6/10 | 7/10 |
| Reviewer C | 7/10 | 8/10 |

Again no member executed code against the GPU runs; Reviewer B reran the Hensel fallback (18 R states mod 3, 30 strict starts
mod 2, all lifted). Dispositions:

| finding | members | disposition |
|---|---|---|
| Block 2 has no decision statistic, replicate rule or stopping rule | all | ADOPTED: PREREG 'Block 2 decision rules' (statistic: distinct off-known canonical patterns at <= 140 per busy hour; at least three seeds; better only outside the noise band; ladder <= 12 busy h; futility rule) |
| the scramble runs without plus moves and cannot leave R's rank-23 component; G03 varies only the cap | Reviewer B (and Reviewer C on the untested scramble) | ADOPTED: G03 crosses three caps with three plus probabilities (0.002, 0.0005, 0.0001), about three seeds per cell; scramble back to 20,000 steps |
| census at 138 gives no diversity data; off-known states lack coefficients | Reviewer A, Reviewer C | ADOPTED: census at <= 141; off_known_states.jsonl with V for W2 |
| new support 138 patterns are visible only in first-best and final states | Reviewer A, Reviewer B | ADOPTED: attempts 0 to 2 record 138 (one row per walk per 3e6 steps) with rec_census; the limit is stated in the report |
| no outcome class for a verified mod-p scheme that does not lift | Reviewer C | ADOPTED: hit137_modp, hit_rank22_modp |
| fallback narrow and without a wall limit | Reviewer A, Reviewer B, Reviewer C | ADOPTED: child process with timeout; up to six states per pattern; free values varied within residue classes; for rank <= 22 a try with every coordinate free; p = 2 control (8 of 8 lifted, Laderman, Smirnov 139, six HKS) |
| G04 is not a one-factor contrast with G01; record flood risk; no control gate | all | ADOPTED: G04 read on its own; record gap 20,000; F2 schoolbook control gate |
| G04 plus probability should follow a pre-registered rule (0.0005 if G02 beats G01) | Reviewer C | DECLINED: G02 has no progress log, so no matched-budget comparison exists; two members accept 0.002 for an F2 pilot read on its own, and G03 now tests plus probability directly |
| rank < 23 over F2 called an engine fault without citation | Reviewer A, Reviewer C | ADOPTED: Tomar (arXiv 2610.11823) cited; such a record is re-verified and reported either way |
| PREREG carries superseded rows; hash pin not covering the scripts | Reviewer C, Reviewer B | ADOPTED: rows marked superseded, totals corrected, the PREREG and the job script are hashed at the top of each job and appended to the ledger |
| G03 should stop on rc 2; hits should be visible at once | Reviewer A, Reviewer C | ADOPTED: loop breaks on rc 2; a banner after any unit that recorded rank <= 22 or support <= 137 |
| F2 start supports not checked against cap 155 | Reviewer C | CHECKED: F2 supports equal F3 supports for all 17,389 starts (entries -1, 0, 1) |
| UNSAT answers of the six-product sweep carry no certificate (wording) | Reviewer A | ADOPTED |
| exclude immobile walks from G01/G02 denominators | Reviewer A, Reviewer B | ADOPTED: census category 'immobile'; G01 and G02 recensused with it (corrected in round 3: G01 recensused; G02 is recensused in the G03 job) |

## Round 3 (15 November 2026)

| Delegate | Round 1 | Round 2 | Round 3 |
| --- | --- | --- | --- |
| Reviewer A | 6/10 | 7/10 | 8/10 |
| Reviewer B | 6/10 | 7/10 | 8/10 |
| Reviewer C | 7/10 | 8/10 | 8/10 |

No member could execute code (the sandbox did not start); figures in the findings are hand estimates. Two claims were
checked by the lead before disposition: all four 139 seeds canonicalise to K139 and all 18 R-family starts to R138
(known_keys.json is complete); all 17,389 starts of starts_strict_f2_v2.npz are valid mod 2 and all of starts_strict_v2.npz
mod 3. Dispositions (the PREREG section 'Amendments after council round 3' holds the binding text):

| finding | members | disposition |
|---|---|---|
| Block 2 not mechanical: unit length, ladder grid, cap values, reference, default when nothing separates, short cells | all | ADOPTED: units of exactly 3.0e7 steps per walk (new driver option --max-steps, about 48 busy minutes), 262,144 walks, v2 starts; rung 1 = plus 0.002 / 0.0005 / 0.0001 at cap 155/160, rung 2 = cap 150/155 and 165/170 at the rung-1 choice, 3 seeds each (15 units, about 12 busy h); reference = plus 0.002 at cap 155/160, carried forward when nothing separates; a configuration that reached 138 or gave a candidate is chosen; cells or configurations with fewer than three seeds are not ranked; chance rate of the separation rule stated |
| statistic confounded with plus probability through final states; not monotone; lumps support levels | all | ADOPTED: lexicographic best-state statistic on non-seed mobile walks (candidates; N138; N139 off-known patterns at <= 139; D139 non-seed starts reaching 139; N140); final-state counts, the 141 count and rank shares descriptive only |
| futility clause on the <= 140 count is easy to escape; scope unstated; no interim stop; confirmation unit | all | ADOPTED: futility = no strict 138, no candidate, no off-known pattern at <= 139 among best states in the ladder; it stops the long strict run and the R-track hours, no confirmation unit; interim check after every 36 units of the long run; reserve survives only for candidates and off-known patterns at <= 139 |
| 30 R-track hours unconditional | Reviewer A, Reviewer B, Reviewer C | ADOPTED: spent only if G03 shows an off-R canonical pattern at <= 138 in at least two seeds of one cell, or any candidate |
| G04 record flood at gap 20,000 | Reviewer A, Reviewer B | ADOPTED: --rec-gap 20,000,000; coverage at <= 138 over F2 rests on first-best states |
| G04 plus probability 0.002 declined on a premise that does not bear on it | Reviewer C | ADOPTED: 0.0005 (the G02 value); report states that it was not calibrated on F2 |
| G04 tail over-subscribed | Reviewer C | ADOPTED: 330 minutes |
| F2 has no support baseline; W2 on G04 unbounded in total | Reviewer B | ADOPTED: F2 states at 138 reported descriptively unless they lift; W2 on G04 limited to 50 patterns |
| Hensel digits fixed at 48 for p = 2 | Reviewer C | ADOPTED: N = 80 for p = 2 (control: 8 of 8 F2 starts lift at N = 80, at most 6 s each); 'rational reconstruction failed' reported as precision-limited |
| W2 on off-known 139 patterns (no outcome class); R-adjacent 139 flood; G03 one run or 32; best.jsonl not an input; modp results rest on the engine's check | Reviewer A, Reviewer B | ADOPTED: W2 takes candidates and off-known patterns at <= 138 from records, best.jsonl and the census, plus at most 10 off-known 139 patterns as a lift control; one G03 job is one run; hit*_modp states re-verified with audit/verify_modp.py (independent of the engine). DECLINED: deduplication by canonical key (with the narrowed input the raw-pattern count is small) |
| census output unbounded at <= 141 | Reviewer C | ADOPTED: coefficients only for off-known states at <= 139, at most 5,000 lines per census with the number dropped recorded |
| census after checkpoint move; censuses unthrottled | Reviewer C | ADOPTED: checkpoint moved to the persistent folder first, census reads it there; censuses run one at a time |
| hit visible only at job end | Reviewer C | ADOPTED: marker file HIT_uNN (G03) or HIT_G04 in the persistent folder ('hits' is the six-product worker's folder and stays in the listing) |
| 138 sampling only in the 0.002 cells | Reviewer A (Reviewer C: cut the 0.002 level) | ADOPTED: sampling in attempts 0, 4 and 8 (each cap and each plus probability once). DECLINED: cutting the 0.002 level from G03 (it is the reference level; the 3-minute G00 control is not a matched measure) |
| G02 not recensused with the current census | Reviewer A, Reviewer B | ADOPTED: G01 and G02 checkpoints recensused (<= 141, starts_strict.npz, P 3) in the background of G03; ledger row corrected |
| scramble resets BEST_S | Reviewer A, Reviewer B | ADOPTED: summary.json records the lowest best support of the scramble and hitcheck tests it; the limit is stated in the report |
| six-product sweep beyond Block 1 | Reviewer A | ADOPTED: stops at the end of Block 1; reported as a uniform partial sample |
| validity of F2 starts mod 2 | Reviewer A | CHECKED: all 17,389 valid |
| 139 seeds may not canonicalise to K139 | Reviewer C | CHECKED: all four equal K139 |
| drop the cap rung if G02 shows nothing relative to G01 | Reviewer B | DECLINED: G01 and G02 differ in two factors, so the comparison does not isolate the cap |
| cut G04 | Reviewer B (Reviewer C: keep) | DECLINED: kept with the larger gap, lower plus probability and descriptive F2 reporting |

## Round 4 (16 to 17 November 2026): interpretation of the Block 2 rules after rung 1

| Delegate | Round 1 | Round 2 | Round 3 | Round 4 |
| --- | --- | --- | --- | --- |
| Reviewer A | 6/10 | 7/10 | 8/10 | 8/10 |
| Reviewer B | 6/10 | 7/10 | 8/10 | 7/10 |
| Reviewer C | 7/10 | 8/10 | 8/10 | 8/10 |

The brief (sent 16 November 21:15Z, before rung 2 ran) gave the rung-1 table and the lead's literal reading of the futility
rule. The members read the files; Reviewer B and Reviewer C rechecked the rung-1 comparisons. The lead read the rung-2 statistics at
03:10Z on 17 November, before collecting the answers; the reading adopted below is the one written in the brief.

| finding | members | disposition |
|---|---|---|
| rung 1: applying the rule mechanically was right although the reference ranked below both alternatives at D139; no sensitivity units | all | ADOPTED: choice kept; the report gives the pairwise outcomes, the deciding level and margins (2 and 23 starts of about 1,700), the chance rate of the rule, D139 per busy hour as a description, each unit's final rank-23 fraction and plus-move counter, and names the dominated default as a defect of the choice rule |
| the futility rule is ambiguous about Block 1 events; fix the reading clause by clause | all | ADOPTED: PREREG 'Futility reading and long run'. Clauses 1 and 3 (strict 138; off-known pattern at <= 139 among first-best states) refer to strict Block 2 units; clause 2 (a candidate on any track) covers every track with the definition of 'What counts'. G02's strict states at support 138 are candidates, so futility is not met. Reviewer B and Reviewer C read the text this way; Reviewer A reads the registration sentence of 16 November as excluding G02 and would stop Block 2 (dissent recorded) |
| the long run must be bounded and mechanical (script mode, seeds, which units count, interim check, event inside a block, W2 scope, retention, units not hours) | all | ADOPTED: one block of 36 units, registered in the same PREREG section; no further block without a candidate other than known138 or an off-known pattern at <= 139, and a council round |
| G03 shows one off-known canonical pattern at support 139 in every restart; identify it; G03 and G04 enter only the candidate clause | Reviewer A, Reviewer B | ADOPTED: scope stated in the PREREG section; the pattern goes to W2 as the registered lift control and is described in the report |
| the only strict 138 came from G02's configuration (T 0.5 to 3.0, earlier start weights), which the ladder and the long run do not test | all | ADOPTED as a disclosure; the design is not changed; the T range is named as the first factor for any later ladder |
| hour figures are stale (34 busy minutes per unit measured on an unshared GPU, not 48) | Reviewer A, Reviewer C | ADOPTED: units bind, not hours; 36 units are about 20 busy hours on an unshared GPU |
| RESULT_phase12.md is stale (G03 and G04 rows, no Block 2 section, numbering) | all | ADOPTED: regenerated before the final report |
| cuts: sensitivity units, any rerun of G02's configuration, a partial sixth block, configuration comparisons from long-run units, W2 lift controls for long-run 139 patterns, reserve hours for known138 | all | ADOPTED |

## Round 5 (17 November 2026): the write-up (RESULT_phase12.md and the Phase 12 parts of paper version 1.3, draft)

| Delegate | Round 1 | Round 2 | Round 3 | Round 4 | Round 5 |
| --- | --- | --- | --- | --- | --- |
| Reviewer A | 6/10 | 7/10 | 8/10 | 8/10 | 6/10 |
| Reviewer B | 6/10 | 7/10 | 8/10 | 7/10 | 6/10 |
| Reviewer C | 7/10 | 8/10 | 8/10 | 8/10 | 7/10 |

Rounds 1 to 4 scored the plan and the Block 2 decisions; round 5 scores the write-up as it stood at commit e6451466. The
members read the report, an excerpt of the paper (the 13 statements then added outside Section 16, and Section 16), the
registration and this ledger, and searched the full paper; each declared that the paper was searched and not read end to end
and that result files were spot-checked. All three: do not release as built; fix the wording; release as a dated draft
without waiting for the long run. 51 findings (17 major) and 62 proposed rewordings of stale statements, many of them shared.

| finding | members | disposition |
|---|---|---|
| 'checks ... every best state' is false: the driver checks the lowest best states up to nbest (200 in G00 to G02, 2,000 from G03 on), and G02 ran no end-of-run check; this reverses a round 1 correction | all | ADOPTED: Section 1 of the report |
| 'answered every instance' with 5 TIMEOUT contradicts the convention that a time-out is undecided; modulus, strata sizes, controls (the solver control timed out), cross-check counts and the open instances are missing | all | ADOPTED: Section 2.3 rewritten ('run', 7,214 UNSAT without certificate, 5 undecided, none unreached; strata 1,308 / 7,832 / 7,219 of 16,359; controls as they were; 1,212 and 116; the five open sets); the wording of ledger entry 559 is corrected by an appended entry |
| G02's 138 is over-scoped: the 138 had been reached before without starting from R (inherited walks with Smirnov's core planted); the two 'classes' are one scheme modulo 3 and the split is made by the lift; it happened in one walk of one run whose end-of-run checks did not run | Reviewer B, Reviewer A, Reviewer C | ADOPTED: Section 2.1 rewritten (scope, classes of R and A assigned by fingerprint and one scheme modulo 3, rate by start weight, what the stop means); the paper states the route as new, not the reach |
| the start of that walk is one of the 318 starts of the Phase 6 basin census and one of the two four-product-rigid 142s; the census and certificates are statements about their move sets and the write-up does not say so | Reviewer A, Reviewer B | ADOPTED: Sections 2.1 and 7 of the report; paper Sections 11.5.2, 11.9, 12.4.4, 18.1, 18.2 and 18.4 |
| no limits-and-deviations section: operational amendment (duty 0.9, GPU by free memory, G03 depth outside the approval's condition), G02 without summary, start files v1 and v2, driver change, shared GPUs on rung 2, futility timing, census scope, GPU hours against the budget | all | ADOPTED: Section 5 'Limits and deviations' |
| the configurations of G01, G02 and G04 are not in the report; G02's differs from the long-run configuration in plus probability, T range and start weights | Reviewer A, Reviewer B | ADOPTED: configuration columns in the Block 1 table; the long-run paragraph states what a null would and would not bound |
| hardware, duty and busy time are undefined; registered reporting items missing (accepted and no-partner shares, split by start category, the relabelled control column with 260,353) | Reviewer C, Reviewer B, Reviewer A | ADOPTED: Section 1 (hardware, starts, controls), Block 1 and Block 2 tables, table by start category |
| GPU hours: the brief said about 38 of 200; the summaries give 29.0 busy hours plus at most 5.4 for G02 | Reviewer B | ADOPTED: the lead's figure was wrong; Section 5 gives 29.0 recorded plus at most 5.4, at most 34.4 |
| the plus-move paragraph states a mechanism from an end-of-unit snapshot; the engine rule gives only a lower bound on the steps at rank 23 | Reviewer C, Reviewer A | ADOPTED: recast as the bound (plus moves divided by p) with the snapshot named as a snapshot; no mechanism claimed |
| rung paragraphs: margins, chance rate over the ladder, D139 per busy hour not comparable across rungs, D139 a proxy; cap 165/170 has the highest D139 and the lowest final rank-23 share | Reviewer A, Reviewer B, Reviewer C | ADOPTED |
| futility paragraph: basis of the dissent, when the reading was fixed, the reviewers advise and do not vote | Reviewer A, Reviewer B | ADOPTED |
| the cap-145 closure is stated without its grid (denominator 8, numerators at most 64), its rejection counts and its control (cap 144 reproduced) | all | ADOPTED: Section 2.4; 'on the same grid' in the paper |
| 'lifts to class A' is stronger than equal fingerprints; censuses see first-best and final states only | Reviewer A, Reviewer B, Reviewer C | ADOPTED: Sections 4, 5 and 7 |
| Section 16 uses undefined shorthand (levels, caps as pairs, first-best, known138, host name) | Reviewer B, Reviewer C, Reviewer A | ADOPTED: definitions at the head of Block 2 and in Section 1; the host name is not used |
| the tables of Section 16 are not numbered as in Sections 5 to 15 | Reviewer B | NOT ADOPTED: each table is introduced by a sentence that says what it shows; numbering is left for the release edit |
| abstract, title block, Sections 1.1, 1.4, 1.5, 4, 9.7, 11.4.3, 11.5.2, 11.9, 12.4, 13.5, 15.10, 17, 18.1 to 18.8, 19 and 20.4 hold statements that Phase 12 dates or contradicts (one desktop, no GPU, cap 145 open, 139 at best, counts of phases, version line, dates 13 against 14 November) | all | ADOPTED: 54 exact-match statements in paper/build_paper_v9.py (logged in build_log.json); the optional note in Section 9.3 is not added |
| the 17.11 paragraph is thin and under a heading that excludes Phase 12 | all | ADOPTED: heading 'Failures in Phases 9 to 12'; paragraph by the kinds of failure used there |
| the long run: say why it has not run, what it is, what a null would mean, and that the phase is incomplete where a reader meets the result first | all | ADOPTED: title block, abstract, Sections 1.5, 16.3, 16.5, 16.7, 17.11, 18.3 and 18.8 |

## Round 6 (17 November 2026): the revised write-up (commit 7902627d)

| Delegate | Round 1 | Round 2 | Round 3 | Round 4 | Round 5 | Round 6 |
| --- | --- | --- | --- | --- | --- | --- |
| Reviewer A | 6/10 | 7/10 | 8/10 | 8/10 | 6/10 | 8/10 |
| Reviewer B | 6/10 | 7/10 | 8/10 | 7/10 | 6/10 | 8/10 |
| Reviewer C | 7/10 | 8/10 | 8/10 | 8/10 | 7/10 | 9/10 |

The three round 5 members were resumed and re-reviewed the revised report, the 54 statements then in the paper build and the
full paper against their own round 5 findings. Round 5 findings counted as resolved: 17 of 18 (Reviewer A), 15 of 17 (Reviewer B),
16 of 16 (Reviewer C); the rest partly resolved, none unresolved, no disposition judged wrong. All three: no major finding; fit for
release as version 1.3 (draft), dated, without the long run, after the minor edits below; no further round needed for them. Each
again declared that the paper was searched and not read end to end and that result files were spot-checked. Reviewer B and
Reviewer A each ran one read-only computation on the 257 G02 records; the lead reproduced it (audit/g02_vs_R.py) before printing it.

| finding (all minor) | members | disposition |
|---|---|---|
| 'the raw support pattern of R' is inexact (equal only up to the census permutations); 'the walk reached one scheme modulo 3' was an inference from the lifts | Reviewer B, Reviewer A | ADOPTED: audit/g02_vs_R.py and results/G02/lc/vs_R_mod3.json: the 257 arrays are 2 schemes up to order and scaling of products (231 and 26), each an image of R modulo 3 under a slot and basis permutation with sign changes; lift classes 194 A and 37 R, 23 A and 3 R (the reviewer's counts reproduced) |
| the reason given for the end-of-unit share lying below the plus-move bound is wrong; the walks are not in a steady state | Reviewer B, Reviewer A | ADOPTED: from progress.jsonl of the 15 units, 88 to 94 percent of a unit's plus moves fall before the first checkpoint (4.8 to 8.0 million steps per walk), and the rank-23 share falls afterwards; the bound is stated in expectation (Reviewer C) |
| 'never move' for the three starts above the caps contradicts the control table; '66 percent ... reached rank 23' brings back a corrected label; eight findings are four to fix and four nits | Reviewer B, Reviewer A | ADOPTED |
| 'published scheme of support 142': the start is the collection scheme after the campaign's change of basis | Reviewer B | ADOPTED: 'collection scheme (support 142 after a change of basis)' |
| the timed-out solver control was not registered: it ran once with glucose4 on the desktop, on a stratum-1 instance, for the cost estimate | Reviewer B, Reviewer A | ADOPTED: 'no solver-run positive control passed'; ledger entry 568 corrects entry 566 |
| shared GPUs on rung 2: one utilisation reading per unit at its start, not 'kept at' | Reviewer B | ADOPTED (the figures are in the config of ledger entry 564 and in B2_units.log) |
| ranked-unit definition weaker than the registration | Reviewer C, Reviewer A, Reviewer B | ADOPTED |
| G01's rank-24 share and try shares include the walks of the three starts above the caps | Reviewer A | ADOPTED as a note under the Block 1 table (about 99.7 percent among the other walks, by the start weights) |
| scope of the four-product certificate (schemes, not moves; budget 141); earlier routes to the 138 (flip component of R; planted walkers rerun in Phase 1); 'a second route' | Reviewer A, Reviewer C, Reviewer B | ADOPTED |
| the four 139 seeds and Smirnov's core class | Reviewer C | ADOPTED in part: stated for Smirnov's 139; that all four 139 schemes lie in that core class was not checked and is not asserted |
| hardware: one GPU at a time of a node with eight; GPU time leaves out the in-job controls; long-run hours at the rung-2 rate; G04 ran once; the record gap after the last checkpoint of G02; notation of configurations | Reviewer A, Reviewer B, Reviewer C | ADOPTED (four control summaries are on file; development runs are not counted) |
| the long-run registration is not pinned in the ledger | Reviewer A, Reviewer B | ADOPTED: ledger entry 567 (the changed job script is to be pinned again before the first unit) |
| paper: placement in 11.5.2, the 18.4 non sequitur, 'on principle' in 11.9, the abstract's grid and the order of the Lean sentence, the rewritten first question in 1.4, the phase list and closed date range in 1.4, 13.5 qualifier, 'floor of 138', 'gave an instance' in 18.1, 11.4.3, Section 4, 17.11 first sentence, 18.2, 18.5, 19.1 | all | ADOPTED: 60 exact-match statements in paper/build_paper_v9.py |
| tables of Section 16 without numbers | Reviewer B | ADOPTED: Tables 16.1 to 16.7 |
| total of accepted flips modulo 3 in 18.2; pip packages of the CUDA runtime in 19.2 | Reviewer B | NOT ADOPTED: the sentences are added without these two unverified details |

## Later notes (17 November 2026, after round 6)

- Round 4, a supporting claim of Reviewer C (its item R4-01): the scope string of results/B2/rung1/decision_rung1.json ('add
  G03, G04 and other tracks') was said to put G02 outside the futility test and so to conflict with the registration of
  16 November. That was a misreading: the string and PREREG tools note (6) ('adds G03, G04 and any other track') are both
  open-ended and both include G02. The disposition of the round (the futility reading registered clause by clause before
  the long run) does not depend on the claim.
- Round 4, a supporting note of Reviewer C (its item R4-02): 'under the superseded round-2 statistic no pair separates' was
  computed from the N140 level of decision_rung1.json (first-best states of mobile walks not started from a 139 seed, not
  normalised by busy hours), not from the registered round-2 statistic (best and final states per busy GPU hour). It was a
  proxy and was not labelled as one. The disposition 'no sensitivity units' rests on the registered rule being mechanical,
  which all three members advised; the proxy is not used in the report or the paper.
- Round 6, disposition 'Tables 16.1 to 16.7': since commit cf3bfd55 the report and the paper carry no review section (the
  record is process/REVIEW_LOG.md), so the Phase 12 tables of the paper are Tables 16.1 to 16.5.
