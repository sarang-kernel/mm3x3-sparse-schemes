# MERGE REPORT — two externally supplied research archives (received 18 Oct 2026)

Files merged verbatim into `external/`:

| archive | sha256 | entries | described as |
|---|---|---|---|
| `sparse3x3_research_archive.zip` | `ebd4536655256e50d4a703b59ba40b78849393a6da3d48cc0fa28eef5bacf4a7` | 1,127 | "Lane B / B2" phase of 2–4 Oct 2026: shape law, shape-capped walks (walk4s/walk5s), 6,000-seed cap-137 campaign, 111-scheme harvest, pseudo-solutions, relax-and-tighten walker, with the parallel Lane B repository (`lane_b2/`) and a 12-page paper |
| `laneB1-sparse3x3-research-archive.zip` | `c2d883048a85c7a3762e2fcc2ccedfb3b26a2fef1a0ab281bc9e5acb26a6eda2` | 2,318 | "Lane B1" archive, status 14 Oct 2026 plus addenda of 15–16 Oct (wider run) and 17–18 Oct (rank 22): basis-change sweep, planted cores, exact symmetric SAT, GF(5) checks, deformation analysis, rank-24 forced walks, smaller-format ladder, verification of the parallel session |

Their top-level reports are copied to `external/*_docs/` for reading without unpacking.  Nothing inside the zips was altered.

## 1. Scheme files: independent re-verification
Every text file that parses as a scheme (`n` then `n` rows of 27 integers) and every `*solution*.json` was re-checked here against all 729 Brent identities, exactly over Q first, then mod 3/5/7/2 (`external/scheme_verification.json`, 238 files):

| archive | exact over Q | valid mod 3 only | valid mod 5 | valid mod 7 | valid mod 2 | not a valid 3×3 scheme |
|---|---|---|---|---|---|---|
| sparse3x3 | 15 | 146 | 3 | 1 | 0 | 13 |
| laneB1 | 7 | 14 | 4 | 1 | 3 | 31 |

Every "not valid" file is one of: a symmetry map or pattern table that merely looks like a scheme (`mirror_map.txt`, `cyc_map.txt`, `k3_patterns.txt`, `map_c*_s*.txt`), a smaller-format scheme (`small_22*`, ⟨2,2,2⟩/⟨2,2,3⟩/⟨2,2,4⟩, not checked against the 3×3 tensor here), a multi-prime start file (`start*_modP.txt`), a calibration dump, or a file the archive itself labels a pseudo-solution (`bpdec_*`, `reinbest_*`: belief-propagation states with 3–356 violated identities).  **No file claimed valid failed verification.**  Supports among the valid rank-23 schemes: 138 (114 files, all the known 138 or its mod-p reductions), 139 (70 files), 150 and 153 (cyclic/Laderman).  **No scheme below 138 in either archive**, consistent with both archives' own statements.

