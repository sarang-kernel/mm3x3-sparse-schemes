# Phase 21 pre-registration: checked proofs for the closures of strata 39 to 42 of the k = 6 rebuild of R (draft 9, 3 December 2026; amendment 2 of 7 December 2026 in Section 14)

Not registered. Follows campaign/phase21_cert/concept21.md and concepts_brief_phase21.md (four Goldfish reviews in brainstorm
mode), review round 1 (draft 1: Reviewers A, B, C CHANGES 8, 7, 7.5) and round 2 (draft 2: A APPROVE with conditions 9,
B APPROVE with conditions 9, C APPROVE 8, with should-level findings) and round 3 (draft 3: A APPROVE 9.5, B APPROVE 9.5 on
one clause, C CHANGES 8.5 on the same clause, which draft 4 adds) and round 4 (draft 4: A APPROVE 9.5, B APPROVE 9.5, C APPROVE
9; two nits folded into draft 5); process/REVIEW_phase21.md; Section 12 maps every
finding. Planning data: planning21.md. A delta to PREREG_phase20.md (pinned, ledger 633): where this file says "as Phase 20",
the rule of the named Phase 20 section applies with E21 for E20 and Phase 21's files for Phase 20's. The certificate pilot of
Phase 20 passed (ledger 634); by its registered rule this phase registers the certificate route for S39 to S42 and for Phase
20's undecided sets.

## 1. Purpose and expectations

The k = 6 rebuild of R (Phase 20 Section 1) has 5,076 representatives at s = 39 to 42 without a deciding row: 2,904, 1,522,
570 and 80, of which 22, 28, 30 and 5 are known hard (a Q3 row NOT_EXHAUSTED, UNDECIDED or INTERRUPTED, or a C2_Q3 row; 85
sets). Phase 21 decides them with the Phase 17 instrument changed in one step. A set whose cegar child ends EXHAUSTED with at
least one pattern (a core or a residual pattern) is not re-solved by glucose4; the formula core_nogoods.second_solver would
solve (the pattern formula without redundant clauses, the core clauses, the residual no-goods) is written as DIMACS, solved by
CaDiCaL 3.1.0 with an LRAT proof, and the proof is checked by lrat-check of the drat-trim repository. Everything before that
step (pattern enumeration, R17 certificates, cores, residual decisions, limits) is the pinned code.

Each decided set is part of a possible statement and a search for a hit (Phase 20 Section 1). If S39 to S42 complete with no
hit, then together with strata 27 to 36 and block T (ledger 627) and Phase 20's S37 and S38, the k = 6 statement around R's
pattern holds for every s. As a hit search the record is thin here: of the 35,637 decided sets only 1,988 lie in s = 39 to 42,
where the six new products have the most room (admissible patterns exist in 16 to 35 % of Q3's sets, 6.5 % at s = 37); the
expected number of hits is still below one.

Expected completion: uncertain in every stratum. The pilot closed, in 2.0 to 3.4 CPU-h each, the 7 sets of Phase 17's V1
block (the E16_G0 controls of s = 39 and 40 that Phase 16's instrument left undecided, all credited Q3 ALL_REFUTED) on which
glucose4 had timed out at 12 h. The 85 known-hard sets have never run on the raised-limit instrument; 39 have a Q3 row
NOT_EXHAUSTED at pattern cap 1,000, 33 UNDECIDED and 13 INTERRUPTED, and the route does nothing for cegar_time_limit (42,000
s), CAP (5,000 residual or 20,000 patterns), set_decision_budget or ps_timeout. One undecided set withholds its stratum's
statement. There is no direct evidence on these sets at the raised limits: C2_Q3 (Phase 14's instrument at its lower limits)
decided 14 of the 85, and the copy's control k2 (a Q3 NOT_EXHAUSTED set that closes with cores) shows that the cores can
close such a set. The combined statement is therefore unlikely; E21_H measures this first, and the gates of Section 4 decide
the bulk on what it shows. Partial outcomes and what may be claimed: Section 6.

## 2. Instrument

Copy. campaign/phase21_cores, written by make_cores21.sh: after `sha256sum -c` of phase17_closure/pinned17.sha256 passes, it
copies the files that pinned17 lists under ../phase17_cores/ (all but controls.json) and replaces r14c.py by patch21.py applied
to the pinned r14c.py (SHA-256 28f6a115...). patch21.py makes four registered replacements (verbatim text in Section 13),
each of whose old text must occur exactly once (else it exits non-zero and writes nothing):

- P1: the switch P21_PENDING, true when the environment variable P21_CERT_PENDING is "1".
- P2: in close_set_c, a set whose cegar child ended EXHAUSTED with at least one core or residual pattern is "pending" when the
  switch is on, and the glucose4 block (unchanged) runs only when it is not pending.
- P3: a pending row also carries cores_list and residual_list (the cegar child's cores and residual patterns as returned) and
  xcheck_skipped true; if r14c's status rule gives ALL_REFUTED, the row is written UNDECIDED with reason certificate_pending
  and status_if_certified ALL_REFUTED. A residual pattern SOLVED gives a SOLVED row (a hit, as before); a residual pattern
  undecided gives the UNDECIDED row r14c writes. With the switch on, no Phase 21 row reaches status ALL_REFUTED in the shard.
- P4: every row close_set_c writes carries p21_switch true when the switch is on.

check_cores21.sh verifies: each listed file other than r14c.py present with its pinned digest; r14c.py byte-equal to
patch21.py applied to the pinned r14c.py; at the top level nothing else except library/ (the 144 pinned files), results/,
__pycache__/, controls.json, controls.json.r14x.json, controls.json.cores.json, controls.log and E21_* question folders;
`python r14c.py code_sha` prints CODE21, the copy's code SHA-256 recorded at the pin (it differs from Phase 20's d173a4bf...
because r14c.py differs). The copy's controls (`python r14c.py control controls.json`, run once before the pin without the
switch, so that k1 to k16 run the glucose4 path exactly as Phase 17's copy) must be all_ok, with a control folder of its own.
The shards run the copy's unchanged run_q14.sh with P21_CERT_PENDING=1 exported by p21_driver.sh, which logs the switch with
each block start; the rows evidence it (P4). Limits are the copy's constants (Phase 20 Section 2); pattern cap 5,000.

Certificate pool. cert21.py runs as one process beside the shards (from cert20.py: Step, tree CPU, kill of the whole tree,
the tool self-test, proof digest and deletion). A job is one row, identified by its question folder, set key and the
SHA-256 of the row's JSON line as stored (the bytes without the newline); jobs are made only from complete lines, from the
final row of a set (summarize14.final_rows), and only for rows with status_if_certified ALL_REFUTED (and the rows of
Section 7). Scheme and budget come from the folder's header. Steps of a job:

1. xcore_build (`cert21.py xcore_build ...`): rebuild the formula by calling second_solver with a capturing solver class on
   the row's cores_list and residual_list (as cert20's build); also rebuild cores and residual patterns from the row's
   detail (as control k12 does: cell, D, cells, freed_rows) and require them equal to cores_list and residual_list (this
   tests Section 7's rebuild on every pending row); write the DIMACS file, read it back and require its clause digest equal
   to the captured clauses' (so the DIMACS writer is checked, not trusted); keep it compressed with its SHA-256. A digest
   difference is a construction error.
2. solve: CaDiCaL 3.1.0 `--lrat=true --binary=false -q`.
3. check: lrat-check on the DIMACS file and the proof (xcore_decode instead, on a satisfiable formula: Section 5).
4. digest: the proof's SHA-256 and size; the proof is deleted (a rejected proof is kept, at most 2, disk permitting).

Proof files are named /ephemeral/sarang/p21cert/xcore_<folder>_<key>_<mode>_a<attempt>.lrat and the tools are run from
/ephemeral/sarang/p20tools/bin, so that every step's command line matches Phase 20's counted programs (its list includes
"xcore", cadical and lrat-check) and each running job counts once in Phase 20's count (dry test). Steps run at nice 19 in
their own session with RLIMIT_CPU, RLIMIT_AS and a parent-death signal (prctl PR_SET_PDEATHSIG SIGKILL); at its start the pool
kills every process of ours whose command line names /ephemeral/sarang/p21cert/ or cert21's work folder (its step programs
cadical, lrat-check, sha256sum, cert21.py xcore_build or xcore_decode, and their children), then deletes the proof files of no
running job (a kept rejected proof excepted); no other program of ours may name these folders. Each process it kills is logged in pool.out with its command
line; a program other than these steps also gives cert/ALERT_*_ORPHANS.
At its start and hourly the pool verifies the tools' SHA-256 against cert/selftest.json, the copy's code SHA-256 (CODE21) and
the pin (every file of pinned21.sha256); it runs cert20's tool self-test at every start (a small UNSAT formula's proof
checked, the same proof with one hint changed rejected, the proof cut short not verified, a satisfiable formula's model);
a failure halts the pool and the driver. A lock (cert/pool.lock) keeps a second pool from starting.

Limits of a job. Main pass: solve RLIMIT_CPU 12 h, proof killed above 100 GB (a finished proof above it also counts as cut by
the proof limit), check RLIMIT_CPU 3 h, RLIMIT_AS 16 GB per step (xcore_decode has none: its R17 and pattern-solver children
set r14x's 32 GB themselves).
A job cut by a main limit (solve, proof size, check, memory, disk) goes to the tail pass: solve 24 h, proof 300 GB, check 6 h,
RLIMIT_AS 64 GB, at most 4 tail jobs at a time; a tail job reuses the kept DIMACS file. A checker crash is retried once in the
tail pass. A rejected proof is solved again once in the tail pass (CaDiCaL's proofs are reproducible bit for bit on the same
formula, planning21). If the second proof is checked and its SHA-256 differs from the first, the first file was faulty: the
set counts as decided and the event is recorded and reported. If the second proof has the same SHA-256 and is checked, the
checker gave two verdicts on the same bytes (a tool or hardware fault): the set does not count as decided and the pool halts
for a ledger decision. A second rejection makes the set undecided (cert_rejected). Each step's CPU (rusage at exit; the whole tree while it runs) and peak resident memory
(ru_maxrss) are recorded.

Outcome of a job (cert/xcert.jsonl, one record per attempt with an attempt number; the last attempt's record is the job's
outcome): checked (UNSAT and 'c VERIFIED'), sat (a model), rejected ('c NOT VERIFIED' on a normal exit), limit (solve, proof
size, check, memory), crash, disk, cap, construction. An outcome cap is final (it is not retried, as a cap STOP is final for
a block). A step killed by a pool halt is recorded with outcome halt; such a job has not ended and runs again with the same
attempt number when the pool starts after the halt is cleared. A pending row counts as decided, with its status_if_certified,
only if its job's outcome is checked and the record agrees with the row and the pin: its row digest and clause digest equal
those that summarize21.py recomputes from the row, the build succeeded with the read-back, written and captured clause digests
equal, the check verified, and its CODE21 and tool digests equal cert/selftest.json's (else certificate_record_mismatch);
otherwise it counts as undecided with the outcome as reason, or certificate_pending while its job has not ended.

What a checked row establishes: that the formula second_solver would solve for that row is unsatisfiable, by a proof an
independent checker accepted; with the residual decisions, no admissible pattern exists outside those excluded by its core
clauses and its refuted residual patterns. It does not establish the
pattern formula's encoding (cnf_x with its lex symmetry breaking), the R17 certificates and the core construction (the copy's
controls k3, k5, k5b, k7), the residual decisions, or the orbit reduction; these are trusted code covered by controls, as in
Phases 14 to 20. UNSAT rows (no admissible pattern) are uncertified answers of the cegar child's solver (CaDiCaL 1.5.3), as in
every earlier phase; Section 7's audit checks a sample.

## 3. Sets and blocks

make_sets21.py (seed 230) repeats make_sets20.py's input checks and categorization (the same code, restricted to s = 39 to
42), requires manifest20.json to have SHA-256 9788c2e5952857b9dbfbd3c85855b02bef007985867e96d79c98102b7d8e0582 (ledger 633),
and asserts that the categories and known-hard sets of s = 39 to 42 equal manifest20's (counts 2,904, 1,522, 570, 80 and 22,
28, 30, 5), that every control has a deciding row and no bulk or E21_H set has one, and that no set is in two blocks. It
writes the set files and manifest21.json (categories, roles, expected control statuses, seeds, digests).

