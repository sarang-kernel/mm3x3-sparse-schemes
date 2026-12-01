# Verification report: three uploaded archives

Scope: independent verification of `laneB_merged_kit.tgz`, `laneB-sparse-3x3-matmul.zip` and
`mm3x3-rank23-support138-v1.0.0.tgz`. Every scheme file in all three was re-verified from first
principles (fresh Brent-identity code over exact rationals), and every numerically checkable claim
in their documentation was re-run.

## Headline

**These are not three results. They are one result -- the already-known support-138 scheme -- in three
different packagings.** No archive contains a 137, and none of them claims to.

The exact 138 appears three times, and in all three places it is **byte-identical** to the
`data/best138_solution.json` that came in the original handover bundle -- identical coefficient by
coefficient, not merely equivalent up to symmetry:

| file | identical to the original bundle's 138 |
| --- | --- |
| `laneB-sparse/data/best138_solution.json` | yes |
| `mm3x3/scheme/scheme138_exact.json` | yes |
| `mm3x3/search/data/ours138_exact.json` | yes |

Every mod-p scheme file in the archives is that same scheme reduced (checked as a multiset of
rank-one product tensors, which is invariant to product order and to the rescaling gauge):
`ours138_mod{3,5,7}.txt`, `gf3bbsym_s138.txt`, `gf5lns_s138_1_{0,1}.txt` -- all the known 138.

