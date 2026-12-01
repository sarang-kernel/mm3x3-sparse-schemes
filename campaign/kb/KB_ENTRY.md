# KB_ENTRY — mm3x3 campaign knowledge base (read this file first)
kb_version: 2 (19 November 2026) · root: campaign/kb · archive copy: mm3x3_campaign_archive/kb/
purpose: a compact record of what the campaign tried, so that no experiment and no mistake is repeated.

## 0. HOW TO USE
1. Before proposing an experiment X, search DO_NOT_REPEAT.tsv and FAILURES.tsv for the method name and the start object
   (for example `findstr /i "annealing" campaign\kb\FAILURES.tsv` or `grep -i annealing campaign/kb/FAILURES.tsv`).
   If a row with dnr=1 matches, proceed only when its retry_only_if condition is met, and say so.
2. EXPERIMENTS.tsv lists every compiled experiment record and the ledger rows S1-S66 of REPORT Appendix A;
   campaign/phase11_methods/ledger.jsonl is the run ledger from Phase 11 on (hash-chained; `python ledger.py verify`).
3. OPEN_ITEMS.tsv lists open questions and items that were not run; check its see_also column before treating an item as untried.
4. records/curated.jsonl holds the hand-written state records C001.. (objective, conventions, best schemes, protocol).

## 1. FILES
| path | content | format |
|---|---|---|
| KB_ENTRY.md | this file | md |
| STATS.json | counts per type at the 30 October 2026 build | json |
| FAILURES.jsonl / FAILURES.tsv | failure log: type in {failure, mistake, env} and experiments with negative, undecided, weak, bug or crash status; fields what, cause, lesson, do_not_repeat, retry_only_if, evidence | jsonl / tsv |
| EXPERIMENTS.tsv | compiled experiment records and ledger rows S1-S66 | tsv |
| DO_NOT_REPEAT.tsv | records flagged dnr=1, curated first | tsv |
| OPEN_ITEMS.tsv | open questions and not-run items; stale_suspect=1 and see_also=<experiment ids> when a later experiment looks like it ran the item | tsv |
| records/curated.jsonl | hand-written high-priority state records C001.. | jsonl |
| records/manual.jsonl | records appended by hand after the build | jsonl |
| phase11_records.json, lrat_complete_record.json | records added in Phase 11 and for the LRAT re-verification | json |

The search index, the intermediate build files and the rebuild and query programs of version 1 are not part of
the repository; they are kept with the private project records. The tables above are the compiled output of that
build and are complete as they stand.

## 2. RECORD SCHEMA (experiment/failure/fact/tool/env/decision/open_question)
{id, type, title, phase: pre|1..8|all|unknown, family: flip_graph|sat|cp_sat_ilp|lifting|gauge_symmetry|continuous_opt|metaheuristic|algebraic|enumeration_census|proof_certificate|literature|ml|verification|infrastructure|process|other,
 status: success|reproduced_known|negative_complete|negative_incomplete|undecided_timeout|instrument_too_weak|bug|wrong_claim_corrected|crash|aborted|superseded|not_run|info,
 summary, params, numbers, cause, lesson, do_not_repeat: bool, retry_only_if, paths[], refs[], evidence[] (verbatim quotes)}
status semantics: negative_complete = exhaustive search or proof inside a stated space (UNSAT, INFEASIBLE, closed component, complete enumeration);
negative_incomplete = heuristic found nothing; undecided_timeout = UNKNOWN or timeout (NOT a negative); instrument_too_weak = failed its own gate or too slow to inform.

## 3. CAVEATS
Status and phase labels of the compiled records were assigned automatically and checked by a second automatic pass
against the source text, not by a human. Treat a record whose evidence was not found verbatim in its source as a hint
and open the source document before quoting a number from it. Near-duplicate records were folded only at a high
similarity threshold, so the same failure can appear more than once from different sources.
