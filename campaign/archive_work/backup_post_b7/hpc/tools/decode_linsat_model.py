"""decode_linsat_model.py job.json model.txt -- decode a DIMACS model (kissat/cadical 'v' lines or one literal per line) of a CNF exported
from a linsat job (dumpshim) back into a scheme; verifies all Brent identities mod p and writes job_out.scheme.txt."""
import sys, os, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'common'))
import linsat
job = json.load(open(sys.argv[1])); enc = linsat.Encoder(job['spec'])
lits = []
for line in open(sys.argv[2]):
    toks = line.split()
    if not toks: continue
    if toks[0] == 'v': toks = toks[1:]
    try: lits += [int(t) for t in toks]
    except ValueError: continue
model = [l for l in lits if l != 0]
rows = enc.decode(model); ring = job['spec']['ring']
bad = linsat.check_rows(rows, ring, None, job['spec'].get('flip', []))
print('violations mod', ring, ':', bad, ' support', sum(1 for r in rows for v in r if v))
open(os.path.splitext(sys.argv[2])[0] + '.scheme.txt', 'w').write(f"{len(rows)}\n" + "".join(" ".join(str(v if v < 2 else -1) for v in r) + "\n" for r in rows))
