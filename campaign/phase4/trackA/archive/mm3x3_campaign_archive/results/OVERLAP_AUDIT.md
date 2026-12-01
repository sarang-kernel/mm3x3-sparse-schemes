# Overlap audit: this session's experiments vs earlier workers' recorded results (Oct 9 2026)

Sources for earlier work: HANDOVER.md §4 (incl. 48-entry diary summary), the mm3x3 release README, the Lane B archives (REPORT.md, COMPARISON_WITH_PARALLEL_SESSION.md, core files).

| This session | Closest earlier work | Overlap | What was new |
|---|---|---|---|
| S1–S3 verification, tool audit | — | Deliberate re-check | Found the two mod-3-only tool bugs and the (−2)^k mirror scaling |
| S4 symmetric exact SAT k=1, p=5/7 | P7: k=1 at mod 3 (10 cases proven) | None (different primes) | First symmetric exact solver at p≠3 |
| S5 symmetric k=2, p=5 | Lane B: k=2, all 45 cases, mod 3 | None (different prime) | Mod 5 (sees denominators of 3) |
| S6 all 4-product rebuilds of the 138, mod 3 | P7: 5 random 4-sets; gf3lns calibration | **Small: ~5 of 8,855 sets repeated** | Exhaustive coverage |
| S7 all 4-product rebuilds, mod 5 | P16: 13 random 4-sets mod 5 | **Small: 13 of 8,855 repeated** | Exhaustive coverage |
| S8 mod-3 flip graph from schoolbook | P1 (mod-2 flip graphs); P3 (mod-3 walks near Smirnov); published mod-3 flip-graph frameworks | **Substantial in method class**; same conclusion (drifts to Smirnov) | Unbiased start; showed even a Smirnov-free start ends at Smirnov's core |
| S9 population core classes | P13: ~20,300 cores screened (data not shipped); P15: 565 mirror-compatible cores | **Partial.** Checked: C00 = Lane B's A_419 (Smirnov), C01–C07 are NOT among Lane B's 565 | 7 core classes outside Lane B's set. Cannot rule out that they were among the unshipped 20,300 |
| S10 all 4-product rebuilds of C01 (144) | none | None | New scheme |
| S11 column generation LP | P13: convex relaxations (hypergraph covers, SDP lifts) failed | **Same idea class, same outcome** (relaxations useless) | Exact pricing; explicit proof why (T = average of 64 sign products) |
| S12 recombination MIP | P8: exact assembly from aligned parts (CP-SAT, 95-part library) → 138 optimal, "library too uniform" | **Close repeat** with a larger symmetric library; ours failed calibration | Little |
| S13 rank-22 flip walks mod 5 | none (rank 22 never attempted) | None | First rank-22 attempt |
| S14 Kruskal + span speed-up | none | None | New method, ~36× |
| S15 all 5-product rebuilds of the 138, mod 3 | P2: all 5-product rebuilds of Smirnov's 139, mod 2, budget 138; P12: 5/120 symmetric 9-product cases | None (different scheme, prime and budget) | New certificate |

## Verdict
- **Clear repeats:** S12 (recombination ≈ earlier exact assembly) and S11 (convex relaxation ≈ earlier SDP/hypergraph relaxations). Both reached the same negative outcome the handover already recorded. S8 overlaps heavily in method class.
- **Partial repeats:** a handful of random instances inside S6/S7, absorbed into exhaustive sweeps.
- **Genuinely new:** S4, S5, S10, S13, S14, S15, and most of S9 (7 core classes not in Lane B's enumerated set).
- **Lesson:** check §4 of the handover and the Lane B reports before every new experiment, not only at the start.
