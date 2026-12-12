
import json, sys
V = json.load(open(sys.argv[1]))   # values filled after the pin and the start
REP = "phase20_strata/results/strata20_20261208T121628Z.json"
REP_SHA = "35983c79439aa8601f787ab42c8de90100f1f26973d72ceffd2c072ce46d7a4b"
P20_CODE = "d173a4bfecc0c979b0daa14d4ba88688a29287302f386388e70fc6c1c9106ea6"
S37 = V["s37_statement"]
E = []
E.append(dict(track="history", method_id="P20.controls",
  algorithm="Phase 20 controls at the end of the phase: E20_TC (support-138 test sets on R's pattern), G20 (second-solver agreement sets at strata 37 to 42 with ALL_REFUTED controls), the H checks of rows rerun by the second solver, and V20 (agreement check of the time classes of Phase 17's closures), evaluated by summarize20.py in the final report",
  principle="PREREG_phase20.md: TC must give valid support-138 schemes; G20 must show no disagreement between the solvers at a stratum for that stratum's statement; V20 checks a time class only with enough rows; a disagreement, an invalid SOLVED row or a hit halts the phase",
  start="R", independent=False, outcome="controls_passed", verified=True,
  config=dict(report=REP, report_sha256=REP_SHA, code_sha256=P20_CODE,
    manifest20_sha256="9788c2e5952857b9dbfbd3c85855b02bef007985867e96d79c98102b7d8e0582",
    tc=dict(block="E20_TC", rows=9, solved=9, support=138, on_R_pattern=True, cpu_h=22.968, time="09:52:05 to 18:39:14 UTC on 2 December", json="phase20_strata/results/tc20_20261202T183914Z.json"),
    g20=V["g20"], g20_totals=V["g20_totals"],
    h_checks=dict(rows=12, agree=12, disagree=0),
    v20=dict(second_solver=dict(rows=34, g20_rows=30, v1_rows=4, checked=True), cegar=dict(rows=2, g20_rows=0, v1_rows=2, checked=False), unchecked_classes=["cegar"], phase17_closures_by_time_class={"second_solver": 115, "neither": 4, "second_solver+cegar": 1}),
    veto=[], invalid_solved=[], second_solver_disagreements=[], hits=[], errors=[]),
  notes="All controls passed. G20 decided 98 of its 104 sets (the other 6 reached the second solver's time limit) and the two solvers agreed on all 98. V20 checked the second-solver time class with 34 rows; the cegar class (cegar time above 6,000 s) had 2 rows and stays unchecked, so closures of that class are named in the statements."))