| block | sets | content | budget | order |
|---|---|---|---|---|
| E21_TC | 4 | threshold control: one credited Q3 UNSAT representative per stratum 39 to 42 (random), outside manifest20's roles and rehearsal sets, V1's and E16_G0's sets; each must be SOLVED with a valid support-138 scheme on R's pattern | 138 | seed 231 |
| E21_CTL | 46 | agreement controls: manifest20's G20_A_COST and G20_A_RAND sets of s = 39 to 42 (7, 7, 7, 6); the 11 sets of Phase 17's V1 (credited Q3 ALL_REFUTED; 4 decided by V1, 7 closed by the pilot); 2 of manifest20's G20_U sets per stratum (random) | 137 | seed 232 |
| E21_H | 85 | the known-hard sets of s = 39 to 42, descending s, shuffled within s by seed 230's generator | 137 | file order |
| E21_S42 | 75 | the other sets of s = 42 without a deciding row | 137 | seed 242 |
| E21_S41 | 540 | the same for s = 41 | 137 | seed 241 |
| E21_S40a to c | 1,494 | the same for s = 40, in 3 blocks of 498 (assigned by a shuffle with seed 240) | 137 | seed 240 |
| E21_S39a to f | 2,882 | the same for s = 39, in 6 blocks of 480 or 481 | 137 | seed 239 |
| E21_P20 | Section 7 | Phase 20's second-solver time-outs, written after Phase 20 ends | 137 | file order |

Order: E21_TC; E21_CTL; E21_H once E21_TC has passed and E21_CTL's evaluation can no longer become inconclusive (at least 43
of its 46 sets decided and agreeing, no disagreement) or every CTL job has ended (a later CTL disagreement still halts);
E21_S42; E21_S41;
E21_P20 as soon as it exists; E21_S40a to c; E21_S39a to f. The pool takes jobs in the same priority, then tail jobs, then
Section 7's audit and closures (which start only after the last stratum gate has been evaluated). "seed" means r14x's
seeded shuffle of the set file; "file order" passes no seed, so the file order is the run order.

## 4. Driver, processes, cap

p21_driver.sh (from p20_driver.sh; one block at a time; lock driver21.lock; log driver21.log; never tests or takes
driver20.lock). It starts the pool at its first start and restarts it if it exits without POOL_DONE (not while cert/STOP exists; a
restart that fails, by a pool halt or the cap files, writes the STOP 'pool restart failed' into the running block and halts
the driver). The pool writes cert/POOL_DONE at its normal end after END; after writing END the driver waits for POOL_DONE (restarting a
pool that exits without it, unless cert/STOP exists) before the report. The driver starts the pool at most 4 times within
1 h (cert/starts.log); a fifth start writes results/ALERT_E21_POOL_RESTARTS_<stamp> with the tail of pool.out and halts. Before each block:
pinned21 and pinned17 verify, check_cores21.sh passes, manifest21 and the set digests verify, the tool digests match.

