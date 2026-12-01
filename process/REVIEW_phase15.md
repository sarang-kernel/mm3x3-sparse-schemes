# Review record of Phase 15 (council: reviewers A, B and C)

Material under review: campaign/phase15_lib/PREREG_phase15.md, p15_driver.sh and summarize15.py, with the pinned Phase
14 and frozen Phase 13 instrument files for reference. Scores out of 10; blocker = the intended case is wrong; should = a
real bug or gap readers or callers will hit within the intent; nit = the rest.

## Round 1 (22 November 2026)

All three reviews were static: the reviewers' sandboxes could not start a shell, and their structured reports could not
be filed, so each sent its findings in prose; nothing was executed and the context bundle was not opened.

| reviewer | verdict | score | blockers | should | nits |
|---|---|---|---|---|---|
| A | CHANGES | 7 | 0 | 4 | 8 |
| B | CHANGES | 6 | 0 | 5 | 7 |
| C | CHANGES | 7 | 0 | 3 | 4 |

| topic | findings | disposition |
|---|---|---|
| a SOLVED row whose enumeration stopped at a cap counted 'R only' | A S1, B F1, C F1 | fixed: 'R only' needs cap_reason None and no contradiction in the row; capped rows counted and open; Section 5 and docstring |
| worker bound at the hand-over to Phase 14; detection of Phase 14's driver untested; restarts by hand | A S2, A S3, B F2, B F3, C F2 | fixed: watcher every 5 s, writes a yield STOP only if none exists, also when more than 96 shard processes run; Phase 14's driver detected by any command line with p14_driver.sh, observed at 06:58:16Z (`bash p14_driver.sh`, pid 381188); start-up log line; remaining window stated; trap on EXIT, TERM, INT, HUP |
| a support-137 scheme in B had no alert or verification rule; alert latency | A S4, C F4, B N3 | fixed: per-pattern `summarize15.py check` halts with ALERT_B_<stamp>; L5 HIT files found by the watcher within a minute, ALERT_L5_<stamp> written once; 'cannot appear' reworded |
| B4 without a pilot, L5 estimate not a lower bound, sum caps tight | B F4, C F3, A N4 | fixed: bases stated (L4 413.5 CPU-h; B3 pilot 0.92 s per set against L3's 1.03 s; SOLVED sets 3.5 s, UNSAT 0.92 s in the pilot); L5 called a lower bound; caps raised to 3,000 (L5) and 900 (B4) CPU-h |
| second-solver coverage of sets closed without cores | B F5, A N3 | fixed (text) |
| start-up guards, symlinked trees, gate wording | C F6, B N1, B N7, A N7 | fixed: halts on a missing or stale controls.json, a running controls process, a library other than 142/27, the Phase 13 or 14 tree (readlink -f both sides, pwd -P); controls rerun in the tree, all_ok |
| incomplete halt list; what follows a contradiction | A N6, B N2 | fixed (text and driver header) |
| statement text, header parameters, budget of a row, products_nonzero | A N5, C F7 | fixed in summarize15.py |
| result-bearing branches without a control | B N4 | fixed: t15_synth.py, SYNTH_OK (results/dev/hits_t15_synth.json) |
| pilot folder names; 'R's pattern' wording; citation of close_set_c | A N8, B N5, A N2, B N6 | fixed (text) |
| STOP overwrite races; CPU of interrupted sets | A N1, C F5 | fixed: yield STOP only if no STOP exists; trap; Section 4 states the CPU accounting |
| re-solve every SOLVED row with the second solver; rehearse a yield on the node | B F5 (option), C F2 (option) | re-solve not done (follow-up); the rehearsal was done before round 3 (see round 2) |

## Round 2 (22 November 2026, static review of the round-1 fixes; replies in prose)

| reviewer | verdict | score | blockers | should | nits |
|---|---|---|---|---|---|
| A | CHANGES | 8 | 0 | 1 | 3 |
| B | CHANGES | 8 | 0 | 1 | 5 |
| C | APPROVE | 9 | 0 | 0 | 5 |

| topic | findings | disposition |
|---|---|---|
| the bound watchdog's threshold equals the normal load (32 + 64); command-line counting may include a child a shard has just forked, so a yield that is not needed could be written | A R2-S1, B R2-F1 | fixed: workers() counts shard processes whose parent is not itself a shard (ps pid, ppid and args, awk); the watchdog needs the excess at three checks in a row (15 s); measured: 90 samples with Phase 13 alone, all 32; 100 samples at 0.2 s during a W = 8 pass gave 40 with the filter and with a plain pgrep alike |
| detection of Phase 14's driver matches any command line holding p14_driver.sh | A R2-N3, B R2-N3, C G1 | fixed: a bash process whose command line is 'bash' followed by a path ending in p14_driver.sh (anchored regex); observed after the change: p14_seen=yes |
| rename-and-resume after a yield not rehearsed | C G4, B R2-N4 | done: rehearse15.sh on pattern L141 at budget 138, W = 8 (07:28:19 to 07:31:52Z): yield STOP by hand after 41 s, shards ended 10 s later with 352 sets done; after renaming STOP the second pass completed the question: 1,771 UNSAT, summarize13 complete, no missing set, no conflicting duplicate, 0.427 CPU-h (results/dev/rehearse15.out, rehearse15_counts.txt) |
| no control with a genuine off-R support-138 scheme | A R2-N2, C G3 | fixed: t15_synth.py part 2 runs on an unchanged pilot copy with a dummy key in place of R's: 21 new hits, no contradiction, not B-complete, per-pattern check exit 4 (SYNTH_OK; results/dev/t15_synth_run2.out) |
| a new support-138 hit in B raised no alert | C G5 | fixed: `summarize15.py check` exits 4 for a valid support-138 HIT off R's pattern; the driver writes results/ALERT_B_NEW_<stamp> and continues |
| support <= 137 in B had no verification rule of its own | A R2-N1 | fixed: B takes L5's verify-and-report rule (Section 5) |
| ALERT_L5 written once in all | B R2-N1 | fixed: a new stamped file each time the list of HIT files grows |
| traps during a pass; clean stop | B R2-N2, C G2 | fixed (text): the clean stop is a STOP file in the running question; driver header and Section 4 |
| pilot set counts and statement wording | B R2-N5 | fixed: the 22 and 3,520 sets are named as those of the L000 and L003 pilot folders; the generated statement reads 'over every field' or '(field class: ...)' |

## Round 3 (22 November 2026, static review of the round-2 fixes; replies in prose)

| reviewer | verdict | score | blockers | should | nits |
|---|---|---|---|---|---|
| A | APPROVE | 9 | 0 | 0 | 3 |
| B | APPROVE | 9 | 0 | 0 | 3 |
| C | APPROVE | 9 | 0 | 0 | 5 |

Round-2 ids: A and B mark all resolved; C marks G1, G2 and G5 resolved and G3 and G4 mostly resolved (see H1 and H2).
The nits were fixed before the pin; none asked for another round.

| topic | findings | disposition |
|---|---|---|
| shard count reads `ps` command lines, which a COLUMNS value could cut short | A R3-N1, C H4 | fixed: `ps -ww`; the driver's start line logs the count |
| driver header comment stale on Phase 14 detection, the watchdog rule and ALERT_B_NEW; rehearse15.sh header gave 20 s for the STOP | A R3-N2, B R3-N1, C H5, B R3-N2 | fixed: header of p15_driver.sh rewritten to match Section 4; rehearse15.sh header corrected after the run, commands unchanged (as-run SHA-256 d55dde3e7b5246707ff8681a91a5e461cdb16335751a166fdbfc21336c557240) |
| rehearsal figures loosely stated in Section 1 (100 samples; time of the shards' end) | B R3-N2 | fixed from rehearse15_counts.txt and the run log: of 100 samples, 3 (before the shards started) gave 32 and 97 gave 40; the shards ended 1 s after the STOP and run_q14.sh 10 s after it |
| pin list missing evidence files | B R3-N3 | fixed: rehearse15.sh and its outputs, t15_synth_run2.out, t15_yield.sh and its output, t15_branches.out added |
| rehearsal and driver may use different interpreters | A R3-N3 | checked: with env.sh sourced, `python` is /ephemeral/sarang/envs/qc/bin/python, whose real path /usr/bin/python3.12 is the one recorded in controls.json; run_q14.sh refuses to start otherwise (the rehearsal and pilot run logs show this interpreter) |
| the driver's own yield code unrun (the rehearsal did STOP, rename and second pass by hand) | C H2 | done: t15_yield.sh runs the driver's functions q, watch_yield, wait_slots and alert_l5 (text taken unchanged from p15_driver.sh, SHA-256 41a717db...) with stubs for the detectors, the instrument and the summary; 12 checks over six scenarios passed (yield, rename and second pass; short excess without STOP and lasting excess with STOP after three checks; CPU-cap STOP; STOP of another kind, exit 5; one resume pass; ALERT_L5 only on growth), YIELD_OK (results/dev/t15_yield.out) |
| B statement branches and check exit 0 not run with the final files; 'library scheme' is a 0/1 pattern file | C H1 | done: `summarize15.py hits` on the complete planning folders gave the 'R only' statement (pilot15_B3_L000, L003) and the 'no scheme' statement (L030, L100, rehearse15_B3_L141), over every field; `check` exit 0 on pilot15_B3_L000 and rehearse15_B3_L141 (results/dev/t15_branches.out); wording fixed |
| overlap window called 'a few seconds' | C H3 | fixed: up to 5 s until the watcher sees the yield (15 s on the watchdog path) plus the time for each shard to reach its next check (1 s in the rehearsal; L5 sets take 6 to 9 s on average) |
