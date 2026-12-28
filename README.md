# mm3x3-sparse-schemes

This repository holds the complete record of a computational campaign on sparse schemes for 3×3 matrix multiplication. The campaign looked for a rank-22 scheme, or a rank-23 scheme whose total number of nonzero coefficients (its support) is at most 137, the target set by the hill `alejandrozu/matrix-multiplication-tensor-3x3`, which ranks schemes by rank and then by support. It ran in twenty-one phases from 4 October to 12 December 2026 and found neither. The best scheme in hand has rank 23 and support 138; rank 22 is impossible for schemes with integer coefficients by the 2026 theorem that the rank over F2 is 23.

**Archive.** Release 1.5.0 (28 December 2026) is archived at Zenodo: https://doi.org/10.5281/zenodo.25725138 (all versions: https://doi.org/10.5281/zenodo.25725137). Cite it with `CITATION.cff`.

**Start here.** The paper to submit is kept in `paper/` in the local working copy only (excluded from git through `.git/info/exclude`, so it is never pushed before publication). The reference schemes, with an exact verifier, are in `schemes/`. To find any file, open `INDEX.html` in a browser (search over every file name and description) or read `FOLDERS.md` (a plain-text map of the folders and phases); both are rebuilt by `python repo_tools/make_index.py`. The audit of 22 December 2026 is `process/AUDIT_2026-12-22.md`.

A documentation website can be built from this repository and published with GitHub Pages at https://sarang-kernel.github.io/mm3x3-sparse-schemes/; GitHub Pages is not switched on at present, so the site is not online. When published, it presents the results with their conditions, the paper, the campaign report section by section, every Markdown document, table and figure of this repository, the run ledger, the reference schemes and an index of every file. It is built from one commit of this repository by `repo_tools/site/build_site.py` and published from the branch `gh-pages`; the footer of each page names the commit it describes.

## Results and documents

The campaign report, version 1.4.1 of 12 December 2026, is `campaign/phase12_gpu/paper/PAPER.md`; its long form with Appendices A to F is `campaign/phase12_gpu/paper/PAPER_with_appendices.md`. The submission version of the short paper (Sarang Vehale and Ritu Goel) is kept outside version control until it is published. The version of 15 December 2026 that release 1.4.1 contains, with the scripts that generate its bibliography and figures and its review record, stays in `campaign/phase12_gpu/paper/latex/`. The positive results are certificates: no scheme of support at most 137 that is valid modulo 3 or modulo 5 differs from the support-138 scheme R in five or fewer products; over every field, no scheme of rank at most 23 and support at most 137 keeps the supports of any 18 of the 23 products of R, and none keeps exactly the supports of the other 17 products when any six products are freed (all 50,601 orbit representatives, stated in tiers of evidence with the flags of Section 25.11 of the report); and no flip path through 3-primitive rank-23 schemes over the 3-local integers takes R below support 138. The report states for each result what it does and does not show.

`CHANGELOG.md` gives the history of the work in dated entries, and `ERRATA.md` lists the corrections made after each release. The release archive of version 1.4.1, `artifacts/mm3x3_sparse_schemes_release.tgz`, packs the record of all phases in the layout described in its own README; earlier versions remain in the history of that path. Every analysis-session file saved as an artifact is under `artifacts/`.

## Licence and citation

Code is released under the MIT licence (`LICENSE`); data, text and records are released under CC BY 4.0 (`LICENSE-DATA.md`), which also names the third-party material that keeps its own terms. `CITATION.cff` gives the preferred citation.

## Layout

The folder `campaign/` is the campaign working directory, moved unchanged on 2 November 2026 from `C:\Users\saran\Documents\mm3x3-sweeps`. It contains every run folder (the rebuild sweeps such as `m4_p5` and `m5_138`, the phase folders `phase2` to `phase8`, the knowledge base `kb/`, and `archive_work/`, where the campaign archive was assembled) and the Lean 4 re-verification project `campaign/lean/mm3x3_lean_verification`. Scripts and logs written before the move name the old location in absolute paths; those records were left as they were written, so that each log still matches the code that produced it. The knowledge-base scripts and the knowledge-base skill were updated to the new location. A path of the form `C:\Users\saran\Documents\mm3x3-sweeps\X` in any historical file corresponds to `campaign\X` in this repository.