E.append(dict(track="history", method_id="P20.strata",
  algorithm="Phase 20 result: the uncertified exhaustion of strata 37 and 38 (E20_CAL, E20_S37, E20_S38) under the limits of PREREG_phase17.md Section 2, joined with the rows of Phase 13 Q3, Phase 16 and Phase 17; final report of summarize20.py written when the driver ended",
  principle="PREREG_phase20.md: a stratum is complete when every representative has an UNSAT or ALL_REFUTED row and G20 passes at that stratum; the statement names the instrument and the rows it rests on; the programme rule needs strata 37 and 38 complete with no hit, no disagreement and no veto",
  start="R", independent=False, outcome="stratum37_complete_stratum38_incomplete", verified=True,
  config=dict(report=REP, report_sha256=REP_SHA, code_sha256=P20_CODE,
    driver=dict(start="09:51:57 UTC on 2 December", end="12:16:37 UTC on 8 December"),
    blocks={"E20_TC": dict(rows=9, SOLVED=9, cpu_h=22.968), "E20_CAL": dict(rows=125, UNSAT=73, ALL_REFUTED=45, UNDECIDED=7, cpu_h=342.481),
            "E20_S37": dict(rows=5255, UNSAT=4956, ALL_REFUTED=299, UNDECIDED=0, cpu_h=1456.124), "E20_S38": dict(rows=4612, UNSAT=4185, ALL_REFUTED=409, UNDECIDED=18, cpu_h=2601.771)},
    cpu_h_used=dict(e20=4423.34, rehearsal=50.78, pilot=29.09, total=4503.21), interrupted_cpu_h=0.0,
    stratum37=dict(representatives=7962, UNSAT=7450, ALL_REFUTED=512, undecided=0, source={"q3": 2310, "p16": 350, "p17": 37, "p20": 5265}, complete=True, g20="pass", field_class="every field", statement=S37),
    stratum38=dict(representatives=6475, UNSAT=5887, ALL_REFUTED=569, undecided=19, source={"q3": 1852, "p20": 4604, "none": 19}, complete=False, g20="pass", closed_without_class_check_phase20={"cegar": 7}, undecided_reason="second_solver_timeout (Phase 20 row)", undecided_sets=V["s38_undecided"]),
    strata39_42_not_run={"39": 2904, "40": 1522, "41": 570, "42": 80},
    complete_strata=list(range(27, 38)),
    programme_rule={"tc_passed": True, "g20_37": "pass", "g20_38": "pass", "disagreements": 0, "no_hit": True, "s37_complete": True, "s38_complete": False, "unchecked_closures_37_38": {"cegar": 8}, "veto": [], "met": False}),
  notes="No hit: no scheme of support at most 137 was found. Stratum 37 is complete, with the statement in config.stratum37.statement. Stratum 38 is not complete: 19 representatives (18 rows of E20_S38 and 1 of E20_CAL) reached the second solver's time limit, so the programme rule is not met. These 19 sets are the content of Phase 21's block E21_P20 (PREREG_phase21.md Section 7), which certifies them by LRAT proofs. Strata 39 to 42 were not run in Phase 20; Phase 21 runs them."))
E.append(dict(track="history", method_id="PREREG21.amend2",
  algorithm="Amendment 2 of PREREG_phase21.md (Section 14, 7 December 2026), installed at the boundary after E21_S40a: once Phase 20 has ended the driver runs W 56 shards with a pool of 40 checking jobs (was W 80 and pool 16, or W 72 and pool 24 when the pool's queue is long); the pool's disk reservation ceiling RESERVE_MAX is 4 TB (was 3 TB); the pool is started with the driver's lock descriptor closed (8>&-), so a pool that outlives its driver no longer holds driver21.lock; t21_dry.sh follows (D1, D10c, D10e, the project arguments, P4 at 40 and 39 jobs) and gains D22",
  principle="logistics only: the sets, blocks, budgets, proofs and checks, statements and the 8,000 CPU-h cap are unchanged, and our processes after Phase 20 stay at the registered 96 (56 + 40); the share moves to the pool because the LRAT checks of pending rows were the bottleneck (E21_S41 left 230 pending rows of 540, E21_S40a 99 of 498); the lock fix removes the defect that made the restart of 6 December stop the idle pool by hand",
  start=None, independent=None, outcome="amended", verified=True,
  config=dict(changeset="AMEND2_changeset.md", changeset_sha256="0be1ede70da4c2afc87a7b44327b2cbece7f94efe0d0b734fc3f08f58155ff71",
    files=V["files"], pinned21_v1_sha256="1993086aed533bba56f2690370bc4ee0ecc6b1aa4dc7962380b068a2cbbd8c54", pinned21_v2_sha256=V["pin2"], pinned21_files=V["pin2_n"],
    code_review=dict(rev1="CHANGES, findings B1 to B6 (B1 the pool inherits the driver's lock; B2 stop after the boundary's clean check and report; B3 the net reserve change; B4 when the pool limit applies; B5 the disk conditions at 40 jobs; B6 the nice level), all dispositioned in the changeset",
                     rev2="APPROVE, with nits B7 (the fallback kill keys on the last progress line) and B8 (document the second halt and report exit 2), both fixed in amend2.sh",
                     install_note="B9 (should, raised during the install): the first t21_cert.py run failed in test C because the pool checks every file of pinned21.sha256 at its start, and the file still held the v1 digests (amend2.sh runs test before pin; at the first pin of 3 December no pin file existed during the tests); tests/cert21.out is itself a pinned file, so writing v2 before the rerun would fail the same way; disposition: pinned21.sha256 moved aside (identical to pin_v1/pinned21.sha256), t21_cert.py rerun with no pin file present, as at the first pin, then amend2.sh pin wrote v2 and checked the four outputs; no code file changed"),
    amend2_sh_sha256="a3aaeafe7ef01f3db4ed0cd6ffafa150ad544246b87b9a9106bc6b3440e4730d",
    tests=V["tests"],
    stop=dict(how="the stop helper (amend2.sh stopat E21_S40a) ended the driver at 11:53:21 UTC on 8 December, one second after the report on E21_S40a's clean check, while the driver waited for the pool before E21_S40b; Phase 20 was still running then, so the planned halt at E21_P20 was not reached and the fallback of B2 applied; no HALT, and no shard of E21_P20 or E21_S40b existed",
              phase20_end="12:16:37 UTC on 8 December", cert_STOP="16:11:22 UTC", pool="idle (no job running or queued) and exited at the STOP", installed="16:11:38 UTC", restart=V["start"], restart_cmd="nohup setsid nice -n 19 bash p21_driver.sh"),
    gap="the operator's connection to the node lapsed (expired sign-in) at about 04:30 UTC on 8 December and was restored at about 16:10 UTC; from 11:53 UTC until the restart no Phase 21 shard ran, and the pool ran only until its queue was empty"),
  notes="The old limits keep the total of our processes at 96 as well, so CPU-h accounting and the per-job limits are as registered. Pre-run on a staging copy on 7 December: t21_dry 112 PASS with D22 PASS. The re-pin follows the file list of pin_v1/pinned21.sha256; pin_v1/ keeps the previous pinned files."))