Phase 20 beside it. Phase 20 is "running" until the last line of driver20.log is its "driver end" line, or until a ledger
entry declares it ended (file p20_ended holding 'ended ledger=<entry>', allowed only when no Phase 20 process is left). While
Phase 20 runs, our processes outside Phase 20's trees (Phase 20's count less the roots whose command line names phase20_cores,
phase20_strata or phase20_cert) number at most 32: W = 24 shards and at most 8 pool jobs, and no other counted program of
ours (the measurements of planning21 must have ended before the first E21 block; the rehearsal runs before the pin). After
Phase 20 ends: W = min(80, sets) and at most 16 pool jobs. The pool's queue length is logged hourly; at a block start while
Phase 20 runs, if the queue holds more than twice the pool limit, the split is 20 shards and 12 pool jobs instead of 24 and 8
(after Phase 20 ends: 72 and 24 instead of 80 and 16). Counting uses Phase 20's own function (p20_driver.sh's procs at its
pinned digest, copied verbatim): our process-tree roots whose command line names our run trees and a registered program; each
shard and each pool job counts once (dry test). Block start: our processes + W + (pool limit - pool jobs running) <= 96 and,
while Phase 20 runs, our processes outside Phase 20's trees + W + (pool limit - pool jobs running) <= 32; else the driver
waits. A pool
job starts only if our processes + 1 <= 96 and the pool limit allows. W is fixed for the life of a block.

Disk. A job reserves its proof limit (100 GB main, 300 GB tail); it starts only if the reservations of running jobs plus its
own are at most 3 TB and the free space of /ephemeral less the unused reservations is at least 1 TB. A watchdog every 60 s
kills the newest solve when /ephemeral has less than 0.75 TB free (outcome disk; tail pass). Size and free space of /ephemeral
are recorded at the pin.

Memory. Free memory (MemAvailable) is logged hourly; below 200 GiB the driver writes results/ALERT_E21_MEMORY_<stamp>, starts
no block and the pool starts no job until it is above 250 GiB. Peak memory of every pool step is recorded.

Stall. When no pool job has started or ended for 1 h, none runs, and queued jobs that no cap keeps back wait for the disk or
for memory (a wait for the count, or for the driver's cap files or cert/sec7.json while they are missing or stale, is not a
stall), the pool writes cert/ALERT_*_STALLED and stalled true in state.json; the
driver then writes the STOP 'pool stalled' into the running block and halts for the operator.

