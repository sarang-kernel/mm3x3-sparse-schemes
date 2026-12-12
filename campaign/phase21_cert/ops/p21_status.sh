#!/bin/bash
# p21_status.sh -- read-only status of Phases 20 and 21 on k999 (writes nothing on the node).
# Run in campaign\phase21_cert\ops:  cmd /c "ssh k999 bash -s < p21_status.sh > p21_status.out 2>&1"
main() {
source /ephemeral/sarang/env.sh > /dev/null 2>&1
C=/data/ruchita-v2/runs/P15_lib_20261122/campaign
echo "== $(hostname) $(date -u +%FT%TZ)"
for p in 20 21; do
  d=$C/phase${p}_strata; [ $p = 21 ] && d=$C/phase21_cert
  echo; echo "== Phase $p driver (last 25 lines of driver$p.log)"; tail -n 25 "$d/driver$p.log" 2>&1
  echo "-- results/"; ls -la --time-style=+%FT%TZ "$d/results" 2>&1 | tail -20
done
echo; echo "== rows per block (shard rows by status; header rows excluded)"
for d in "$C"/phase20_cores/E20_* "$C"/phase21_cores/E21_*; do
  [ -d "$d" ] || continue
  python3 - "$d" << 'PY'
import collections, glob, json, os, sys
d = sys.argv[1]; c = collections.Counter()
for f in glob.glob(os.path.join(d, "shard_*.jsonl")):
    for line in open(f, errors="replace"):
        try:
            r = json.loads(line)
        except ValueError:
            continue
        if "header" in r and "status" not in r:
            continue
        c[str(r.get("status"))] += 1
print(os.path.basename(os.path.dirname(d)) + "/" + os.path.basename(d), sum(c.values()), dict(c), "STOP" if os.path.exists(os.path.join(d, "STOP")) else "")
PY
done
echo; echo "== HIT, ALERT, STOP files (newest 30)"
find "$C/phase20_strata" "$C/phase20_cores" "$C/phase21_cert" "$C/phase21_cores" -maxdepth 3 \( -iname 'HIT*' -o -name 'ALERT*' -o -name STOP \) \
  -printf '%TY-%Tm-%TdT%TH:%TM %p\n' 2> /dev/null | sort | tail -30
echo; echo "== cert pool"; tail -n 5 "$C/phase21_cert/cert/pool.out" 2>&1
echo; echo "== our processes"
for p in 20 21; do echo "p${p}_driver: $(pgrep -u "$(id -u)" -f "bash ([^ ]*/)?p${p}_driver\.sh" | wc -l) process(es)"; done
echo "compute processes: $(ps -u "$(id -u)" -o args= | grep -Ec '^[^ ]*pytho[n][^ ]* [^ ]*r14[cx]\.py|[c]adical|[l]rat-check')"
uptime; free -g | head -2; df -h /ephemeral | tail -1
}
main "$@" < /dev/null
exit
