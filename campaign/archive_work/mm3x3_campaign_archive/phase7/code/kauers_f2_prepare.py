# Parse Kauers' 333x23 collection (http://www.algebra.uni-linz.ac.at/people/mkauers/333x23.tgz,
# SHA-256 bfe79080120ab9eb55e04126d943df7b2c279544bf13ba623488a1f527ca1923) and keep the files that are
# exact rank-23 decompositions of <3,3,3> over F2 (hill convention after the HKS c_ij -> w[3(i-1)+(j-1)] map).
import sys, os; sys.path.insert(0,os.path.dirname(__file__)); from mm_common import *
SHA='bfe79080120ab9eb55e04126d943df7b2c279544bf13ba623488a1f527ca1923'
def parse_exp(txt):
    rows=[]
    for line in txt.strip().splitlines():
        line=line.strip()
        if not line: continue
        parts=re.findall(r'\(([^)]*)\)',line); assert len(parts)==3, line
        vec=[0]*27
        for s,part in enumerate(parts):
            for sign,coef,letter,i,j in re.findall(r'([+-]?)\s*(\d*)\s*\*?\s*([abc])(\d)(\d)',part):
                c=int(coef) if coef else 1; c=-c if sign=='-' else c
                vec[9*s+3*(int(i)-1)+(int(j)-1)]+=c
        rows.append(vec)
    return rows
if __name__=='__main__':
    tgz=sys.argv[1]; out=sys.argv[2] if len(sys.argv)>2 else '.'
    assert hashlib.sha256(open(tgz,'rb').read()).hexdigest()==SHA, 'checksum mismatch'
    tf=tarfile.open(tgz); ok=[]; names=[]; named=[]; bad=0; nfiles=0
    for m in tf.getmembers():
        if not m.isfile(): continue
        nfiles+=1; S=np.array(parse_exp(tf.extractfile(m).read().decode()))
        if S.shape!=(23,27) or not valid_mod(S%2,2): bad+=1; continue
        if m.name.endswith('.txt'): named.append(m.name)
        else: ok.append(S%2); names.append(m.name)
    np.save(os.path.join(out,'kauers_f2_valid.npy'),np.array(ok,dtype=np.int8)); json.dump(names,open(os.path.join(out,'kauers_f2_valid_names.json'),'w'))
    json.dump(dict(files=nfiles,valid_exp=len(ok),valid_named=named,not_decompositions=bad),open(os.path.join(out,'kauers_parse_summary.json'),'w'),indent=1)
    print(nfiles,len(ok),len(named),bad)