Cap: 8,000 CPU-h over the E21_ folders, the pool, the rehearsal and the measurements of planning21, changeable only by an
amendment file cap21_amendment holding one line '<cap> ledger=<entry>' with 6,000 <= cap <= 9,000. run_q14.sh's monitor stops
a question at its cap as in Phase 20 (the question's cap is the phase cap less the other terms of "used"); the pool starts no
job when used + the most one more job can use in its pass (15 h main, 30 h tail) would exceed the cap, and kills its jobs at
the cap (outcome cap). A job that a cap keeps back is passed over for the next job in the queue; at END, the jobs a cap keeps
back while no job runs are recorded with outcome cap (not started, not certified), and the driver's waits for the pool end
when it runs no job and a cap keeps back every queued job (those rows stay undecided). Because run_q14.sh's monitor takes the question's cap at block start, the driver also checks the live
total (shards, pool, rehearsal, measurements) every 10 minutes and writes the STOP 'CPU cap (live total)' into the running
question when it reaches the cap (final for the block, as a monitor STOP); the overshoot is at most one interval of our
running processes (at most 96 x 10 minutes = 16 CPU-h) plus the pool's kill. The cap is sized for the
middle of the bracket of planning21: about 5,300 CPU-h in all if undecided sets cost 3 h each (the pilot's figure), about
7,900 if they cost 12 h (the fallback). At the fallback values the gate of S39 needs the amendment; at the bracket's upper
end S39 may be listed "not run (cap)". The bracket's low end does not include the node's load (the measured solve of the
pilot formula took 24 % longer under Phase 20's load).

Gates. A stratum gate is evaluated before the first bulk block of each stratum (42, 41, 40, 39) and again before each of its
later blocks, and a block gate before E21_H and E21_P20: used + admitted + 1.2 x projection + reserve <= cap, where the
projection of a stratum gate is that of all the stratum's remaining blocks (from the stratum's own measured rows once it has
at least 30 finished rows outside E21_H and E21_CTL); admitted is 1.2 x the projection of blocks admitted by an earlier gate
and not yet finished, other than the blocks this gate covers (so that a later gate, E21_P20 and Section 7 cannot spend what an
earlier gate admitted, and a stratum's re-gate does not count its own blocks twice); a block is finished when its shards have
ended and the jobs of its rows have ended (both passes); for a block whose shards have ended, the admitted term is its rows'
unended jobs times max(1 h, the mean pool CPU per job so far); reserve = W x
max(4 h, the 95th percentile of Phase 21's shard CPU per set) + pool limit x max(2 h, the 95th percentile of Phase 21's pool
CPU per job) + 4 x 30 h for the tail pass. A gate that fails halts the driver with an alert for an amendment (granted up to
9,000 with a ledger entry, as Phase 20); a stratum whose first gate does not fit at 9,000 is listed "not run (cap)" with all
its blocks, and a later gate that does not fit lists the stratum's remaining blocks "not run (cap)". A decision and an evaluation
that read rows (CTL, reachability, the decisions) first wait until the pool has ended the jobs of those rows (both passes); a
gate waits for the main pass only (a row waiting for the tail pass is covered by the tail reserve).

Projection of n sets of stratum s, in CPU-h: n x [(1 - a - q) mU + a mA + (q - u) mH + u T] / 3600. a and q: Q3's
ALL_REFUTED and undecided shares at s (undecided: NOT_EXHAUSTED, UNDECIDED, INTERRUPTED); u = q before E21_H's sets of s are
final, and q x (h_s + 1) / (H_s + 2) after (H_s the E21_H sets of s, h_s those left undecided; E21_H is the population that Q3
left undecided). Once the stratum has at least 30 finished bulk rows, a is its measured ALL_REFUTED share and u = (x + 1) / (n +
2) with x of its n finished bulk rows undecided (joined status), and q = u, so the mH term drops. Rows are classified by their joined status (Section 2): a pending row is ALL_REFUTED with its pool CPU when
its job has ended checked, else counted at mA; a certificate failure is undecided. mU: mean CPU of Phase 21's bulk UNSAT rows of s
(outside E21_H and E21_CTL) if at least 10, else of Phase 20's G20_U rows of s (same cegar code), else 1.4 x Q3's mean. mA: mean CPU (shard and pool) of
Phase 21's ALL_REFUTED rows of s if at least 5, else of E21_CTL's rows of s (conservative: they include the costliest and V1's
sets), else 2.75 x Q3's mean. mH and T: mean CPU of E21_H's decided and undecided rows of s (at least 3, else of all E21_H's
decided or undecided rows, else 43,200 s). E21_H's own projection: 85 x 43,200 s; E21_P20's: n x mH over all of E21_H's
decided rows (else n x 43,200 s). The values at the pin are logged (planning21).

Reachability. When E21_H's rows of stratum s and their jobs (both passes) are final, h_s is logged with the reasons (an
E21_H set of s with no final row, an ERROR row or a job not ended counts in h_s; a deciding row that contradicts C2_Q3's
deciding row, SOLVED included, halts as in Section 5). If any
h_s > 0, the combined k = 6 statement is out of reach (logged). A stratum with h_s = 0 keeps a reachable statement and its bulk
runs by default. For a stratum with h_s > 0 the driver halts before its first bulk block for a decision recorded in the ledger
(file s<s>_decision holding 'run ledger=<entry>' or 'skip ledger=<entry>'); the registered default is skip: a run is allowed
only if the ledger entry records a reason grounded in the hit search and the measured cost per decided set (E21_H's and the
earlier blocks'), and it makes the stratum's blocks a hit search with no statement; a skipped block is listed "not run
(decision)". The same decision, with the same default, is required before a later bulk block of s when the earlier blocks of s
already hold an undecided set (counted by joined status among rows whose jobs have ended in both passes; a row still waiting
for the tail pass is not counted until its job ends).

Resume, STOP and amendment as Phase 20 Section 4 (one resume pass for ERROR, INTERRUPTED or unprocessed sets; a cap STOP is
final for the block; a hand STOP halts the driver; the pool starts no job on a hand STOP and its running jobs finish).

## 5. Controls, faults and stopping rules

- TC (E21_TC): as Phase 20 (every set SOLVED with a valid support-138 scheme on R's pattern, re-checked exactly; a support-138
  scheme off R's pattern is alerted first and counts as a failure). A failure halts the phase before E21_CTL. A TC set decided
  wrongly (UNSAT, ALL_REFUTED, or a SOLVED row whose scheme fails the re-check) puts the cegar code in doubt (below); a TC set
  left undecided by a limit halts Phase 21 only.
- CTL (E21_CTL): every set's final status (joined) equals Q3's credited status; where Q3's row has no cap_reason, the row has
  no more patterns than Q3's (Phase 20's G20 rule). Where Phase 20's E20_CAL row of the same set is a glucose4 closure, the
  cores and residual counts are compared and recorded (the cegar child's certificate limit is wall time, so the counts may
  differ on a loaded node; a difference is not a failure). For V1's 7 pilot sets, the clause digest is compared with the
  pilot's (cert/work/KEY/build.json) and recorded. A status disagreement halts the phase. CTL passes if no set disagrees and at
  most 3 are undecided; else it is inconclusive and no Phase 21 statement is issued until a ledger decision.
- C2_Q3 agreement: where a known-hard set has a deciding C2_Q3 row and a deciding Phase 21 row, the statuses must be equal (a
  decided mismatch halts); a set undecided in Phase 21 and decided in C2_Q3 is reported, not halted.
- A sat outcome on a pending row, a Section 7 row or a control: ERROR. The model is checked against the DIMACS file and decoded
  to a pattern of the freed products, which is then decided by the R17 and pattern-solver steps of close_set_c (it may be a
  hit); the phase halts.
- A rejected proof: Section 2; any rejection on a control or in the self-test, or a second set with cert_rejected, halts the
  phase. A construction error, an invalid SOLVED row, or an unclean folder halts the phase. Unclean (in addition to Phase 20
  Section 5's list): an E21 row other than an ERROR or INTERRUPTED row without p21_switch (r14x.attempt's exception rows do
  not pass through close_set_c; such rows never decide a set and are rerun by the resume pass); an E21 row whose xcheck_cores is not null; an
  E21 row with status ALL_REFUTED (P3 makes it impossible); a row with reason certificate_pending whose cores_list or
  residual_list key is absent (a zero-core pending row has an empty cores_list).
- Faults in both directions. Phase 21 uses Phase 20's cegar code. A Phase 20 G20 disagreement, second-solver disagreement,
  invalid SOLVED row or unclean folder (results/ALERT_E20_* of those kinds, or a halt line of driver20.log naming them) halts
  Phase 21 at its next check (hourly and before each block); Phase 20's halts for a decision, the cap or memory do not. A
  Phase 21 CTL or C2_Q3 disagreement, a sat outcome on a pending row, or a TC set decided wrongly puts that code in doubt: the driver writes results/ALERT_E21_STOP_PHASE20_<stamp> and the
  operator then writes a hand STOP for Phase 20 (Phase 20 Section 4 allows it) with a ledger review entry covering Phases 17, 20 and 21, and
  no Phase 20 or Phase 21 report goes into the ledger while the review is open. A construction error or a rejected proof
  concerns the pool only and does not stop Phase 20.
- A hit (SOLVED, support at most 137, re-checked exactly) is reported at once; the phase continues.

## 6. Reporting and statements

summarize21.py reads Phase 16's and 17's folders through summarize17.combine() and Phase 20's through summarize20's readers,
unchanged, and Phase 21's folders with its own header expectations (scheme R, K 6, the block's budget, pattern cap 5,000, the
set file's name and digest from manifest21, CODE21), joined with cert/xcert.jsonl (it recomputes each pending row's clause
digest, cached by row digest and CODE21; at full size a report takes minutes to an hour). A Phase 21 row decides a set of category (b); for a set of category (a) other than a TC or CTL control it is a
conflict (the set is then undecided). Regression: with no E21 rows, summarize21's strata output for s = 39 to 42 equals
summarize20's field by field (tested). For each stratum 39 to 42: representatives by source (Q3, Phases 16, 17, 21), status
counts, undecided sets by reason (shard reasons and job outcomes apart), CPU (shards and pool), the counts by tier.

Tiers of evidence (each decided representative is in exactly one; summarize21.py asserts that the tier counts add up to the
decided representatives): (i) one-solver exhaustion: UNSAT rows of every phase, and ALL_REFUTED rows that no second solver
checked (Q3's rows, and rows of Phases 16, 17 and 20 with no cores); (ii) two-solver closures: rows of Phases 16, 17 and 20
closed with cores and re-solved by glucose4 (with Phase 17's and Phase 20's flags as issued); (iii) checked closures: Phase
21's ALL_REFUTED rows, every one with an LRAT proof of its formula accepted by lrat-check. A Section 7 certificate of an
earlier closure is reported beside its row and does not move it out of its tier or remove a flag of the issued record.

Statement of a complete stratum, in Phase 20's form, with: the sources; the limits and code SHA-256 of the Phase 21 rows; the
counts by tier; "every Phase 21 ALL_REFUTED row has a checked proof (CaDiCaL 3.1.0, lrat-check of drat-trim commit
2e3b2dc0...) that no admissible pattern exists outside those excluded by its core clauses and its refuted residual patterns;
the encoding, the R17 certificates, the cores, the residual
decisions and the orbit reduction are trusted code covered by controls; UNSAT rows are uncertified answers of one solver"
and the audit clause: before the pool's END "(the audit of a 2 % sample has not ended)", after it "; audit of a 2 % sample of
N rows: M re-solved on the pattern formula alone (C with a checked proof, D discrepancies, U without a decision), K not run
(cap)" (a job a cap kept back before it started counts in K, not in M). Partial outcomes: a complete stratum gets its statement; an incomplete stratum is reported
with its undecided sets by reason (missing, ERROR and unended sets included) and gets no statement; the combined k = 6
statement is made only if every stratum 27 to 42 is complete (Phase 20's S37 and S38 included); summarize21 reports each
stratum's completeness, and the combined statement is written by hand in the P21.strata entry from those reports and Phase
20's P20.strata entry; a stratum run after a "run" decision as a hit search is reported as such. No statement is issued
(summarize21 strata exits 3) while a control fails or is inconclusive, the pool or Phase 20 reports a halt, an unclean folder
or a HIT veto, a known-hard set's statuses disagree with C2_Q3's, a pilot closure's clause digest differs from the pilot's,
or a Section 7 job ended sat. Only reports written after E21_CTL's evaluation go into the ledger.

## 7. Phase 20's undecided sets, the audit and earlier closures

- E21_P20. After Phase 20 ends (Section 4), make_sets21.py p20 reads Phase 20's final rows and writes the sets of E20_CAL's H37
  and H38 roles, E20_S37 and E20_S38 whose final row is UNDECIDED with a reason beginning second_solver_, with their digests,
  into E21_P20 (its manifest lists the other undecided sets by reason, with no route here). The set file's SHA-256 is recorded
  in a ledger entry before the block runs. All of them run: r14c writes a second-solver time-out before the residual patterns
  are decided, so these rows have undecided residual patterns (a hit search as well as a closure). Phase 20's undecided rows
  carry no cores, so each set runs again through the shard. A set that Phase 21 decides is reported with Phase 20's rows of
  its stratum; the stratum's statement then follows Phase 20 Section 7's conditions with Phase 21's rows added. Sets of S38
  that Phase 20 did not run (cap or decision) are not in this phase.
- Audit. Every E21 UNSAT row (not trivial) whose set key has int(SHA-256(key), 16) mod 50 = 0 (about 2 %) is a pool job on
  the pattern formula alone, cnf_x without redundant clauses (cert20's build --sat; a subset of the formula the cegar child
  found unsatisfiable, so its UNSAT implies the row's answer). The record adds r = (solve + check CPU) / the row's CPU. A sat
  outcome is an ERROR (Section 5). Zero discrepancies in about 75 audited rows bound the rate at about 4 % (95 %); the report
  says "audited". Cap of the audit: 200 CPU-h.
- Earlier closures. Phase 17's 120 closures and, after Phase 20 ends, Phase 20's closures of the second-solver or cegar class
  (Phase 20 Section 5's time rule) are pool jobs from their rows' detail, rebuilt as in Section 2 step 1, with no cegar rerun.
  For the 10 Phase 17 closures of the pilot the clause digest must equal the pilot's; Phase 20's closures rely on the rebuild
  code, which step 1 checks on every pending row. Cap: 400 CPU-h. summarize21 section7 reports the audit's jobs (selected,
  run, not run by a cap), outcomes, r and every discrepancy, and the closures by source (checked, sat, rejected, limit, cap); for the pilot's closures it
  compares each clause digest with the pilot's (phase20_strata/cert/work/KEY/build.json). A sat outcome or a digest
  difference withholds every statement (Section 6).
- The audit and the earlier closures run after the last stratum gate has been evaluated, within the cap less the reserve and
  less the admitted projection of blocks not yet finished (Section 4): the driver writes that limit into cert/sec7.json at
  SECTION7_GO and hourly (summarize21 project SEC7); without a fresh file (2 h) no such job starts. If the hourly refresh fails
  twice in a row (the file is then about 2 h old), the driver writes results/ALERT_E21_SEC7_<stamp> and halts. The pool keeps the audit
  within 200 CPU-h and the closures within 400 CPU-h (used + 15 h per new job) and kills such jobs at either cap.

## 8. Tests (before the pin)

t21_synth.py (stub rows and records): make_sets21's categories, counts, blocks and controls; the regression against
summarize20 for s = 39 to 42; TC; CTL (agree, disagree, pattern count, undecided, inconclusive); the join (checked, digest
mismatch, missing, rejected, sat, limit, tail, last attempt wins, a rejected proof then checked with a different or the same
proof SHA-256); the joined status in the projection's shares; tiers (they
add up); conflicts; reachability and decisions (default skip for h_s > 0, default run for h_s = 0); a stratum whose first gate fits passes its
re-gate at unchanged projections (its own blocks are not counted twice); the projection with u before and after E21_H; the gates (stratum gate before each block of a stratum, admitted work) and
reserve; the live-total STOP; the amendment; E21_P20's list; the audit selection; statements and partial outcomes; the unclean rules (p21_switch,
xcheck_cores, pending without lists). t21_dry.sh (scratch trees, stub instrument and stub tools): block order (E21_H once TC has passed and CTL can no longer
become inconclusive, or every CTL job has ended); W and the pool limit with Phase 20 running, halted, declared ended and ended (fake driver20.log); the
pool's admission by count, disk (a fake proof writer) and memory, and the watchdog; the cap STOP, the pool's cap, the hand
STOP; Phase 20's count (its procs copied at the pinned digest) against live stub trees in every step (shard cegar, R17,
pattern solver; pool xcore_build, solve, check, digest): each counts exactly one, and our processes outside Phase 20's trees
never exceed 32; Phase 20's checks (pinned17, pinned20, check_cores20.sh) pass after Phase 21's setup; fault propagation in
both directions; the lock; a killed pool leaves no tool process, and its restart removes orphans and partial proofs.
Code review rounds 1 and 2 added (synth) the E21_H count with SOLVED against a C2_Q3-decided set and with missing or ERROR
rows, the undecided count with missing and ERROR sets, the join with a halt record and with each record mismatch, the
Section 7 report and its vetoes; (dry) a failed pool restart, a sat outcome's Phase 20 alert, a stall halt, the stratum
wait on its own E21_H rows, the wait for the pool's exit after END; (pool units) the stall rule (disk wait against count
wait, a Section 7 job waiting for sec7.json) and (synth) the requeue after a halt (attempt 1; attempt 2 after a limit) and halt
records around a rejection; (dry) the restart of a pool that exits after END without POOL_DONE, the halt when the Section 7
limit cannot be refreshed, the halt after 4 pool starts within 1 h, the timed rounds of the driver's checks.
t21_cert.py (real tools and the real copy, small cases): the self-test (with the cut proof); with the switch on, k1's four sets and k2's set give
pending rows whose cores_list equal those of the run without it, k4 gives its SOLVED row, k13 to k15 their rows, k16 a pending
row with no cores, and an UNSAT set its UNSAT row, all equal to the switch-off rows apart from times and the P3 and P4 fields;
the pool certifies the pending rows (clause digests equal to second_solver's capture, DIMACS read back, detail rebuild equal
to the lists); k2's formula with one core withheld gives sat, decoded to a pattern; a proof with one hint changed is
rejected; tiny limits give the solve, proof-size, check and memory outcomes and the tail pass; a Phase 17 closure rebuilt from
its row has the pilot's digest.

