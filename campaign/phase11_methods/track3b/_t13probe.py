
import sys, os, time, random, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import c3, common
import t13_library_assembly as A
N=int(sys.argv[1]); wall=float(sys.argv[2]); budget=int(sys.argv[3])
rng=random.Random(131)
H=common.hks(); S=common.starts()
pick=rng.sample(range(len(H)),N)
lib=[A.norm(r) for i in pick for r in H[i]]+[A.norm(r) for r in S["smirnov139"]]
log=common.Log("_probe13")
r=A.assemble(lib, budget, wall, 131, log, f"probe{N}", control=True)
print(json.dumps(r))
