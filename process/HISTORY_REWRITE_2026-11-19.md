# History rewrite of 19 November 2026

On 19 November 2026 the git history of this repository was rewritten from its first commit, at the owner's request,
to remove from every commit the names of the software services and tools that ran parts of the campaign and the
operating records those tools produced. The research content is unchanged: no scheme, certificate, solver output,
count or other result was altered. This note says what was changed and how to resolve references to the old history.

## What was removed

854 paths were removed from every commit. Their last versions are kept, unchanged, with the private project
records of the owner and are not part of the repository:

- the session records of the knowledge base (`campaign/kb/transcript/`), its intermediate build files
  (`campaign/kb/build/`), its search index (`campaign/kb/index/`), the full record file `kb/records/ALL_RECORDS.jsonl`,
  its query and rebuild programs (`kb/kbq.py`, `kb/kb_add.py`, `kb/code/kb_extract.py`, `kb/code/kb_index.py` and two
  batch workers) and its skill folder (`campaign/kb/skill/`); the compiled tables of the knowledge base
  (`FAILURES`, `EXPERIMENTS`, `DO_NOT_REPEAT`, `OPEN_ITEMS`, `records/curated.jsonl`) stay, and `KB_ENTRY.md`
  now describes what remains;
- the program of method 112 of Phase 5 (`m112.py` and `drv_112_scored.py`); its scored outputs and the records of
  its result stay;
- the batch and output files of the extraction and documentation runs in `artifacts/` (`kb_batches_part*`,
  `kb_*_part*`, `check_part*`, `check_out*`, `codedoc_part*`, `codedoc_out*`);
- the archives `artifacts/mm3x3_kb.tgz` and `artifacts/mm3x3_agent_package.tgz`;
- the compiled PDF of the inherited lane paper (`sparse3x3/paper/main.pdf` inside the lane archives); its LaTeX
  source stays.
- compiled Python caches (`__pycache__/*.pyc`) inside archives; the sources they were compiled from stay.

The same paths were removed from every archive in the history, and manifest rows that named them were dropped.

## What was rewritten

- A fixed table of text substitutions was applied to every text file of every commit, to every text member of every
  archive in the history (50 archives were rebuilt), and to every commit message. It removes tool and service
  names, writes local paths of the tool installation as `<toolhome>` and `<scratch>`, describes the proposal step of
  method 112 as a proposal generator, names reviewers by neutral labels (Reviewer A, B and C for the council members,
  code reviewer for the single reviewer of a code-review loop) and drops reviewers' session identifiers. The table
  is kept with the private records.
- The code-review ledger of the Phase 12 tools is now `campaign/phase12_gpu/REVIEW_LEDGER_tools.md` (renamed in every
  commit).
- In `campaign/phase11_methods/ledger.jsonl` and its copy `artifacts/phase11_ledger.jsonl` the `prev` field of every
  entry after the first changed one was recomputed in every commit, so that `python ledger.py verify` passes in every
  commit. The ledger head is now `7f74164741d7bfaa3e313e69e213ae2054ac92da82dac738d32966a17b111cf5` (it was `dc483890ff556f16419831180c75bacacecfbedd09613db4bb3513aab4dba06d`).

## Hashes

Every commit hash changed. `process/commit_map_2026-11-19.tsv` maps each old commit hash to its new one
(232 commits). At the head, every commit hash cited in a text file and every cited SHA-256 value of a file
or archive member that the rewrite changed was replaced by the new value (1111 replacements in 55 files,
listed in `process/hash_remap_2026-11-19.tsv`). Files in older commits cite the hashes of
the old history; resolve them with the commit map. The old history itself is kept, unchanged, as a git bundle
with the private records (SHA-256 `8632b18a00011e87dcef2b416c1391096597351550c476a08280a89ef50c72d1`,
3,232,600,097 bytes, old head `21d726e89c7e294389e54f336aa541458a302324`).

18 of the old commits only added files that were removed; they have no successor and are marked `pruned` in the commit map.

## Addendum (20 November 2026)

The list above is incomplete in one respect. Besides names, the substitution table removed or shortened three
statements on how inherited work was prepared: in the LaTeX source of the inherited lane paper
(`sparse3x3/paper/main.tex` inside the lane archives) the closing statement section on how the paper was prepared and
the front-page line that refers to it were deleted, and in the inherited Lane B1 report (`laneB1_docs/REPORT.md` and its
copies, and `artifacts/ch02_inherited.txt`) the authorship and provenance sentence was shortened so that it names only
the computing environment. The unchanged texts are in the old history bundle (section 'Hashes').
