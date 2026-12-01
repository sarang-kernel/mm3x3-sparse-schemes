"""hksparse.py -- parse HKS 'exp' schemes '(a..)*(b..)*(c..)' lines into 23x27 integer rows (hill convention):
a_ij -> u index 3*(i-1)+(j-1); b_ij -> v index 3*(i-1)+(j-1); c_ij -> w index 3*(i-1)+(j-1) (per task brief; verifier accepts it)."""
import re, json
from fractions import Fraction
TERM = re.compile(r'([+-]?)\s*(\d*(?:/\d+)?)\s*\*?\s*([abc])(\d)(\d)')

def parse_factor(s):
    v = [0] * 9
    s = s.strip().strip("()")
    for sign, coef, _, i, j in TERM.findall(s):
        c = Fraction(coef) if coef else Fraction(1)
        if sign == "-": c = -c
        v[3 * (int(i) - 1) + (int(j) - 1)] += c
    return v

def parse_exp(exp):
    rows = []
    for line in exp.strip().splitlines():
        line = line.strip()
        if not line: continue
        parts = re.findall(r'\(([^()]*)\)', line)
        if len(parts) != 3: raise ValueError(line)
        rows.append(parse_factor(parts[0]) + parse_factor(parts[1]) + parse_factor(parts[2]))
    return rows

def write_scheme(path, rows):
    with open(path, "w") as fh:
        fh.write("%d\n" % len(rows))
        for r in rows:
            fh.write(" ".join(str(x) if x.denominator == 1 else "%d/%d" % (x.numerator, x.denominator) for x in r) + "\n")

def iter_hks(jsonl):
    with open(jsonl) as fh:
        for line in fh:
            d = json.loads(line)
            yield d["id"], parse_exp(d["exp"])