## 9. Rehearsal (before the pin; rows not credited; at most 80 CPU-h, counted in "used")

In a scratch copy campaign/phase21_rehearsal (make_cores21.sh) with its own pool folder, after planning21's measurements have
ended: two credited Q3 ALL_REFUTED sets, one of s = 40 and one of s = 41 (random, seed 233, outside every role and block; all 10 such sets of s = 42 are controls of Phases 16, 17 or 20),
through shard and pool; one credited Q3 UNSAT set of s = 42 at budget 138 (seed 234); and a third formula re-solved for the
bit-for-bit proof test (the pilot formula of 3,8,11,13,20,22). W x 1.5 x peak per process must stay within a quarter of the
node's memory; else W is lowered and recorded (rh21.sh writes W21 into rh/w21; the driver bounds every W by it). The copy's
controls.json is phase21_cores's: the two copies hold the same files byte for byte (check_cores21.sh, code SHA-256
included). The re-solve's CPU counts in "used" with the rehearsal's (rh/pilot_cpu.json). While Phase 20 runs, the rehearsal uses at most 32 of our processes outside
Phase 20's trees.

First run (rh21.sh, 2 December 2026, 21:57 to 22:31 UTC): every check passed except the pilot re-solve, whose proof went to
the pool's proof folder (/ephemeral/sarang/p21rh/); the pool's start-up kill of processes naming that folder ended the solve
after 1.8 CPU-s (rc -9; rh/pilot_cpu.json). The shards' rows stand (W21 80). Second run (rh21b.sh, after the code review):
the pool again on the same rows with the reviewed cert21.py and summarize21.py, in rh/cert_b with proof folder
/ephemeral/sarang/p21rh_b/, and the pilot re-solve with its proof in /ephemeral/sarang/p21rh_pilot/ (named by no pool; its
tools run with RLIMIT_CPU 24 h, RLIMIT_AS 64 GB and a parent-death signal, and an interrupted re-solve removes its proof);
rh/rehearsal21b.json repeats every check; both runs' CPU counts in "used". The pin requires rehearsal21b.json ok.

