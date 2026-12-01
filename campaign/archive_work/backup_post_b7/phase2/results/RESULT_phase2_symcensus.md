# RESULT (phase 2, job 08 reframed): symmetry census of the published rank-23 schemes (mod 3, signed monomial group)

Run folder: `Documents\mm3x3-sweeps\phase2\symcensus\` (`symcensus.py`, `symcensus.jsonl`, 17380 records: the 17,376 Heule–Kauers–Seidl schemes as published, plus the 138, Smirnov's 139, the C01 144 and the flip-graph 143).

## Why reframed
The pre-registered job 08 ("other involutions: symmetric SAT around the 138 for every involution class") presupposes a scheme invariant under the involution to search around.  The 138 is invariant only under its mirror (checked below: stabiliser of order 2), and the earlier lane's other-class experiments (16 configurations × 20 capped-walk seeds from planted equivariant cores, cap 139, 0 hits; `LANE_B_REPORT.md`) had no symmetric starting schemes either.  The missing datum was therefore: **which known schemes have any symmetry at all?**  That is what this job measures.

## Method
For each scheme S (mod 3), the stabiliser in the signed monomial group G = (signed permutation matrices)^3 ⋊ S3 of order 663,552, acting on products up to per-product rescaling.  Implementation: the 1,296 unsigned elements (P,Q,R permutations × 6 role maps, each verified to preserve validity: all 1,296 elements map both Smirnov's 139 and the 138 to valid mod-3 schemes, 0 failures; the precomputed coordinate-permutation table agrees with the direct transform for all 1,296 elements on the 138. An earlier draft of this document quoted the exhaustive figure when only a 1-in-5 sample had been run; the full check was run afterwards and is the figure reported here) act as coordinate permutations (precomputed); candidates are filtered by the support-pattern multiset, then the 256 distinct sign actions (diagonal torus mod 3) are tried for an exact match of normalised rank-one codes.  Positive control: the 138's mirror is found (stabiliser order 2, element (role 4, P=1, Q=5, R=1), no sign twist).

## Results
| stabiliser order | schemes |
|---|---|
| 1 | 17376 |
| 2 | 2 |
| 3 | 2 |

The schemes with a non-trivial stabiliser:

| scheme | support | stabiliser | type |
|---|---|---|---|
| `ours138_mod3` | 138 | 2 | mirror (transpose-type) |
| `13a2b2d2j4n/i15w207c35eh-000` | 150 | 3 | Z3 cyclic (roles u→v→w) |
| `classic/laderman` | 153 | 2 | index permutation, roles fixed |
| `13a2b2d2j4n/i15w213c27fg-000` | 153 | 3 | Z3 cyclic (roles u→v→w) |

Smirnov's 139 as published, the C01 144 and the flip-graph 143 have trivial stabilisers in this group.  The two cyclic HKS schemes (supports 150 and 153) are the BILR `twofix` and `lad` decompositions (§6.14 of the report), i.e. the collection contains no cyclic scheme beyond those already analysed; Laderman's scheme has an order-2 index symmetry.

## Interpretation and limits
- Within their published coordinate frames, essentially none of the 17,376 schemes is monomially symmetric; symmetry under a general change of basis (GL3(F3)^3-conjugate involutions) is **not** detected by this census — Smirnov's 139 is known to be mirror-symmetric in the frame in which the 138 was built, yet has trivial stabiliser as published, which shows the gap.  A conjugation-invariant census would need canonical forms under a group of order ≈ 10^12 and was not attempted.
- Consequence for job 08: there is no symmetric scheme of support < 150 in the collection, outside Smirnov's mirror class, to seed a symmetric neighbourhood search from.  The symmetric exact searches of this campaign (mirror: §6.2, jobs 04/05/07; cyclic: §6.14, job 01/09) therefore already cover every symmetry class for which a low-support symmetric scheme is known.
