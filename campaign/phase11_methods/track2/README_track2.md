# Phase 11, track 2 (R-allowed ways R07 to R13), 4 November 2026

Fragment: `phase11_methods/fragments/track2.jsonl` (registration line before every run, result line after; corrections are
new lines). Schemes: `phase11_methods/schemes/R07_*.json` ... `R13_*.json`, each checked with `phase11_methods/verify.py`
(all `"valid": true`, rank 23, support 138). Logs of every run: `track2/logs/`.

Every rational scheme on R's support pattern is a member S(v) of the Phase 9 family, so a "new class" here is a new value
of the invariant j = v^2/(2v-1), computed independently of the parametrisation from the length-2 traces (`t2core.j_from_traces`,
checked on all 62 known classes: 62 of 62 correct). All 19 new j values satisfy j^2 - j = rational square, i.e. they come from a
rational v, as the classification requires. What is new in each way is the derivation route, not the pattern.

| way | route | control | results | new classes |
|---|---|---|---|---|
| R07 | p-adic Hensel lifting of random F_p points (p = 11..29) with 53 coordinates fixed to integer residues, rational reconstruction | R from mod 11 and mod 13, S(2) from mod 17: exact | 12 valid 138 | 8 |
| R08 | rebuild of R with 3 / 4 freed products: CP-SAT admissibility (field-independent) + exact pattern solver | 139-state of R's component back to 138 (5 valid), R at 137 infeasible | 0 schemes; k=3 budget 137: 901/901 orbit reps infeasible (proof over every field); k=3 budget 138: 120 sampled reps admit only R-equivalent patterns; k=4 budget 137: 48 of 400 registered samples (44 infeasible, 4 unknown) | 0 |
| R09 | real Gauss-Newton / trust region on R's pattern, rounding of a QR transcendence basis to denominator 4, 120-digit Newton, continued fractions | perturbed R recovered exactly | configuration 1: 0 of 48 starts converged; c2 (log-magnitudes, R's signs): 6 valid 138 from 14 starts | 6 |
| R10 | CP-SAT over small integer numerators with a common denominator on R's pattern, random objectives | R_rescaled_height2 re-completed with 5 products freed | 10 valid 138 (j = -1/8 x9, j = 1 x1) | 0 |
| R11 | Q-flip BFS (multipliers with 5, 7, 11; height <= 121) from S(5/2), S(7/2), S(11/2) at cap 140 + exact toric degeneration | 139-state back to R | 913 to 1446 states each (wall limit, not closed), no other 138, 0 valid degenerations | 0 |
| R12 | numerical continuation from R (52 coordinates frozen at R's values, one moved), exact landing | lands exactly on S(2) | 6 valid 138 (v = (r+1)/2 on the chosen slice) | 0 |
| R13 | multimodular: discrete-log solution of the binomial torus mod q via Smith normal form, root selection, CRT, rational reconstruction | R reconstructed from 3 primes | 6 valid 138 | 5 |

New j values: {"R07": ["-1/360", "-1225/144", "-10491121/12960", "144/119", "3025/624", "-1/8300160", "-4826809/199755", "-625/8993376"], "R09": ["104329/103488", "818589321/808786160", "1611139321/1606161960", "68960335609/66694290000", "27008809/26389440", "6561/6272"], "R10": [], "R12": [], "R13": ["421201/2592", "-2209/192", "-49/576", "-10201/13824", "3025/216"]}

Nothing of support <= 137 and nothing of rank 22 was found. The main negative result is R08's: no scheme over any field with
support <= 137 keeps the supports of any 20 of R's 23 products.

## Files

`t2core.py` (I/O, exact check, trace invariant, known-class registry), `rsys.py` (pattern equations), `hensel.py` (R07),
`cpsat_rebuild.py` + `run_R08.py` (R08), `newton_real.py` (R09, `run2` = configuration c2), `cpsat_int.py` (R10),
`flipbfs_rings.py` (R11), `newton_cont.py` (R12), `multimodular.py` (R13). `control_j.py`, `ctrl_check.py`, `test_prop.py`,
`t_*.py` are the tests and controls run while building the ways. Paths: the scripts resolve the Phase 9/10 tools either from a
working copy (`../src/phase10_search`) or from the campaign layout (`campaign/phase10_search`, `campaign/phase9_more138`); in the
campaign layout outputs go to `track2/out/`. `family138` needs `reverification/gl_equivalence/gl_full_test.py` on its path.
Run with the `python` conda env; when launching that interpreter without activation, put the env's `Library\bin` (and
`Library\mingw-w64\bin`, `Library\usr\bin`) on PATH, otherwise numpy.linalg aborts with 0xc06d007f.