## 10. Ledger and files

Entries: PREREG21.pin (this file, the scripts, tests and outputs, the copy's file list and controls, manifest21 and set
digests, the rehearsal summaries and the rehearsal pools' CPU files, the pilot's plan.json and build.json files, planning21); P21.controls (TC, CTL, the pilot comparison); P21.p20sets (E21_P20's digest);
P21.strata (when the phase ends: statements or undecided lists per stratum 39 to 42, E21_P20's results, the audit and the
closures). Files: campaign/phase21_cert/ (this file, concept21.md, concepts_brief_phase21.md, planning21.md, make_cores21.sh,
patch21.py, check_cores21.sh, make_sets21.py, cert21.py, p21_driver.sh, summarize21.py, t21_synth.py, t21_dry.sh, t21_cert.py,
rh21.sh, rh21b.sh, pin21.sh, env21.txt, pinned21.sha256, tests/, rh/, results/, cert/). phase20_strata/cert/ is the
pilot's folder: it ended on 2 December 2026 at 17:48 UTC (cert/ENDED) and no file in it is newer; its 17 build.json files (the
10 controls and the 7 sets of V1, the files the CTL and Section 7 checks read) are pinned.

## 11. Measurements before the registration (planning21; unscored, counted in "used")

CaDiCaL 3.1.0 with LRAT and lrat-check under /usr/bin/time, six jobs at once beside Phase 20's 64 shards: the pilot formula
of 0,1,9,11,14,18 gave the pilot's proof SHA-256 bit for bit (solve 925.7 s against the pilot's 745 s under load; peak memory
45 MB solve, 40 MB check). cnf_x without redundant clauses of four credited Q3 UNSAT sets (the audit's formula), one per
stratum: solve 1,545, 663, 1,079 and 1,798 s, check 66, 32, 47 and 66 s, proofs 1.9 to 4.0 GB, peak memory at most 62 MB;
against the same sets' E20_CAL rows (1,319, 715, 1,128 and 1,411 s) the ratio r is 1.22, 0.97, 1.00 and 1.32. The pilot
formula of 8,9,14,16,20,22 gave the pilot's 14.8 GB proof bit for bit (SHA-256 c24c765d...; solve 8,092 CPU-s, 2 h 15 min wall,
against the pilot's 11,896 s for cegar, solve and check together; check 262 CPU-s with a peak resident size of 181,376 kB). The six jobs used
4.07 CPU-h (results/measurements21.json).

## 12. Review findings and where they are met

Review round 1 (draft 1)

| finding | change |
|---|---|
| A B1, C 2a: the unclean rule flags TIME and CAP rows with cores | P4 marks every close_set_c row with p21_switch; unclean rules rewritten (Section 5) |
| A S1, B 1, C 7a: ALL_REFUTED rows without cores have no second solver; tiers do not partition | P2 makes every EXHAUSTED set with a pattern pending (zero-core ones too); three tiers that partition, asserted (Section 6) |
| B 2, C 6b: pool steps have no memory limit | RLIMIT_AS 16 GB main, 64 GB tail; measured peaks 40 to 51 MB (Section 11); memory below 200 GiB stops starts (Section 4) |
| C 1a, A S6: the cap has no headroom at the fallback | bracket stated, cap sized for its middle, amendment named for S39 (Section 4) |
| C 1b, B 6: the gate is per block | a stratum gate over all remaining blocks of the stratum (Section 4) |
| C 1c, B 6: committed work and Section 7 not counted | committed term in the gate; Section 7 runs after the last stratum gate (Sections 4, 7) |
| C 1d: tail jobs discard up to 30 h | reserve adds 4 x 30 h (Section 4) |
| C 2b, A S4, B 7: pending rows counted as undecided in shares and gates | joined status everywhere; gates wait for the pool on the rows they read (Sections 2, 4) |
| B 6, C (double penalty): u charges closable sets at 12 h | u updated from E21_H by (h + 1) / (H + 2); mH and T measured (Section 4) |
| A S2, B 8, C 8: faults reach Phase 20 one way only | both directions; hand STOP of Phase 20 with a review entry (Section 5) |
| B 8: a sat model may hide a hit | the model's pattern is decided by R17 and the pattern solver (Section 5) |
| A S3: the 32 bound must cover all our other processes | bound on our processes outside Phase 20's trees; measurements ended first (Section 4) |
| A S5, B 5, C 10: the switch is not in headers; run_q21.sh outside the code SHA | no run_q21.sh; the driver exports the switch to the copy's run_q14.sh and logs it; P4 on rows (Section 2) |
| A S7: jobs for rows that cannot decide | jobs only for status_if_certified ALL_REFUTED (Section 2) |
| B 3: V1's 7 pilot sets are in no block (they are credited, not known-hard) | all 11 V1 sets in E21_CTL; Section 1 corrected |
| B 4, C 5: switch-on rows of other types untested | t21_cert covers k4, k13 to k16 and an UNSAT set with the switch on; 8 G20_U sets in E21_CTL; detail rebuild checked on every pending row (Sections 2, 3, 8) |
| B 9: rehearsal on scored hard sets | rehearsal on credited sets (Section 9) |
| B 10: Phase 20 may stay halted; scope of earlier closures; flags | ledger declaration of Phase 20's end; cegar-class closures added; flags kept (Sections 4, 6, 7) |
| C 3: expectations too strong; no global rule | Section 1 rewritten; global reachability and partial outcomes (Sections 4, 6) |
| C 4: E21_H before controls are final; reachability waits for all 85 | E21_H after TC and CTL are final; reachability per stratum (Sections 3, 4) |
| C 6a, 6c: setsid without parent-death; uncounted build step | PDEATHSIG, orphan kill at start; xcore_build and xcore_ proof names counted (Section 2) |
| C 6d, 14: record /ephemeral; verify the copy's code in the pool | recorded at the pin; pool checks CODE21 at start and hourly (Sections 2, 4) |
| C 7b: run E21_P20 only where it can complete a stratum | not taken: those rows have undecided residual patterns, so each set is a hit search too (Section 7) |
| C 7c: E21_P20's digest | ledger entry P21.p20sets before it runs (Sections 7, 10) |
| C 9: mA fallback biased | stated as conservative (Section 4) |
| C 11, B 12: E21_H seed; C2_Q3 split | seed named (Section 3); planning21 corrected (11 UNSAT, 3 ALL_REFUTED) |
| C 12, 13: reproducibility; wording | bit-for-bit proof test (Section 11, rehearsal); DIMACS kept; rejected proofs kept; "checked", "audited" (Sections 2, 6, 7) |
| A N1: DIMACS writer trusted | DIMACS read back and its digest compared (Section 2) |
| A N2: CTL pattern count | added (Section 5) |
| A N3: rejected proof | solved again once; proof SHA-256 compared (Section 2) |
| A N4, B 11: build and digest steps not counted | xcore_ names (Section 2) |
| A N5: cegar determinism | comparisons recorded, not halted (Section 5) |
| A N6: Phase 20 closures rely on the rebuild | stated; rebuild checked on every pending row (Section 7) |
| B 11: job identity, final rows, last attempt, recomputed digest, header's scheme and budget | Section 2 |


Review round 2 (draft 2)

| finding | change |
|---|---|
| A S1: a registered default for an unreachable stratum | default skip; a run needs a ledger reason from the hit search and the measured cost (Section 4) |
| A S2, B 4, C 4: rows r14x writes itself; null xcheck_cores; absent keys | ERROR rows exempt; "not null"; "key absent"; an E21 ALL_REFUTED shard row is unclean (Section 5) |
| B 1: a rejected proof then accepted | different proof SHA-256: decided, reported; equal SHA-256: not decided, pool halts for a decision (Section 2) |
| B 2: admitted work not subtracted | admitted term in every gate and in Section 7's admission (Sections 4, 7) |
| C 1: the stratum gate evaluated once | re-evaluated before each later block of the stratum, on its own rows once there are 30 (Section 4) |
| C 2: the shards' cap is static while the pool runs | live-total STOP every 10 minutes; overshoot bound stated (Section 4) |
| C 3: the completion estimates rest on a wrong premise | numbers removed; the evidence stated (Section 1) |
| C 5a: decision semantics once the combined statement is out of reach | strata with h_s = 0 run by default; strata with h_s > 0 skip by default (Section 4) |
| C 5b: C2_Q3 undecided against decided | reported, not halted (Section 5) |
| B 3: Phase 20 stopped for an undecided TC set | only a TC set decided wrongly stops Phase 20 (Section 5) |
| B 5: orphan removal too broad | our processes of the pool's step programs only (Section 2) |
| B 6: E21_H waits for every CTL job | E21_H starts once CTL can no longer become inconclusive (Section 3) |
| A nit 1: statement wording | "outside those excluded by its core clauses and its refuted residual patterns" (Sections 2, 6) |
| A nit 2: the pool's backlog | queue logged hourly; 20 + 12 split when the queue is long (Section 4) |
| A nit 3, C nit: digest recomputation cost | cached by row digest and CODE21 (Section 6) |
| C nits: E21_P20's projection; committed term; numbers of Section 11; load | n x mH; committed replaced by admitted; Section 11 corrected; load stated (Sections 4, 11) |
| B 7: the 14.8 GB measurement | planning21 when it ends (Section 11) |

Review round 3 (draft 3)

| finding | change |
|---|---|
| B (clause), C blocker: a stratum's re-gate counts its own remaining blocks twice | admitted excludes the blocks the gate covers; test added (Sections 4, 8) |
| B, C: the literal 8 in the block-start condition | the pool limit (Section 4) |
| C: a and q stay Q3's after 30 rows | a and u switch to measured shares, q = u (Section 4) |
| B: "finished"; the dropped committed term | finished = shards and jobs ended; unended jobs of a finished block in the admitted term (Section 4) |
| B: waits for the tail pass idle the shards | gates wait for the main pass only; decisions and evaluations for both (Section 4) |
| B: the dry test's wording for E21_H's start | the new start rule (Section 8) |
| A: rows r14x writes itself | ERROR and INTERRUPTED rows exempt from the switch rule (Section 5) |

Review round 4 (draft 4): A APPROVE 9.5, B APPROVE 9.5, C APPROVE 9. Folded into draft 5: the measured u uses (x + 1) / (n + 2)
(A); the later-block decision counts only rows whose jobs have ended in both passes (B).

Code review round 1 (the scripts, after the tests; verdict CHANGES, 0 blockers). Folded into draft 6:

| finding | change |
|---|---|
| X1: Section 7's report, r, the pilot digests | section7 report with r and the pilot's digests; a difference withholds statements (Sections 6, 7) |
| X2, X3, X4: SOLVED against C2_Q3; missing, ERROR and unended sets in h_s and in the undecided count | counted (Sections 4, 6) |
| X5: statements beside Phase 20's vetoes and C2_Q3 mismatches | added to the veto (Section 6) |
| X6, X15: a failed pool restart; a restart under cert/STOP | STOP 'pool restart failed' and a halt; no restart under STOP (Section 4) |
| X7: a sat outcome and Phase 20 | the driver writes the Phase 20 alert (Section 5) |
| X8: a queue that waits for disk or memory forever | the stall rule (Section 4) |
| X9, X26: halt and cap outcomes | halt: requeued with the same attempt; cap: final (Section 2) |
| X11: the self-test | a proof cut short must not verify (Section 2) |
| X12, X16, X17, X18, X20: orphans in the work folder, a stale count file, the digest cache, two pools, the watch counters | fixed in the code; a lock (Section 2) |
| X13: the hourly check | every file of pinned21.sha256 (Section 2) |
| X14: the report before the pool exits | the driver waits for the exit (Section 4) |
| X19: the stratum wait | the stratum's own E21_H rows |
| X22: the join | the record's fields against the row and the pin (Section 2) |
| X23: mU's rows | bulk rows (Section 4) |
| X24: the combined statement | written by hand from the reports (Section 6) |
| X25: test gaps | tests added (Section 8) |
| X10, X21: cpu-file timing; seed none | verified in r14x.py and run_q14.sh; no change |

Code review round 2 (draft 6; every round-1 finding verified resolved; verdict CHANGES, 0 blockers, 3 should, 6 nits). Folded
into draft 7:

| finding | change |
|---|---|
| Y1: no unit test of the requeue after a halt | synth: halt at attempt 1, a halt after a limit, halt records around a rejection (pool and join) (Section 8) |
| Y2: real21.out made with an older t21_synth.py | every test rerun on the final files before the pin |
| Y3: the audit clause counted jobs never run | selected, run and not-run counts; the clause's second form (Sections 6, 7) |
| Y4: a Section 7 job waiting for sec7.json counted as a stall | not a stall (Section 4) |
| Y5: the registered clause text | both forms quoted (Section 6) |
| Y6: the start-up kill left no trace | each kill logged; other programs alerted (Section 2) |
| Y7: unpinned inputs | the rehearsal pools' cpu.json, the pilot's plan.json and build.json pinned (Section 10) |
| Y8: no restart after END | POOL_DONE; the driver restarts a pool that exits without it (Section 4) |
| Y9: the rehearsal's re-solve | limits, parent-death signal, proof removed if interrupted, inputs checked (Section 9) |

Code review round 3 (draft 7; Y1 to Y9 verified resolved; verdict CHANGES, 0 blockers, 2 should, 2 nits). Folded into
draft 8:

| finding | change |
|---|---|
| Z1: the dry check of the wait after END read another tree | the check moved next to its run; it also requires POOL_DONE |
| Z2: a Section 7 limit that cannot be refreshed left the driver waiting | two failed refreshes in a row: an alert and a halt (Section 7); dry D14i |
| Z3: a pool that exits at every start was restarted without limit | at most 4 starts within 1 h, then an alert and a halt (Section 4); dry D14j |
| Z4: the scope of the pinned build.json files | the pilot's folder is frozen; the 17 files are those read (Section 10) |

Code review round 4 (draft 8; Z1 to Z3 verified resolved, Z4 accepted on the node evidence reported; verdict CHANGES, 0
blockers, 1 should, 1 nit). Folded into draft 9:

| finding | change |
|---|---|
| W1: the driver's main loops ran the 10-minute and hourly rounds once per 50 min and 5 h (counted per call, not per time) | the rounds are timed (every 10 min and every hour, whatever the caller's sleep); dry D14k |
| W2: the restart limit was not named in the log and the STOP | named |

