# Phase 22 addendum (28 December 2026): selection export, flag register, independent core check

This addendum answers the referee report on the paper (major revision). Nothing here was pre-registered; the runs are
record exports and checks of existing results, made on k999 in the campaign folder
`/data/ruchita-v2/runs/P15_lib_20261122/campaign`, and they changed no earlier record. They are appended to the ledger
as entry 647 (`P22.addendum`).

## 1. Keyed selection export (sample completeness)

`hits22.py` replays `collect22.py`'s decision rule (deciding source by precedence: the combined Phase 16/17 row, then
the credited Phase 13 Q3 row, then the Phase 20 row; eligible if status UNSAT, not trivial, budget 137 and no cores)
over all 50,601 orbit representatives and records, for each, its deciding source, status, budget, core count, a
disposition and the SHA-256 of the deciding row.

| Output | Content |
|---|---|
| `hits22.json` | the 1,028 representatives with `sha256("phase22:"+key) mod 50 == 0`, eligible or not |
| `population22.json.gz` | the same record for all 50,601 representatives (`P22_ALL=1`) |

Hash hits: 1,028 = 861 eligible (exactly the sampled keys of `sample22.json`) + 48 ALL_REFUTED rows (not tier (i)
UNSAT rows) + 119 representatives with no deciding row before Phase 21 (decided by Phase 21, whose UNSAT rows had
their own audit of 69). The full export gives 43,406 eligible rows, the registered denominator, 2,100 ALL_REFUTED rows
outside Phase 21's set and 5,095 decided by Phase 21. The 167 = 48 + 119 exclusions agree with the referee's
independent replay of the hash test.

## 2. Flag register (18 flags)

`flags22.py` writes `flags22.json`: one row per flagged closure with its freed set, block, the validation rule of its
stratum, the logged core-generation time (`cegar_s`), wall time, time after core generation, the classes, the
certificate record of its final core-closed formula and the step that the certificate does not cover.

| Phase | Block | Class | Flags |
|---|---|---|---|
| 17 | E17_T, E17_S35 | neither second-solver nor cegar class | 4 |
| 17 | E17_T | second-solver and cegar | 1 |
| 20 | E20_S38 | second-solver and cegar | 7 |
| 21 | E21_P20 (stratum 38) | cegar | 6 |

All 18 final formulas have checked LRAT proofs (`final_formula_certificate`: `checked`). The 7 Phase 20 keys and 5 of
the 6 Phase 21 keys agree with the referee's list; the sixth Phase 21 key, absent from `classes21.json`'s examples
(at most five per stratum), is 3,8,13,16,18,20.

## 3. Independent check of the certificate cores