## 2. Claims cross-checked here
| claim (archive, section) | check performed here | outcome |
|---|---|---|
| sparse3x3: harvest at cap 139 contains a "new 139" (two labellings) distinct from the 138 | product-sharing mod 3 with the 138 in the common frame | `new139.txt` shares 21 of 23 products with the 138: it is the 138 after one flip (two products rewritten), as laneB1 §6.14 states; valid mod 3, not exact with ±1 coefficients (it lifts with the 138's 2-power coefficients) |
| laneB1 §6.14: "139b is literally the mirror image of 139a" (the two harvest labellings) | mirror map applied to `new139.txt`, compared with `new139_b_smirnov_neighbour.txt` | the statement concerns the two *harvest* labellings (classes of 25 and 22 files), which is consistent with the harvest files; it does **not** apply to the later relax-walker scheme `new139_b_smirnov_neighbour.txt`, whose mirror image shares 0 products with it.  The two "139b" names denote different objects; recorded here to avoid confusion |
| sparse3x3: `new139_b_smirnov_neighbour.txt` is a new ±1 scheme at support 139 near Smirnov's | exact check; best alignment over the 663,552-element signed-monomial group against Smirnov's 139, the 138 and the three support-139 schemes of the Heule–Kauers–Seidl collection | exact over Q with ±1, support 139; shares 17/23 with Smirnov's 139 at best (so not a monomial image of it); **identical (23/23) up to the monomial group to the published HKS scheme `11a3b3d2j4n/i41w163c235e-000`** — not new.  (The third HKS 139, `…c367g-000`, is Smirnov's up to the same group.) |
| handover: "Lane A's 139" (`ours139.txt`) is Smirnov's 139 | same alignment | shares at most 17/23 with Smirnov's and 18/23 with `c235e`: **a third 139, inequivalent to both under the signed monomial group**.  Equivalence under the full GL3(F3)^3 group (general basis change) was not tested, so it may still be a basis-changed image of a published scheme |
| laneB1 §6.6/6.8: all 45 mirror-symmetric two-pair rebuilds of the 138 UNSAT at 137 mod 3 with the shape cap | 5 random cases rerun with this campaign's `gfpbbsym.py` (p = 3, λ ≡ 1, MAXSHAPE = 3) | 4/4 that finished are UNSAT (160–495 s with our slower encoder; theirs reports 3–32 s with gauge fixing); 1 exceeded the 560 s check limit.  Consistent.  Note the campaign's own phase 2 proved 21 of these 45 **without** the shape cap at p = 5 (`RESULT_phase2_sym_k2.md`) |
| laneB1 §6.7: 13 random four-product neighbourhoods of the 138 have no 137 over GF(5) | subsumed | this campaign proved all 8,855 four-subsets (and all 33,649 five-subsets) UNSAT at 137 mod 5 |
| laneB1 §6.10–6.11: the 138's deformation degenerates at both ends; no coefficient of Smirnov's 139 can be removed within its 3-dim family (numerical, local) | independent computation in phase 2 (`RESULT_phase2_idea3_deformation.md`) | agrees: 1 zero-preserving direction at the 138, 3 at the 139 (exact ranks); asymptotic vanishing with divergence after gauge minimisation; Smirnov-family descent degenerates |
| laneB1 §13.1: five involution classes, 20 planted structures, 0 hits at cap 139 | compared with this campaign's symmetry census (`RESULT_phase2_symcensus.md`) | consistent: the class table matches the one derived in this campaign's Lane B session (sizes 9/27/27/18/54); the census adds that no published scheme is symmetric under any class other than the mirror and the cyclic Z3 |
| laneB1 §13.3: 55 of 60 random 5–6-product sets of the 138 UNSAT at 137 (shape law, mod 3) | subsumed for size 5 | all 33,649 five-subsets are UNSAT mod 3 without the shape law; the 6-product sets are new data points consistent with phase 2's four proven 6-product neighbourhoods |
| laneB1 §14: symmetric rank-22 over GF(2): S3-symmetric 89/100 orbit types UNSAT, involution classes 3/4 with 0 or 2 self-mapped products UNSAT | **not re-run** (the solver `s3rank.py`/CryptoMiniSat stack was not reproduced here) | recorded as the archive's claim; scope as stated there (GF(2), symmetric only, excludes schemes with even denominators such as the 138) |
| laneB1 §6.13: ⟨2,2,2⟩ minimum support 36 over GF(2) and GF(3) | **not re-run** | recorded as claimed |
| sparse3x3: pseudo-solutions (support 132/135 with 6/3 violations) unrepairable by rebuilding 4 products | **not re-run** | the files are confirmed invalid (6 and 3 violated identities as stated); the repair claim is recorded as the archive's |
| sparse3x3: 6,000+ seeds at cap 137 with shape-capped engines, 0 hits; 111-file harvest = the 138 (64) + one flip-class (47) | file census | 111 valid mod-3 files in `results/campaign_2026-10-03/out`, supports 138 and 139 only; class split not recomputed (laneB1 §6.14 reports 64/25/22 and the single-flip identification, which the product-sharing check above confirms) |

## 3. What the external archives add to this campaign's record
- Methods: the shape law (no factor of the 138 has more than three nonzeros) and the shape-capped walk engines (`walk4s`, `walk5s`), which raise the symmetric walk's hit rate on the 138 from ~0.4 to 0.6–0.93; the relax-and-tighten walker; belief-propagation / tempering pseudo-solution analysis; exact symmetric SAT with gauge fixing and lexicographic order (`gf3shape.py`); the smaller-format ladder; symmetric rank-22 SAT over GF(2).
- Negative results beyond this campaign's: ~10,000 capped-walk seeds at 137 across engines (0 hits); the 45 mirror two-pair cases closed mod 3 under the shape law; two frozen-backbone three-pair cases; rank-24 forced detours; GF(2) flip graph from the 139 and the 153 (best 139/153); 20 planted structures in the other involution classes; symmetric rank-22 exclusions over GF(2).
- One bookkeeping result: the three support-139 schemes known to the project (Smirnov's, Lane A's `ours139`, and the HKS scheme `c235e` = sparse3x3's `new139b`) are pairwise inequivalent under the signed monomial group; whether they are GL3^3-equivalent is open.

## 4. Discrepancies and naming hazards
1. "new 139b" means two different things across the archives (a harvest labelling in laneB1 §6.14; the relax-walker Smirnov neighbour in sparse3x3's figures F1/F5).  Both statements are true of their own objects.
2. sparse3x3's figure F1 lists "New 139 (this work, mod 3)" and "New 139b (this work, ±1)" as schemes of this work; the first is a single flip of the 138 and the second is a published HKS scheme up to symmetry.  Neither is new.
3. laneB1's addendum notes that its 15–16 Oct logs were partly reconstructed from a transcript after a filesystem reset; those numbers are carried here as reported there.
4. The handover's claim that the 138 is attributable to "C. Sharma et al., 30 Sep 2026" is repeated in both archives; none of the three archives contains the primary source, and this campaign's recommendation (submit the 138 only once attribution is settled) stands.

## 5. Standing after the merge
No archive — the earlier lanes', the two supplied here, or this campaign's two phases — contains a rank-23 scheme with support below 138, and every exact certificate in the supplied archives is consistent with (and mostly subsumed by) the certificates in `reports/REPORT.md` §7.1 and §10.