Code review round 5 (draft 9; static review): verdict APPROVE, no new finding. Over the five rounds the code reviewer
raised 41 findings (X1 to X26, Y1 to Y9, Z1 to Z4, W1 and W2), none of them blocking and none on the path by which a
proof record counts as checked.

## 13. Registered text of patch21.py

The four replacements, old text then new text, as patch21.py holds them (each old text occurs once in the pinned r14c.py):

P1, after `XCORE_TIMEOUT = 43200 ...`:
    P21_PENDING = os.environ.get("P21_CERT_PENDING") == "1"   # Phase 21: no second solver; cert21.py certifies the row

P2, in close_set_c, `    if e["state"] == "EXHAUSTED" and e["cores"]:` becomes:
    pending = P21_PENDING and e["state"] == "EXHAUSTED" and bool(e["cores"] or e["residual"])   # Phase 21
    if e["state"] == "EXHAUSTED" and e["cores"] and not pending:

P3, before close_set_c's final `return row(status=status, ...)`, which gains `, **extra` as its last argument:
    extra = {}
    if pending:                                           # Phase 21: the row carries what cert21.py needs
        extra = dict(cores_list=e["cores"], residual_list=e["residual"], xcheck_skipped=True)
        if status == "ALL_REFUTED":
            extra.update(reason="certificate_pending", status_if_certified="ALL_REFUTED")
            status = "UNDECIDED"