The folder `artifacts/` holds every version of every file that the analysis sessions saved as an artifact, 489 versions in all, replayed into the repository in the order in which they were saved. Versions saved together by one session within a few seconds of each other share a commit, which gives 156 dated commits, each carrying the original save time of its versions. Where a file was saved more than once, the earlier versions are reachable through the history of that path, for example `git log artifacts/PAPER.md`. The index `artifacts/VERSION_INDEX.json` gives, for each version, the original artifact and version identifiers, the save time in UTC, the size and the SHA-256 digest, which was checked when the version was written. Files uploaded by the user are under `artifacts/uploads/`.

The folder `reverification/` holds the work of 2 November 2026 that re-examines the parts of the study not covered by the Lean pass of 1 November; its own README describes each item and its level of trust. The folder `repo_tools/` holds the script that built the artifact history. The folder `process/` holds the process records of the campaign: `REVIEW_LOG.md`, generated by `make_review_log.py` from the review ledgers in `campaign/phase12_gpu`.

## Files that are not tracked

The Lean toolchain (`campaign/lean/toolchain/`, 3.4 GB extracted from the official Lean 4.35.0 release for Windows), the downloaded release archives under `campaign/lean/_dl/`, the Lean build outputs (`.lake/` folders) and Python byte code are excluded by `.gitignore`. They are third-party files or can be rebuilt. `campaign/UNTRACKED_MANIFEST.tsv` lists them with their sizes and the SHA-256 digests of the two release archives, so that a later copy can be checked against the one used here. To rebuild the Lean project after a fresh checkout, extract the Lean 4.35.0 release into `campaign/lean/toolchain/` and run `lake build` in `campaign/lean/mm3x3_lean_verification`. On 17 November 2026 the extracted toolchain and the untracked folder `scratch/release_build/` (the unpacked release archive) were removed from this working copy to reduce the number of files in the Documents folder; the toolchain is extracted again from `campaign/lean/_dl/lean.tar.zst`, and the release folder from `artifacts/mm3x3_sparse_schemes_release.tgz`.

## Version control

The repository is hosted as the private GitHub repository `sarang-kernel/mm3x3-sparse-schemes`. Its history starts with one snapshot commit of 27 November 2026, which holds the tree of the earlier local repository at commit `b9cb99d9` (253 commits, 4 October to 26 November 2026) together with the files added since: the Phase 13 Q4 and Phase 14 C2 results, the final Phase 16 reports (ledger entry 621) and the Phase 17 pre-registration, scripts, tests and rehearsal records (ledger entry 620). The earlier history is not on the hosted repository; it remains in the `.git` folder of the original local working copy, which should be kept (for example renamed) rather than deleted.

The 81 files larger than 10 MB (the campaign archives, DRAT proofs, NumPy arrays and large logs, 2.9 GB in all) are stored in Git LFS; `.gitattributes` lists them by path, and files added later above 10 MB should be added to that list before they are committed. To clone without downloading the LFS files, set the environment variable `GIT_LFS_SKIP_SMUDGE=1` for the clone and fetch single files later with `git lfs pull --include=<path>`.

After cloning, run the following once in the new folder, so that git treats the files exactly as they were committed (long paths are needed on Windows: some archived paths exceed 260 characters):

```
git config core.autocrlf false
git config core.longpaths true
git config core.quotepath false
```

The commits carry the neutral identity `mm3x3 project <mm3x3-project@localhost>`. To record later commits under your own name, set `user.name` and `user.email` in the clone. To attribute the existing commits to you without rewriting them, add a `.mailmap` file (the repository does not have one yet).

## Where to start

For the results, read the paper (`paper/main.pdf`), then the campaign report `campaign/phase12_gpu/paper/PAPER.md` together with `ERRATA.md`. For the registered phases, read the ledger `campaign/phase11_methods/ledger.jsonl` and the result reports of each phase folder (for example `campaign/phase21_cert/RESULT_phase21.md`). For the machine-checked part of the first eleven phases, read `campaign/lean/mm3x3_lean_verification/VERIFICATION_REPORT.md`. For the items checked after that pass, and the corrections they produced, read `reverification/README.md`.
