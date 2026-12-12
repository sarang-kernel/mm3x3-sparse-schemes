#!/bin/bash
# p21_pin_start.sh -- Phase 21 pin and start on k999 (3 December 2026).
# Run from Windows (cmd or PowerShell), in campaign\phase21_cert\ops of the repository:
#   cmd /c "ssh k999 bash -s < p21_pin_start.sh > p21_pin_start.out 2>&1"
# Steps: 1 checks, nothing written; 2 the round-5 note in PREREG_phase21.md Section 12 (draft 9 file 75052b6d... becomes
# 878a81b6...; nothing else in the file changes); 3 pin21.sh; 4 p21_driver.sh started detached at nice 19; 5 Phase 20 and
# node status; 6 a tar.gz of phase21_cert's small files (base64) for the repository copy.
# Stops before any write if the node is not in the expected state. Last line: P21_RESULT <outcome>.
main() {
set -u
export LC_ALL=C
OLD=75052b6d45fc92052eb5b40e76e12a604f12dc28c3c5375ade494db8d6b1393b
NEW=878a81b6f2d3c7b5b6a9af4a48c2212d478dc84f1ddb925ea2356b1e391c0bab
say() { echo; echo "== $*"; }
C=/data/ruchita-v2/runs/P15_lib_20261122/campaign
if [ ! -d "$C/phase21_cert" ]; then
  c=$(ls -d /data/ruchita-v2/runs/*/campaign/phase21_cert 2> /dev/null)
  if [ "$(printf '%s\n' "$c" | grep -c .)" != 1 ]; then echo "phase21_cert not found exactly once: [$c]"; echo "P21_RESULT aborted"; return 1; fi
  C=$(dirname "$c")
fi
H=$C/phase21_cert
P20=$C/phase20_strata
say "host $(hostname), $(date -u +%FT%TZ), campaign $C"
cd "$H" || { echo "P21_RESULT aborted"; return 1; }

say "1. checks (nothing written)"
ls -la "$H"
cur=$(sha256sum PREREG_phase21.md | cut -c1-64)
echo "PREREG_phase21.md $cur"
sha256sum p21_driver.sh pin21.sh cert21.py summarize21.py make_sets21.py patch21.py t21_synth.py t21_dry.sh t21_cert.py rh21.sh rh21b.sh 2>&1
for x in synth21 real21 dry21 cert21; do echo "tests/$x.out ends: $(tail -n 1 tests/$x.out 2>&1)"; done
for j in rh/rehearsal21.json rh/rehearsal21b.json cert/selftest.json; do
  echo "$j ok: $(python3 -c 'import json, sys; print(json.load(open(sys.argv[1])).get("ok"))' "$j" 2>&1)"
done
echo "rh/w21: $(cat rh/w21 2>&1)"
echo "controls: $(python3 -c 'import json; d = json.load(open("../phase21_cores/controls.json")); print({k: d[k] for k in d if k in ("all_ok", "ok", "when", "dir")})' 2>&1)"
ls -d ../phase21_cores/results/ctl_* ../phase21_rehearsal/results/ctl_* 2>&1
drv=$(pgrep -u "$(id -u)" -f '^(/usr)?(/bin/)?bash ([^ ]*/)?p21_driver\.sh( |$)' | tr '\n' ' ')
pool=$(pgrep -u "$(id -u)" -f 'cert21\.py pool' | tr '\n' ' ')
echo "p21_driver processes: [$drv]; cert21 pools: [$pool]"
pinned=no; [ -e pinned21.sha256 ] && pinned=yes
started=no; { [ -e started21 ] || [ -d sets21 ]; } && started=yes
echo "pinned21.sha256 present: $pinned; started21 or sets21 present: $started"

outcome=checked
if [ -n "$drv$pool" ] || [ $started = yes ]; then
  echo "Phase 21 already runs or has started: no change made"; outcome=already_started
elif [ $pinned = yes ]; then
  echo "pinned21.sha256 exists: no change made (pin check below)"
  sha256sum -c --quiet pinned21.sha256 2>&1 | tail -20; echo "pin check rc ${PIPESTATUS[0]}"
  outcome=already_pinned
elif [ "$cur" != "$OLD" ] && [ "$cur" != "$NEW" ]; then
  echo "PREREG_phase21.md is neither the reviewed draft 9 nor the draft with the round-5 note: no change made"; outcome=prereg_differs
else
  say "2. PREREG Section 12: round-5 note"
  if [ "$cur" = "$OLD" ]; then
    cp -p PREREG_phase21.md /ephemeral/sarang/PREREG_phase21.draft9.md
    python3 - << 'PY'
import hashlib
p = "PREREG_phase21.md"
t = open(p, encoding="utf-8").read()
old1 = ("Code review round 4 (draft 8; Z1 to Z4 verified resolved; verdict CHANGES, 0 blockers, 1 should, 1 nit). Folded into\n"
        "draft 9:")
new1 = ("Code review round 4 (draft 8; Z1 to Z3 verified resolved, Z4 accepted on the node evidence reported; verdict CHANGES, 0\n"
        "blockers, 1 should, 1 nit). Folded into draft 9:")
old2 = "| W2: the restart limit was not named in the log and the STOP | named |\n\n## 13. Registered text of patch21.py\n"
new2 = ("| W2: the restart limit was not named in the log and the STOP | named |\n\n"
        "Code review round 5 (draft 9; static review): verdict APPROVE, no new finding. Over the five rounds the code reviewer\n"
        "raised 41 findings (X1 to X26, Y1 to Y9, Z1 to Z4, W1 and W2), none of them blocking and none on the path by which a\n"
        "proof record counts as checked.\n\n"
        "## 13. Registered text of patch21.py\n")
assert t.count(old1) == 1 and t.count(old2) == 1, "anchors not found once"
u = t.replace(old1, new1).replace(old2, new2)
assert hashlib.sha256(u.encode("utf-8")).hexdigest() == "878a81b6f2d3c7b5b6a9af4a48c2212d478dc84f1ddb925ea2356b1e391c0bab", "result digest differs"
open(p + ".tmp", "w", encoding="utf-8", newline="\n").write(u)
PY
    if [ $? -eq 0 ] && [ "$(sha256sum PREREG_phase21.md.tmp | cut -c1-64)" = "$NEW" ]; then
      mv PREREG_phase21.md.tmp PREREG_phase21.md; echo "PREREG_phase21.md now $NEW (draft 9 kept in /ephemeral/sarang/PREREG_phase21.draft9.md)"
    else
      rm -f PREREG_phase21.md.tmp; echo "the edit did not give the expected file: no change made"; outcome=edit_failed
    fi
  else
    echo "PREREG_phase21.md already carries the round-5 note ($NEW)"
  fi
  if [ $outcome = checked ]; then
    say "3. pin21.sh"
    bash pin21.sh > /ephemeral/sarang/pin21_run.out 2>&1; rc=$?
    cat /ephemeral/sarang/pin21_run.out; echo "pin21.sh rc $rc"
    if [ $rc -eq 0 ] && grep -q '^PIN21_OK ' /ephemeral/sarang/pin21_run.out; then
      echo "pinned21.sha256 $(sha256sum pinned21.sha256 | cut -c1-64), $(wc -l < pinned21.sha256) lines; env21.txt $(sha256sum env21.txt | cut -c1-64)"
      say "4. p21_driver.sh (detached, nice 19)"
      nohup setsid nice -n 19 bash "$H/p21_driver.sh" >> /ephemeral/sarang/p21_driver.out 2>&1 < /dev/null &
      echo "started at $(date -u +%FT%TZ), pid $!"
      for i in 1 2 3 4 5 6 7 8 9 10 11 12; do sleep 15; done
      echo "after 180 s: driver processes [$(pgrep -u "$(id -u)" -f '^(/usr)?(/bin/)?bash ([^ ]*/)?p21_driver\.sh( |$)' | tr '\n' ' ')]"
      echo "--- driver21.log"; tail -n 40 driver21.log 2>&1
      echo "--- /ephemeral/sarang/p21_driver.out"; tail -n 20 /ephemeral/sarang/p21_driver.out 2>&1
      if pgrep -u "$(id -u)" -f '^(/usr)?(/bin/)?bash ([^ ]*/)?p21_driver\.sh( |$)' > /dev/null; then outcome=pinned_and_started; else outcome=pinned_driver_not_running; fi
    else
      outcome=pin_failed
    fi
  fi
fi

say "5. Phase 20 and the node"
echo "--- driver20.log (last 40 lines)"; tail -n 40 "$P20/driver20.log" 2>&1
echo "--- phase20_strata/results"; ls -la --time-style=+%FT%TZ "$P20/results" 2>&1 | tail -50
echo "--- HIT, ALERT and STOP files (Phase 20 and 21)"
find "$P20" "$C/phase20_cores" "$H" "$C/phase21_cores" -maxdepth 3 \( -iname 'HIT*' -o -name 'ALERT*' -o -name STOP \) \
  -printf '%TY-%Tm-%TdT%TH:%TM %p\n' 2> /dev/null | sort | tail -40
echo "--- rows per Phase 20 block (status counts of shard rows)"
for d in "$C"/phase20_cores/E20_*; do
  [ -d "$d" ] || continue
  python3 - "$d" << 'PY'
import collections, glob, json, os, sys
d = sys.argv[1]; c = collections.Counter(); keys = None
for f in glob.glob(os.path.join(d, "shard_*.jsonl")):
    for line in open(f, errors="replace"):
        line = line.strip()
        if not line:
            continue
        try:
            r = json.loads(line)
        except ValueError:
            c["unparsable"] += 1; continue
        keys = keys or sorted(r)[:20]
        c[str(r.get("status"))] += 1
print(os.path.basename(d), sum(c.values()), dict(c), "stop" if os.path.exists(os.path.join(d, "STOP")) else "", "keys", keys)
PY
done
echo "--- our processes"
ps -u "$(id -u)" -o pid=,ni=,etime=,args= | grep -E 'driver\.sh|cert2[01]\.py|r14[cx]\.py|run_q14|cadical|lrat-check' | grep -v grep | cut -c1-180 | tail -30
echo "compute processes (r14c, r14x, cadical, lrat-check): $(ps -u "$(id -u)" -o args= | grep -Ec '^[^ ]*pytho[n][^ ]* [^ ]*r14[cx]\.py|[c]adical|[l]rat-check')"
uptime; free -g | head -2; df -h /ephemeral /data 2>&1 | tail -2

say "6. package for the repository (phase21_cert files under 20 MB from pinned21.sha256, with env21.txt, the pin and the logs)"
if [ -f pinned21.sha256 ]; then
  { awk '{print $2}' pinned21.sha256 | grep -v '^\.\./' | grep -v '^/'; echo pinned21.sha256; echo env21.txt; echo driver21.log; } \
    | while read -r f; do [ -f "$f" ] && [ "$(stat -c %s "$f")" -lt 20000000 ] && echo "$f"; done | LC_ALL=C sort -u > /ephemeral/sarang/p21_pkg.list
  echo "$(wc -l < /ephemeral/sarang/p21_pkg.list) files, $(xargs -a /ephemeral/sarang/p21_pkg.list -d '\n' stat -c %s | awk '{s += $1} END {print s}') bytes"
  tar czf /ephemeral/sarang/p21_pkg.tgz -T /ephemeral/sarang/p21_pkg.list
  sz=$(stat -c %s /ephemeral/sarang/p21_pkg.tgz); echo "p21_pkg.tgz $sz bytes, $(sha256sum /ephemeral/sarang/p21_pkg.tgz | cut -c1-64)"
  if [ "$sz" -lt 40000000 ]; then echo "BEGIN_P21_TGZ"; base64 -w 76 /ephemeral/sarang/p21_pkg.tgz; echo "END_P21_TGZ"; else echo "too large to send here"; fi
else
  echo "not pinned: no package"
fi
echo
echo "P21_RESULT $outcome"
}
main "$@" < /dev/null
exit
