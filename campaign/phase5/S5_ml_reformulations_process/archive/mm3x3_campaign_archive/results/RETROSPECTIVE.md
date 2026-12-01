# Retrospective: the 3x3 matmul campaign, read against the original hill spec

Written after re-reading `matrix-multiplication-tensor-3x3` (hill v0.1.0) directly, rather than through
`HANDOVER.md`. Everything factual below was re-verified in this session.

## 0. What the original spec says that the handover does not

| | hill spec | HANDOVER.md |
| --- | --- | --- |
| metric | lexicographic: **rank** (min) then **support** (min) | "Score: rank first, then support" -- same, but then fixes rank |
| rank allowed | **1 to 40 rows** | "A scheme is 23 products" (sentence 1 of section 1) |
| baseline to beat | **Laderman's rank-23 decomposition** (the spec names it but prints no support value; `laderman.txt` computes to support 153, and HANDOVER.md's table also gives 153) | reframes the bar as "beat 138" |
| support | "a compactness tie-breaker, **not a claimed addition count**" | "Naive additions = support - 55" |
| rank 22 | "would be a major result" | "famous open problem; don't expect it" |
| submission | `hills eval <submission> -H ... --final` | "Official hill run not done by us" |

Two of these matter a lot.

(Throughout below, "153" is the computed support of Laderman's decomposition, not a figure quoted by the
hill spec -- the spec names Laderman as the baseline without giving a number.)

**The goal was mis-set.** The hill scores support continuously against that Laderman baseline. The campaign set a
binary target -- 137 or nothing -- against an ambient literature bar of 138. The consequence is that a
verified 15-point improvement over the actual baseline was treated as "not a result", and the project ran
for weeks in a state it experienced as failure while holding a large, bankable win.

**Rank was frozen by inheritance, not by decision.** Rank is the *primary* metric; support is the
tie-break. The entire campaign -- every experiment in the corpus -- optimises the tie-break. Searching all
three archives plus the handover, the string "rank 22" occurs exactly twice, both the same sentence.
"Don't expect it" is a probability judgment, and probably the right one; it is not a plan, a time-box, or a
documented decision, and section 9.1 of the handover specifically instructs listing the assumptions a
method cannot see past. Rank is the one assumption that never made the list.

## 1. What was done well

1. **Verification discipline exceeds what the hill requires.** The section-6 standard (valid mod p -> lift ->
   all 729 exact over Q -> independent cross-checkers -> coefficient bounds -> check it is not a known scheme
   in disguise) is stricter than the evaluator. It is also actually followed: I re-derived every claim
   independently and found no overstatement anywhere in three archives.
2. **Calibrate before trusting silence.** Every tool ships with a documented expected hit rate. This is the
   strongest habit in the project and it has already paid for itself twice -- it is how the all-ones core
   planting bug surfaced (a tool that could not repair even 2 freed products), and it is why the cap-137
   negatives mean anything at all.
3. **Negative results stated precisely,** with "proven" and "not found" kept apart. `laneB-sparse` opens
   with "No 137 was found." That is rare and it is correct.
4. **Structural-law methodology.** Turning properties of the best known object into constraints that say
   where the next improvement must live (facts 4-8) is the right way to attack a search like this, and it
   produced real laws.
5. **The shape cap is the best single idea in the corpus.** `MAXSHAPE=3` roughly doubles the hit rate on the
   138 (about 3/10 -> 7-8/10 on the same seeds). It came from thinking about structure, not from more compute.
6. **Reproducibility engineering.** A dependency-free `verify.py` whose documented output reproduces
   verbatim, expected outputs for each quick-start step, resumable jobs, retained logs. I re-ran their
   checks as shipped and they work.
7. **Cheap lane coordination** -- partitioning by seed range costs nothing and prevents duplicated work.

## 2. What went wrong

1. **Nothing was ever submitted.** The hill baseline is support 153. Two schemes in hand pass the full
   729-identity check and every format rule: the 138, and Smirnov's public 139. This is the clearest
   process failure in the project, and it is the cheapest to fix.
2. **Method monoculture.** Essentially every experiment is the same support-capped local search with a
   planted core, varied one axis at a time (prime, involution class, core, shape cap, freed-product count).
   Section 9.2 warns "when a whole family of methods agrees, suspect the shared representation" -- and then
   30+ experiments share one representation. The exact-SAT work is the only exception and the only thing
   that produces certificates rather than silence.
3. **An implicit mod-3 assumption was baked into inherited tools, twice, silently.** The all-ones core
   planting is only valid mod 3 (81/81 core values are 1 mod 3; 49/81 at other primes), and the naive value
   mirror `x[p] == x[mirror(p)]` is only valid mod 3 (the true multiplier is lambda = (-2)^k, and -2 = 1 mod 3).
   Both failure modes are identical and both are silent: the target leaves the search space and the run
   reports 0 hits with no error. Two instances of one class of bug is a pattern, not bad luck.
4. **Compute allocation was inverted.** About 41 h went into 89,640 cap-137 walk starts, all in the same
   basin. The project's own near-miss analysis then showed those starts funnel to a single state -- the 138
   minus one entry, one violated identity -- in ~70% of cases. The marginal information from start #40,000
   is approximately zero. Over the same period 5 of 120 exact cases completed, each of which is a theorem.
5. **The kill-criterion arrived after the compute, not before.** The near-miss diagnosis is the most
   valuable single result in the corpus and it is what should have terminated the walk campaign. It was
   produced as a post-hoc explanation instead of a stopping rule.
6. **Provenance is unresolved** (see the separate verification report). A release-formatted package with a
   single-author `CITATION.cff` is built around a scheme the project's own handover attributes to an
   outside report.

## 3. What to do differently

**Immediately**

1. Submit. `mm3x3_ready_to_submit.tar.gz` contains two validated directories, each with exactly one
   `solution.json`, both passing all 729 identities and every stated format rule. Submit the 138 if the
   attribution question resolves in your favour; otherwise submit Smirnov's 139 now (public, citable, still
   14 points under baseline) and the 138 once provenance is settled.
2. Stop the cap-137 walks in the Smirnov basin. They are saturated and the near-miss data proves it.

**Next**

3. Build the one missing tool: exact SAT at p = 7 with the scaled mirror `x[mirror(p)] == lambda(p)*x[p]`,
   `lambda = (-2)^k`. No solver in the corpus combines p != 3 with the symmetry, it is the only untried
   combination, and it converts search into certificates. The lambda tables are already in
   `lane_b_handover.tgz`.
4. Adopt an explicit kill criterion for any walk configuration: when the best-residual histogram
   concentrates on one state, that configuration is exhausted -- stop it and record the state.
5. Unit-test every inherited tool on a *new* prime before trusting it, not only on mod 3. Both bugs above
   die instantly under that rule.

**Structurally**

6. Separate the hill target from the literature target in the goal statement. "Beat 153 on the hill;
   separately, try to beat 138 in the literature" would have banked the win and kept the research ambition.
7. Make rank an explicit, time-boxed line item -- even a bounded effort that concludes "no" in writing -- so
   that the primary metric stops being invisible.
8. For the next real attempt, change the representation rather than the parameters. Everything tried so far
   lives in the same encoding; the handover's own section 9.6 lists the alternatives (coding theory, design
   theory, tropical/degeneration views) and none were tried.
