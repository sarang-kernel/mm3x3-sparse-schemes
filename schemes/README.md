# Reference schemes

This folder gathers, in one place, the scheme files that the paper and the campaign report talk about. Each file is an
exact copy of a file kept elsewhere in the repository (the original location is given below and stays the
authoritative path cited by the report, the ledger and the logs). Every scheme here was verified on 22 December 2026
against all 729 Brent equations in exact rational arithmetic with `verify_schemes.py` (Python standard library only):

```
python verify_schemes.py          # checks every .txt and .json file in this folder
```

| file | rank | support | what it is | copied from |
|---|---|---|---|---|
| `R_support138.txt` | 23 | 138 | R, the sparsest scheme known to this work; coefficients ±2^k, -3 ≤ k ≤ 3; equivalent to Sharma's published scheme (next row) | `campaign/archive_work/mm3x3_campaign_archive/hpc/data/schemes/s138_exact_dyadic.txt` |
| `Sharma2026_support138.txt` | 23 | 138 | the scheme published by C. Sharma (KnotTheory.ai Research Notes, 30 September 2026), transcribed from the post on 22 December 2026; R is carried onto it by a permutation of the bases, diagonal changes of basis by signed powers of 2 and a rescaling of products (checked 22 Dec 2026) | knottheory.ai/blogs/matrix-multiplication-3x3-support-138 |
| `Perminov2026_support138.txt` | 23 | 138 | the scheme of Perminov, arXiv:2611.31155 (24 Nov 2026), Appendix A, read from the paper on 22 December 2026; also carried onto R by the same kind of support-preserving symmetry (checked 22 Dec 2026) | arxiv.org/abs/2611.31155 |
| `R_benchmark_submission.json` | 23 | 138 | R in the benchmark (hill) JSON format {u, v, w} | `campaign/archive_work/mm3x3_campaign_archive/hpc/data/schemes/best138_solution.json` |
| `A_support138.txt` | 23 | 138 | A, from Phase 5; same support pattern as R, inequivalent to R | `artifacts/s138_variantA_exact.txt` |
| `B_support138.txt` | 23 | 138 | B, the image of A under a symmetry (one class with A) | `artifacts/s138_variantB_exact.txt` |
| `s138_89_rational_classes.json` | 23 | 138 | 89 pairwise inequivalent members of the rational family S(v) on R's pattern, with their invariant j | `campaign/phase11_methods/s138_89_classes.json` |
| `Smirnov_support139.txt` | 23 | 139 | Smirnov (2013), the sparsest published scheme, coefficients ±1 | `campaign/m45_smirnov/smirnov.txt` |
| `LaneA_support139.txt` | 23 | 139 | support-139 scheme of an earlier search lane; the inherited file `smirnov139_solution.json` held this scheme, not Smirnov's (see `ERRATA.md`) | `campaign/archive_work/mm3x3_campaign_archive/hpc/data/schemes/laneA_139.txt` |
| `ClassC235e_support139.txt` | 23 | 139 | support-139 class equivalent to a scheme of the Heule-Kauers-Seidl collection | `campaign/archive_work/mm3x3_campaign_archive/hpc/data/schemes/new139b_eq_HKS_i41w163c235e.txt` |
| `ClassD_support139.txt` | 23 | 139 | support-139 class reached by one flip from a scheme of that collection | `campaign/archive_work/mm3x3_campaign_archive/hpc/data/schemes/new139_classD_flip_of_hks_10a4b4dj4n.txt` |
| `C01_support144.txt` | 23 | 144 | C01, a scheme with a core different from Smirnov's, used as a second rebuild target | `campaign/archive_work/mm3x3_campaign_archive/hpc/data/schemes/C01_s144.txt` |
| `Laderman_support153.txt` | 23 | 153 | Laderman (1976), the benchmark's baseline | `campaign/archive_work/mm3x3_campaign_archive/hpc/data/schemes/laderman.txt` |

## File format

Text files: the first line is the rank n; then n lines of 27 exact rationals (integers or p/q). Entries 1 to 9 are the
first factor u (the entries a_ij of A at position 3i+j, row-major), entries 10 to 18 the second factor v (b_jk at
3j+k), entries 19 to 27 the third factor w, which holds the coefficient of c_ki at position 3k+i (the cyclic
convention of Brent's equations). JSON files use the benchmark format: `u`, `v`, `w` are 23 rows of 9 entries,
each an integer or [numerator, denominator], and the cell (3x+y, 3y+z, 3z+x) of the tensor is 1.

## SHA-256

```
bc989cae050e69fd1d4aafccaed3101813ee9efde2002f4143d18b79e5714556 A_support138.txt
045eda2cd6a8a860c2bc76372a876f86dd173771bc0ec78a6e7ad5c68fe4d15d B_support138.txt
dc88484b847ca4eefe0b7708b8169fa4bd1b7475bb5179117ddc23fc26005e94 C01_support144.txt
ad28bee1a9f45d1d01436785ba4bdccbb682a30cb18adfa1086636809255b87e ClassC235e_support139.txt
9d2fdca70991500d1d957505632c9cd60aa8a6f95b329a5c3a93bea7d9a0e0e6 ClassD_support139.txt
78424f990155f723619954d6ca5e3418f5b0cb716148fda02ca4d4d3d88d5534 Laderman_support153.txt
6397e9fe760cc017c3de724907dc8068a077399fe47d8e5a10f9f5ee72da9d56 LaneA_support139.txt
d6d3ce04578da3a2910891c472a9b3a408a9b58304e999f82741814074587dcd Perminov2026_support138.txt
061e5ac9b0dafd09ce9b80e8d46e8009196b9364455dfc29f6642a3dbf5187c2 R_benchmark_submission.json
810ecb9e9fc9a891f129d35183ada900c55a25a64f36bf9982dc1066c4223a2b R_support138.txt
a776730f924e800060956a27a4c3482845de2179404051438ffa23ef8c8e1d2b Sharma2026_support138.txt
9f45806de8f992f54e0b4e635a65f2d93ca7053b52fc34944f2b9aa6b71d4ab7 Smirnov_support139.txt
01ff63949e29124f9e8ad6670707047892f1bf15a4aba07394371dd93437135b s138_89_rational_classes.json
```
