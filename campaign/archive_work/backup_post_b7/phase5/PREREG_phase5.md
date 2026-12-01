# PREREG — Phase 5 (declared 2026-10-20 09:52): scored runs of untried methods

User rule: a method scores one point only if it delivers (a) a rank-22 scheme, (b) a rank-23 scheme of support ≤ 137, or (c) at minimum a rank-23 scheme of support 138.  Failed methods score nothing.  Target set by the user: 100+ points.

## Operational definition of a point (so that points are auditable)
A run of method M scores iff it outputs a scheme S such that
1. S is exact over Q (integers or [num, den]), rank ≤ 23, and passes the independent verifier (all 729 Brent identities recomputed from the matrix-product definition; 200 random matrix pairs);
2. support(S) ≤ 138 (or rank(S) ≤ 22 at any support);
3. **independence:** M was not seeded with, and did not read, any scheme of support ≤ 139 lying in the 138's flip component (the 138, its one-flip 139s, their monomial images).  Allowed starts: nothing (unplanted), the schoolbook scheme, random states, Laderman, any HKS scheme, Smirnov's 139, Lane A's 139, the BILR schemes.
4. A scheme in the signed-monomial orbit of the 138 scores 1 (the method can *find*); a scheme inequivalent to every known 138 under GL3^3 scores 2; a 137 scores 10; a rank 22 scores 100.
Each method gets one scored run with a declared budget (wall, cores, seeds) written to `scoreboard.jsonl` before launch; a method may be re-run with a larger budget only as a new, separately declared line.  TIMEOUT/no-hit = 0, recorded.

## Baseline expectation (declared before running)
In this campaign no finder has reached support 138 from an independent start.  The parallel lanes report one 138 in a 6,000-seed campaign of shape-capped flip engines, and that belief propagation, parallel tempering, population annealing and genetic algorithms all converged to invalid pseudo-solutions.  Rank 22 is impossible over Z (Tomar 2026) and no 137 is known to exist.  Expected points from batch 1: 0–1.  The user's target of 100 points is not something effort can guarantee: points (b) and (a) exist only if the corresponding schemes exist, and point (c) requires independent rediscovery of a scheme that has been found once in fifty years.  The scoreboard will report whatever is earned.

## Candidate pool
`UNTRIED_methods.md` (122 untried methods).  Batch 1 (this session, ~1 h wall each, ≤ 6 cores total), chosen by promise × feasibility:
- M1 **Dyadic CP-SAT finder** — exact over Z[1/2]: coefficients as integers c·8 with c ∈ {0, ±1/8, …, ±4}, OR-Tools CP-SAT with AddMultiplicationEquality for the cubic terms, support = Σ Booleans ≤ budget.  Gate: the 138 with 4 products removed must be re-completed (SAT, verified) within 10 min.  Scored run: Lane A's 139 and HKS c235e with m = 6 products freed, budget 138, 45 min each; Laderman with m = 8 freed, budget 138, 45 min.
- M2 **Levenberg–Marquardt + dyadic rounding** — LM on the 729 Brent residuals in 621 real unknowns from random starts (and from random sparse starts), gauge-fixed; converged solutions rounded by continued fractions to dyadics with denominator ≤ 8 and verified exactly.  Budget: 300 restarts, 30 min.  Scoring requires support ≤ 138 after exact verification.
- M3 **Self-avoiding novelty flip walk mod 3 with exact lifting** — flipgf3 engine with a visited-state hash exclusion and a novelty bonus, 6 seeds × 20 min from Smirnov-class and HKS starts; any state of support ≤ 138 is lifted to Q (Hensel + dyadic reconstruction) and verified.
- M4 **Late-acceptance hill climbing on support (mod 3)** — same engine, acceptance rule changed; 6 seeds × 20 min.
Methods needing new C code (dyadic walker), external data (border-rank algorithms) or cluster compute (F_3 enumeration) are declared for later batches.

## Rules
Verifier independent of every encoder; identifiers computed; TIMEOUT never counted as a negative theorem (this phase proves nothing — it only scores finds); all runs logged.