The core no-goods were derived by the campaign's own lattice certificates (`core_nogoods.cert_cores`); an LRAT proof
of the final core-closed formula does not check that step. `corecheck22.py` checks each core without that code: it
takes the refuted pattern recorded with the core (R's supports with the freed slots replaced by the recorded freed
rows) and writes the Brent equations of the core cells only, with every coefficient of the pattern a variable required
to be nonzero (z times their product equal to 1), and computes a Groebner basis over the integers with Singular 4.4.1.
A basis {1} shows that the system has no solution over any field, which is the claim the core clause encodes: every
pattern with the same terms in the core cells is excluded (the kept products' terms in those cells are fixed by their
masks, the freed products' terms are the ones the clause fixes). Controls: R satisfies all 729 equations with the
target set used; for every closure, R's own pattern on the core cells of its first core does not give {1}.

| Run | Closures | Cores | Result |
|---|---|---|---|
| the 18 flags (`corecheck22.json`) | 18 | 141 | all {1}; all 18 controls not {1} |
| every closed row with cores in the Phase 17, 20 and 21 result folders (`corecheck22_all.json`) | 2,158 rows (2,132 freed sets) | 5,869 | all {1}; all 2,158 controls not {1} |

The largest core system had 15 variables. The Singular inputs are in `cores22_singular.tgz`. This removes the
unchecked step of the 18 flags in substance; the registered rule (that each closure come from an instrument validated
at the limits at which it ran) is still not met for them, and the flags stay in the record. What remains unchecked for
cored closures is the translation of each core into its CNF clause (`core_clause`), which the controls of Phases 14 to
21 exercised but did not prove.

## 4. Retained proofs

`keptcheck22.sh` checked the 27 retained compressed LRAT proofs in `/ephemeral/sarang/p22proofs/kept/` on k999 against
`cert/xcert.jsonl` (`kept22_check.json`): all 27 match `proof_zst_sha256`, and all 27 decompressed streams match
`proof_sha256`; 9,693,042,385 compressed bytes, 34,828,800,919 raw bytes. They are too large for the repository and
stay on k999; they are available from the authors on request.

## 5. Historical inputs recovered

`historical_inputs22.tgz` (extract into `campaign/`) holds the inputs that `collect22.py`, `flags22.py` and
`corecheck22.py` read and that were missing from the repository: `phase16_r6/sets16`, `phase17_closure/sets17`
(manifest17.json, SHA-256 80f0cc7f60ae9bb38b4041bb510e4aa04890f83da7adc49dbe3cc40d31a2e393), `phase20_strata/sets20`,
`phase21_cert/sets21` and the result trees `phase17_cores`, `phase20_cores` and `phase21_cores` (3,434 files, without
caches and lock files). `phase16_r6/q3snap.json.gz` (SHA-256 df26d1b94f4585035fd709978aa2322aee4c97d82fd29edd3e53961cf6956c63)
is now in the repository at its expected path. The Phase 14 core tree in the repository is the small one; the 950 MB
tree on k999 holds formulas and is not needed by these scripts.

## Files and digests

| File | SHA-256 |
|---|---|
| hits22.py | abfe65236639e4a5c25c34eb8114383551f2d2435880ad3bc9d897d3fac6fa61 |
| hits22.json | 45ab5473431e4f010e7ef3ed5aa2a14deec8e7dd7d0c5d0a604f82274c7474e4 |
| population22.json.gz | 5bba0dfdd67755bff73c875a213d236e18eaefb5e1acd73301a2f0f9c04a056d |
| flags22.py | e9172332138eaa052cffe6258fe4715781a0b43be6c251e2007ba2117c348dd0 |
| flags22.json | 38c22fe3945a1d560dd594d49260e270454826372d55ea899bbe560d97f1ae3b |
| corecheck22.py | bd67371ee2e46ea71d09b84d4655bada26a03e79aee9e36e67f0b660c6995d06 |
| corecheck22.json | 0f8b150d2e3ad2e10bd9da1162fadfb1d8d0d54742c6324cd83699f554121a94 |
| corecheck22_all.json | 712a948be2c4d4194a8aff2b1ff75179af123c581fbbc1ac17cb44394f726014 |
| cores22_singular.tgz | a9f3d7b4d82ae307971187dff7fd8635f6c6c0f409438c0b7a29a311bf1209cf |
| keptcheck22.sh | 441e7abcf07aeafdfcbdb8e8a0e323d09becd0f504f73a6a56a6339ff55bd64a |
| kept22_check.json | d1c1d7c99ff20ca4c62f085e0684350a0c9e218ea0cbcb3d0be8a564be643e04 |
| historical_inputs22.tgz | 14dd2a05224bb6e75b612a80a61d74fff75cd1b3ef3b599611630dc8095be103 |

Commands (k999, in `campaign/phase22_audit`, `source /ephemeral/sarang/env.sh; export PYTHONPATH=/ephemeral/sarang/envs/satlib`):
`python hits22.py hits22.json`; `P22_ALL=1 python hits22.py population22.json` (then gzip);
`python flags22.py .. flags22.json`;
`python corecheck22.py .. flags22.json corecheck22.json SINGULAR` and `python corecheck22.py .. ALL corecheck22_all.json SINGULAR`;
`./keptcheck22.sh`. Singular 4.4.1 was installed from conda-forge into `/ephemeral/sarang/envs/sing`.

## 6. Further checks of 29 December 2026 (ledger entry 648)

These answer the remaining suggestions of the referee report; none was pre-registered.

* **Replay of a retained proof.** `replay22.sh` decompresses the formula of key 1,2,7,13,14,22 (kept in the run
  folder as `formula.cnf.gz`, copied here as `replay22_formula_1_2_7_13_14_22.cnf.gz`) and its retained compressed proof,
  checks both digests against `cert/xcert.jsonl` and runs the pinned lrat-check (SHA-256 24a56122...): formula
  1b275d55..., proof 86c5812c..., both as recorded; `c VERIFIED` in 6.6 s (`replay22.json`). The proof itself (61.6 MB
  compressed) stays on k999 with the other 26.
* **Manifest of the three LRAT sweeps of R** (`reverification/rebuild_lrat/make_manifest.py`, standard library):
  every freed subset of the five-product sweeps modulo 3 and 5 and of the four-product sweep modulo 5 with its
  disposition (Kruskal pre-filter with its ranks; mirror image of a named representative; representative with formula
  digest, proof digest and checker verdict). Recomputed independently, the representatives equal the logged freed sets
  in all three sweeps (3,066, 3,066 and 4,465), and every representative is verified (`manifest_summary.json`).
* **The 19-product step** (`reverification/align_r_smirnov.py`): over all 1,296 permutation maps, at most 4 support
  masks of R coincide with masks of Smirnov's scheme, so no support-preserving symmetry over any field keeps 5 products;
  for the 4 maps that reach 4, a diagonal change and rescalings make the 4 products equal exactly over Q.

| File | SHA-256 |
|---|---|
| replay22.sh | 23673e76e836fd519f92278152ed9cbbb25e5cacd71b31ab2ee0c4c02a7cc992 |
| replay22.json | a9ee8238176294918fd252e07d98d1b8a28c59a02c951f708ae8f92f7fbf2a4f |
| replay22_formula_1_2_7_13_14_22.cnf.gz | 917aa047b523205689d51bbed0cdbdc322791e69758d50a75a6d01fa3d40a852 |
| reverification/rebuild_lrat/make_manifest.py | 3de7ef6c03084e249a009b06e3e35bcc5d963e4939e3e0be7cc9d7f570dd2dda |
| reverification/rebuild_lrat/results/manifest_summary.json | 41f8c0c1f5af836037ac18cc810f7624fa3f67437803f52b4ff347d61589bb75 |
| reverification/align_r_smirnov.py | 879c46bcad2a0e1083e6c2e19573940c0f891ceac603315ec9397d27d01000e2 |
| reverification/align_r_smirnov.json | 8a1b3121ea3640bd6918c46019b3dc398fc2f1112ba644f580d1668b024bfed4 |