## Caveats

The sandboxed shells did not start for the first part of the session, so the runs were driven from the control-plane kernel in a
private working copy and the fragment was kept there (same append-only discipline, timestamps in every line) and copied to
`fragments/track2.jsonl` when the shells became available; the order of registration and result lines is the order of the runs.
R08 ran in the background while the other ways ran, so two single-threaded processes were active at a time for most of the session.


## Round 2 (ways R14 to R16), 4 November 2026, 15:45 to 19:30

| way | route | control | results | new classes |
|---|---|---|---|---|
| R14 | admissibility of rebuilds of R decided by CDCL SAT (CaDiCaL, totalizer budget, lex symmetry breaking between freed products) | 139-state back to R's pattern at 138, UNSAT at 137; CP-SAT unknowns of R08 decided | k=3 budget 138 new patterns: 901/901 UNSAT (complete: keeping any 20 of R's product supports, R's own pattern is the only admissible one at <= 138); k=3 budget 137: 901/901 UNSAT; k=4 budget 137: 2936 of 4465 representatives decided, 2933 UNSAT, 3 SAT with rank-21 patterns of support 137, 137, 135 that the exact solver leaves undecided (2^15 to 2^17 sign patterns) and complex LM (30 starts each) does not solve | 0 |
| R15 | exact rational interpolation of the family from 7 members on the R12 slice (all coordinates Moebius in r), evaluated at new r | node r = 3 removed and rebuilt exactly | 12 valid 138 | 3 |
| R16 | invariant prescribed first from the conic j^2 - j = s^2 (j = 1/(1 - m^2)), imposed as a trace equation, continuation + 120-digit Newton + recognition | m = 1/3 gives j = 9/8 | 6 valid 138, recomputed j equal to the prescribed one in 6 of 6 | 5 |

New j values in round 2: 169/144, 49/45, 225/176 (R15); 64/55, 81/77, 100/91, 121/105, 64/63 (R16). All satisfy j^2 - j = rational square and are
outside the 62 known, the 19 of round 1 and the audit rows. R16 also produced j = 49/45 again (counted once, under R15).

Files: `sat_rebuild.py` (R14), `solve_k4_sat.py` and `probe_k4_sat.py` (exact and numerical checks of the three admissible k=4 patterns),
`interp_family.py` (R15), `newton_inv.py` (R16); logs `R14_*`, `R15_*`, `R16_*` in `logs/`. An incremental assumption-based SAT variant of R14 was tried
on 30 subsets and was 8 times slower; it was not used.


## Round 3 (R17 and the R14 continuation), 4 November 2026, 19:40 to 21:05

R17 (`r17_decide.py`, adapted from track3a/t09c4.py): the admissible rank-21 patterns found by R14 at k = 4, budget 137 are infeasible over
every field. For freed {3,8,11,16}, {3,8,16,20}, {3,8,16,22} and (continuation) {8,16,20,22}, 20/24, 21/25, 24/26 and 23/27 of the multi-term
cells reduce, through integer combinations of the binomial cells, to +-1 = 0 or +-1 * monomial = 0 (all D = +-1). For the first three the binomial
lattices are saturated and a Groebner basis over QQ with a Rabinowitsch variable is {1} already on two constant cells. Certificates:
`logs/R17_<n>_certificate.json`; summary `logs/R17_results.json`. Control: R's pattern gives no certificate and a basis different from {1}; R's pattern
minus one coefficient gives a certificate.

R14 continuation (`r14_continue.py`): representatives 2936..4464 decided (1528 UNSAT, 1 SAT, decided by R17). All 4465 representatives of the
four-subsets are now decided: no scheme over any field with support <= 137 keeps the supports of any 19 of R's 23 products (freed products may vanish).