The 12 walk-hit scheme files at support 138 fall into 2 distinct mod-3 fingerprints, which initially
looks like a second family and contradicts the handover's "every hit is the same 138". It is not:
both fingerprints lie in the known 138's orbit under the 1296-element monomial symmetry group
(elements #1262 and #1147). They are the same scheme in two different bases. Incidentally the orbit
has 648 distinct fingerprints, so the 138's stabiliser in that group has order exactly 2 -- the
mirror is its only monomial symmetry, confirming fact 4 from the other side.

## Claims re-run, all reproducing

| claim (source) | result |
| --- | --- |
| rank 23, support 138, 0/729 Brent identities violated over Q | confirmed, all 3 copies |
| `U 47 + V 47 + W 44 = 138` (mm3x3 README) | exact |
| 13 coefficients, all +/-2^k with -3 <= k <= 3 (mm3x3 README) | exact |
| the 138 mod 3 is mirror-symmetric | confirmed |
| their standalone `verify.py` | reproduces its documented output verbatim |
| `t3.py` self-tests | pass |
| near-miss: deleting product 3's W entry 8 (1-based) leaves support 137, still mirror-symmetric, exactly 1 identity wrong, "identity 115" | **exact** -- 1 identity wrong, at cell (1,3,7), and 81*1 + 9*3 + 7 = 115 |
| `b1_sweep.py`: min support over a single-sided GL3(F3) sweep is 138, attained only by the 48 monomial matrices, next-lowest 153 | reproduced (see nuance below) |
| `gf3bbsym.py 138 "18,21"` -> SAT; `137 "18,21"` -> UNSAT | SAT in 2 s; UNSAT in 4 s |
| `gfplns.py 5 ... 138` -> SAT; `... 137` -> UNSAT | 2/2 SAT at 138; UNSAT at 137 |
| mode C 34,380 and mode D 55,260 cap-137 starts, 0 hits (`summary.tsv`) | arithmetic checks: 1719*20 and 2763*20; 0 hits |
| mode C ends 1 identity short in ~70% of sampled starts | 1198/1719 = 69.7% |
| exact proof: cases 0,1,2,3,5 of 120 UNSAT, 3.3-14.8 h each | the 5 JSONs and the log agree |
| 565 mirror-compatible core orbits, Smirnov's is A_419 | 565 `A_*.txt` files present, A_419 exists |

I found no arithmetic or logical error in any of the three archives. The documentation is unusually
careful: the mm3x3 README explicitly separates "support" from the addition-count metric that recent
papers optimise (60 -> 52 for rank 23) and warns the two are not interchangeable, which is the right
caveat and the one most likely to be missed by a reader comparing records.

**One nuance, not an error.** The quick-start line "next-lowest 153/148" holds for sides P and Q.
For Smirnov's 139 on side R the next-lowest is **143**, not 148. The summary line is side-dependent;
the conclusion (basis change cannot sparsify) is unaffected.

**Unverifiable from the archives** (stated in the mm3x3 README as earlier work, explicitly "not
packaged here"): the exhaustive GL(3,3)^3 gauge-orbit minimality scan, the ~20,300 screened cores,
the convex/combinatorial relaxations, and the real-number continuation from 4,812 published schemes.
These may well be correct; there is simply nothing in the uploads to check them against.

## What is genuinely new in these archives

Relative to the original handover bundle, the substantive additions are methodological, not a better
scheme:

1. **Shape cap** (`MAXSHAPE=k`, `walk6s.c` / `walk5s.c`): no factor of any product may exceed k
   nonzeros. At k=3 this raises the hit rate on the 138 from about 3/10 to 7-8/10 on the same seeds.
   That is the single biggest search-efficiency gain in the corpus.
2. **Complete core enumeration**: 5,940 mirror-compatible "structure A" cores reduced to 565 orbits,
   with Smirnov's identified as A_419. This closes the gap I flagged last session, where the evidence
   against alternative configurations was only 2 sampled cores deep.
3. **Non-perfect-pairing cores** (`cores_S.py`) and **cyclic Z3 cores** (`cyclic.py`, 44 orbits) --
   concrete starting points for the two leads that previously had none.
4. **Arbitrary orbit map** in `walk6.c`, so any involution (or the cyclic map) can drive the walk.
5. **Near-miss diagnosis**: the cap-137 failures are not a diffuse search problem. In ~70% of starts
   the walk ends on exactly one violated identity, and that state is provably the 138 minus one
   entry. Mode E shows banning any single mirror orbit of the 138's entries drops even cap-138 to
   0/30. The search is funnelling into the 138 and nowhere else.

## The one gap still open

**No exact solver in the corpus combines a prime p != 3 with the mirror symmetry.** The coverage is:

| solver | exact | general p | mirror symmetry |
| --- | --- | --- | --- |
| `gf3bbsym.py` | yes | no (mod 3) | yes |
| `symsat3.py` | yes | no (mod 3, values in {0,1,2}) | yes |
| `gfplns.py` | yes | yes | no |

This matters because of last session's result: the 138's mirror symmetry is only a **zero-pattern**
symmetry over Q. Its exact-value symmetry holds solely mod 3, because the true symmetry is the mirror
composed with a diagonal basis change whose multiplier is lambda(p) = (-2)^k, and -2 = 1 (mod 3).
So a symmetric solver at p != 3 must enforce `x[mirror(p)] == lambda(p) * x[p]`, not
`x[mirror(p)] == x[p]`. Enforcing the naive version at p != 3 excludes the 138 and everything near
it -- the search space is empty and the run returns 0 with no error, the same failure mode as the
all-ones core planting.

Building that solver (generalise `gf3bbsym.py` to p=7 with the lambda table) remains the highest-value
next step, and it is the one recommendation from last session that these archives do not yet act on.
The lambda tables are in `lane_b_handover.tgz` from the previous session.

## Provenance -- worth resolving before publishing

The `mm3x3-rank23-support138` package is formatted for release: a `CITATION.cff` naming a single
author, an MIT `LICENSE`, a `CHANGELOG`, and a README stating "To our knowledge the previous lowest
published support for rank 23 was 139 (Smirnov, 2013)" and "cite this repository if you use it".

The project's own inherited `HANDOVER.md` -- preserved inside the laneB-sparse archive -- describes
this same 138 differently: "Reproduced independently by Lane A from a friend's report
(C. Sharma et al., Sep 30 2026)."

Searching all three archives, the only mentions of that source are the two inside the inherited
`HANDOVER.md`. The release package itself credits Smirnov, Laderman and Heule-Kauers-Seidl, but does
not mention the reported origin of the scheme it is built around, and the scheme in it is
byte-identical to the one the handover attributes to that report.

I cannot tell from these files what the actual relationship is -- whether that report is yours, a
collaborator's, or an independent group's, and whether it is public. But as the archive currently
reads, a reader would conclude the 138 originated here. That is worth settling before any public
release, and it is a question only you can answer.
