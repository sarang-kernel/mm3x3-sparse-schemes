## PREREG_phase12.md: 'Futility reading and long run', 'Operational note on storage' and its two additions

Compared with jobs/b2_long_job.sh, jobs/b2_ladder_cmd.sh (mode 3), jobs/hitcheck.py, analysis/b2_decide.py,
make_report12.py and paper/build_paper_v9.py on 17 November 2026, while long-run job 1 (units 0 to 8) was running. The two job
scripts are byte-identical to the copies submitted and to the hashes pinned in ledger entry 570.

- analysis/b2_decide.py --futility writes a fixed scope string meant for the ladder ('give every ladder unit of both rungs,
  and add G03, G04 and other tracks'). For the long run the registered scope of the interim check is the 36 long-run units.
  The tool is pinned (ledger entry 570) and is not changed; the decision's ledger entry and the report must state the scope.
  Its 'choice' and 'reason' fields have no meaning for a block of one configuration.
- make_report12.py cites only ledger entry 567 (PREREG12.pin_B2_long); entry 570 (PREREG12.pin_B2_long_v2), which pins the
  scripts as run, is not cited.
- make_report12.py knows two states of the long run, not run and run. Since 12:18 UTC on 17 November the run is in progress.
  With no unit copied back the report would say that the run awaits an approval, which is no longer true; with some units
  copied back it would print 'N units' without 'of 36', without the ranked and killed counts and without the futility
  outcome that the registration names as the interim check.
- paper/build_paper_v9.py keys every 'pending' statement on the report's phrase 'had not been run when this report was
  generated'; a run in progress or a partial block is not covered.
- The storage note names the archive outputs/B2L_uFF-LL.tgz; the wrapper names it after the run id, which carries the start
  time (B2L_uFF-LL_<UTC time>.tgz), as the later addition says for the run id. Wording only.
- The lead's harvest notes extract each job archive into results/B2/long/<job>/. make_report12.py reads
  results/B2/long/*/B2/r3_u*/stat.json and the archive's top folder is the run id, so an archive must be extracted into
  results/B2/long/ itself, or the report finds no unit.

Resolution, same day. make_report12.py now has three states of the long run (not run, in progress, complete), read from
results/B2/long/jobs.jsonl (the lead's append-only registry of long-run jobs), the unit statistics and
results/B2/long/decision_long.json (the futility output over the 36 units); it cites ledger entries 567 and 570, prints the
units as 'N of 36' with the ranked count, and states the futility outcome with its registered scope. build_paper_v9.py
recognises the in-progress state. analysis/b2_decide.py is pinned and unchanged. The harvest notes now extract each archive
into results/B2/long/. The archive name is left as the wrapper writes it.
