
import sys, os, json
sys.path.insert(0, os.path.join(os.getcwd(), "track3a"))
import common as C
from fractions import Fraction as F
srcs = {"smirnov139": "p10/phase10_search/states/Smirnov.txt", "laneA139": "p10/phase10_search/states/LaneA.txt",
        "c235e139": "p10/phase10_search/states/C235e.txt", "classD139": "p10/phase10_search/states/ClassD.txt",
        "laderman": "arc/mm3x3_campaign_archive/data/schemes/laderman.txt"}
for f in sorted(os.listdir("arc/mm3x3_campaign_archive/data")):
    if f.startswith("cyclic_bilr_"):
        srcs["bilr_" + f[len("cyclic_bilr_"):-4]] = "arc/mm3x3_campaign_archive/data/" + f
for nm, p in srcs.items():
    s = C.F138.load_txt(p)
    json.dump(C.to_hill(s), open(os.path.join("starts", nm + ".json"), "w"))
# schoolbook
rows = []
for x in range(3):
    for y in range(3):
        for z in range(3):
            r = [F(0)] * 27
            r[3 * x + y] = F(1); r[9 + 3 * y + z] = F(1); r[18 + 3 * z + x] = F(1)
            rows.append(r)
json.dump(C.to_hill(rows), open("starts/schoolbook.json", "w"))