P4, in close_set_c's row(), before `return kw`:
        if P21_PENDING:                                   # Phase 21: every row of close_set_c records the switch
            kw["p21_switch"] = True

## 14. Amendment 2 (7 December 2026): the split between shards and pool after Phase 20

Amendment 1 (a higher ceiling of our processes, drafted on 3 December) was withdrawn before installation (ledger entry 637;
campaign/phase21_cert/amend1_withdrawn/); none of its text is in force.

Reason. The pool, not the shards, now sets the end of the phase. By 18:00 UTC on 7 December the pool had checked 275 jobs (the
bulk jobs of E21_S42 and E21_S41 about 1.0 CPU-h each, proofs about 7 GB and at most 21 GB), at about 0.75 jobs per pool slot
and hour, with about 90 jobs queued; about 43 % of the bulk rows so far are pending (E21_S42 34 of 75, E21_S41 230 of 540).
About 4,400 sets remain in E21_S40a to E21_S39f. At that share and rate the pool has about 1,900 more jobs and Section 7 before
it, about 3,200 slot-hours, against about 2,600 slot-hours of shards. At the registered split after Phase 20 (W 80 and 16 pool
jobs, or 72 and 24 with a long queue) the shards would end about 2.5 days after Phase 20 and the pool about 5.5 days after it,
with most of our 96 processes idle for the last 3 days; the phase would end about 13 to 14 December. These figures use the
rates measured so far and are estimates.

Change. After Phase 20 ends, W = min(56, sets) and at most 40 pool jobs, also when the pool's queue holds more than twice the
pool limit (the long-queue split becomes the same, 56 and 40). The ceiling of 96 of our processes, its counting, the block-start
rule and the split while Phase 20 runs (24 and 8, or 20 and 12) are unchanged. So that 40 main-pass jobs can run, the bound on
the reservations of running jobs (Section 4, Disk) rises from 3 TB to 4 TB; the free-space floor (1 TB of /ephemeral less the
unused reservations) and the watchdog (0.75 TB) are unchanged, and a proof is still deleted after its check, so the disk in use
stays near the sum of the running proofs. Sections 4 and 8 (the dry test's W, pool and disk checks) are read with these
numbers. One defect is mended at the same time: the driver started the pool without closing the descriptor of its lock
(driver21.lock), so a pool started by the driver's main shell held the lock and a driver could not start again while that pool
lived, as happened on 6 December (ledger entry 637); the pool is now started with that descriptor closed, as the watcher and
run_q14.sh already were (dry check D22). Nothing else changes.

Disk at 40 jobs. The start rule reduces to F0 - (n + 1) x 100 GB >= 1 TB, where F0 is the free space of /ephemeral plus the
sizes of the running proofs and n the running main-pass jobs, so 40 main-pass jobs need F0 of at least 5.0 TB (about 5.1 TB
now). A running tail-pass job reserves 300 GB, the place of three main-pass jobs, so with 4 tail jobs at most 28 main-pass jobs
fit under 4 TB. Our own proofs cannot set off the watchdog (the free space stays at least F0 less the reservations, 1 TB or
more) unless other use of /ephemeral grows. A pool held below 40 jobs by these rules is the disk rule working, not a fault.

Unchanged: the sets, blocks, order, budgets and seeds; every per-set and per-job limit; the cap of 8,000 CPU-h and its
amendment rule; the gates, decisions, controls, statements and reports. Blocks keep the W of their headers, so a block started
before the installation keeps its W. The driver writes the pool limit at its start, at every gate and at every block start, so
the new pool limit applies from the driver's restart.

Effect on results. Our processes stay at most 96, about the node's 104 physical cores (Section 4 and ledger entry 637), so the
load on each process does not rise; only the order in which shard work and pool work are done changes, and no row can change
status because of the change. The projections and gates take the new W and pool limit as their arguments. The reserve,
W x max(4 h, the shards' 95th percentile) + pool x max(2 h, the pool's 95th percentile) + 4 x 30 h, falls by at least 48 h
against 80 and 16 and by at least 32 h against 72 and 24, unless the pool's 95th percentile exceeds the shards' by more than
2 h. The driver is started as on 6 December, under nice 19, so the shards' priority does not change.

Procedure. The driver is stopped at a block boundary after Phase 20 has ended, after the boundary's clean check and report.
Planned: once Phase 20 has ended, the driver reaches E21_P20 after E21_S40a's clean check and report and halts there by itself,
because E21_P20's digest is not yet in the ledger (Section 7); if Phase 20 has not ended by then, the driver is stopped while it
waits for the pool before E21_S40b (SIGKILL of the process named in the last 'driver start pid=' line of driver21.log and of its
watcher). In either case the operator first checks that E21_S40a's clean check and report have run, and that no later block
(E21_P20, E21_S40b) has a shard file or a running process. The operator then writes cert/STOP, so that the pool starts no job; when the pool has exited, or 30 minutes after cert/STOP by stopping the pool (a job so
ended has no record and runs again from the start, as the restart rule of Section 2 provides), the first pin and the replaced
files are kept in pin_v1/ and the amended p21_driver.sh, cert21.py, t21_dry.sh and this file are installed. No pinned file
changes while a pool runs, because the pool checks pinned21.sha256 every hour. tests/dry21.out, tests/synth21.out and
tests/cert21.out are run again on the installed files; pinned21.sha256 is written again from the first pin's file list, with
the checks of pin21.sh other than those that the phase has not started (pin21.sh refuses once sets21 exists); cert/STOP is
removed and the driver is started again, which starts the pool. The code reviewer reviews the change before it is installed; a
ledger entry (PREREG21.amend2) records the old and new digests and the stop and restart times.