E.append(dict(track="history", method_id="P21.p20sets",
  algorithm="E21_P20's set file, written by make_sets21.py p20 from Phase 20's final report and manifest: the representatives that Phase 20 left undecided at strata 37 and 38",
  principle="PREREG_phase21.md Section 7: E21_P20 is built after Phase 20 has ended and its SHA-256 must be in a ledger entry (p20sets_ledger) before it runs, since it is written after the pin",
  start=None, independent=None, outcome="recorded", verified=True,
  config=dict(file="phase21_cert/sets21/E21_P20.json", sha256="c506cd5a186abbf767197fc82bfc457b376b2e9f46add48dd3f8944e4d041d6c", sets=19, budget=137,
    manifest="phase21_cert/sets21/manifest21_p20.json", manifest_sha256="2c9fb17ad35bf0be71cdb79931dfb355c3fac4a46850ba21115a0fa509f33983", other_undecided={},
    make_sets21_sha256="597bea1d483eac806978d677e43fbd4ff310edab555affeb32dfadea10728596",
    source_report=REP, source_report_sha256=REP_SHA, manifest20_sha256="9788c2e5952857b9dbfbd3c85855b02bef007985867e96d79c98102b7d8e0582",
    built="16:11 UTC on 8 December by the operator with the driver's command (make_sets21.py p20 phase20_cores phase20_strata sets21), with no driver running; the driver uses an existing file and checks its digest",
    check="the 19 sets equal stratum 38's undecided list in the final report (set equality); stratum 37 has none",
    p20sets_ledger="ledger=P21.p20sets c506cd5a186abbf767197fc82bfc457b376b2e9f46add48dd3f8944e4d041d6c"),
  notes="E21_P20 runs after stratum 41 with W = min(19, W) and the pool, at budget 137, with LRAT certification of each UNSAT answer as in the other Phase 21 blocks."))
with open(sys.argv[2], "w", encoding="utf-8", newline="\n") as f:
    for e in E:
        f.write(json.dumps(e, ensure_ascii=False) + "\n")
print(len(E))
