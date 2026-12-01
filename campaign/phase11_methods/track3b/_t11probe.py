
import sys, os, json, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import c3, common, t11c
S=common.starts(); log=common.Log("_probe11")
K=int(sys.argv[1]); B=int(sys.argv[2])
fr=sorted(random.Random(5).sample(range(23),K))
r=t11c.instance(S["smirnov139"], fr, B, 120, log, "probe", "_PROBE11", True)
print(json.dumps(r))
