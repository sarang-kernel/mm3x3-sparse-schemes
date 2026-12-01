"""gen_data.py - transcribe the scheme files in data_src/ into Lean source (Mm3x3Verify/Data.lean) and generate the
kernel-checked certificate file (Mm3x3Verify/Certificates.lean).

PURPOSE
    The Lean proofs need the schemes as Lean terms.  This program only transcribes: it reads each file, clears the
    common denominator d of each exact scheme (so that every coefficient becomes an integer), and writes the
    integers.  It does not decide anything.  The Lean executable later re-reads every original file with its own
    parser and checks that the transcription is identical (command `mm3x3verify transcription`), so an error in
    this program would be detected.

INPUTS   data_src/MANIFEST.json (written by this program on first use from the list SOURCES below) and the scheme
         files copied into data_src/.
OUTPUTS  Mm3x3Verify/Data.lean, Mm3x3Verify/Certificates.lean, data_src/MANIFEST.json
USAGE    python tools/gen_data.py           (run from the project root; needs only the Python standard library)
"""
import json, os, re, math, shutil, sys
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(HERE, "data_src")
# (Lean name, source path relative to the campaign directory, ring) ; ring = "Q" or "p<prime>"
SOURCES = [
    ("R", "archive_work/mm3x3_campaign_archive/data/schemes/best138_solution.json", "Q"),
    ("A", "archive_work/mm3x3_campaign_archive/data/schemes/s138_variantA_solution.json", "Q"),
    ("B", "archive_work/mm3x3_campaign_archive/data/schemes/s138_variantB_solution.json", "Q"),
    ("A_txt", "archive_work/mm3x3_campaign_archive/data/schemes/s138_variantA_exact.txt", "Q"),
    ("B_txt", "archive_work/mm3x3_campaign_archive/data/schemes/s138_variantB_exact.txt", "Q"),
    ("G_inc_m4", "phase5/S1_exact/gates/g_inc_m4.json.scheme.txt", "Q"),
    ("G_maxsat_m3", "phase5/S1_exact/gates/g_maxsat_m3.json.scheme.txt", "Q"),
    ("G_maxsat_m4", "phase5/S1_exact/gates/g_maxsat_m4.json.scheme.txt", "Q"),
    ("G_rc2_m4", "phase5/S1_exact/gates/g_rc2_m4.json.scheme.txt", "Q"),
    ("Smirnov", "archive_work/mm3x3_campaign_archive/data/schemes/smirnov.txt", "Q"),
    ("Smirnov_json", "archive_work/mm3x3_campaign_archive/data/schemes/smirnov139_solution.json", "Q"),
    ("Smirnov_aligned", "archive_work/mm3x3_campaign_archive/data/schemes/smirnov_aligned.txt", "Q"),
    ("LaneA139", "archive_work/mm3x3_campaign_archive/data/schemes/laneA_139.txt", "Q"),
    ("C235e", "archive_work/mm3x3_campaign_archive/data/schemes/new139b_eq_HKS_i41w163c235e.txt", "Q"),
    ("ClassD", "archive_work/mm3x3_campaign_archive/data/schemes/new139_classD_flip_of_hks_10a4b4dj4n.txt", "Q"),
    ("Ours139", "archive_work/mm3x3_campaign_archive/data/schemes/ours139.txt", "Q"),
    ("Laderman", "archive_work/mm3x3_campaign_archive/data/schemes/laderman.txt", "Q"),
    ("C01_144", "archive_work/mm3x3_campaign_archive/data/schemes/C01_s144.txt", "Q"),
    ("Hks142_C01class", "archive_work/mm3x3_campaign_archive/data/schemes/hks142_C01class_14a2b2dj4n_i8w187c467g-000.txt", "Q"),
    ("Hks142_nonperfect", "archive_work/mm3x3_campaign_archive/data/schemes/hks142_nonperfect_12a3b2djm4n_i49w199c23ci-000.txt", "Q"),
    ("Scheme143", "archive_work/mm3x3_campaign_archive/data/schemes/scheme143_pm1_flipgraph.txt", "Q"),
    ("School", "archive_work/mm3x3_campaign_archive/data/schemes/school.txt", "Q"),
    ("Ours138_mod3", "archive_work/mm3x3_campaign_archive/data/schemes/ours138_mod3.txt", "p3"),
    ("Ours138_mod5", "archive_work/mm3x3_campaign_archive/data/schemes/ours138_mod5.txt", "p5"),
    ("Ours138_mod7", "archive_work/mm3x3_campaign_archive/data/schemes/ours138_mod7.txt", "p7"),
    ("Ours138_mod11", "archive_work/mm3x3_campaign_archive/phase8/schemes/ours138_mod11.txt", "p11"),
    ("Ours138_mod13", "archive_work/mm3x3_campaign_archive/phase8/schemes/ours138_mod13.txt", "p13"),
    ("S138_num8_mod7", "archive_work/mm3x3_campaign_archive/phase8/schemes/s138_num8.txt", "p7"),
    ("Flip139_of_138_mod3", "archive_work/mm3x3_campaign_archive/data/schemes/new139_flip_of_138.txt", "p3"),
    ("Ctrl138_f2_mod3", "archive_work/mm3x3_campaign_archive/data/schemes/ctrl138_f2.txt", "p3"),
    ("Ctrl139_f3_mod3", "archive_work/mm3x3_campaign_archive/data/schemes/ctrl139_f3.txt", "p3"),
    ("CtrlFlip_mod5", "archive_work/mm3x3_campaign_archive/data/schemes/ctrl_flip_mod5.txt", "p5"),
    ("Smirnov_mod5", "archive_work/mm3x3_campaign_archive/phase8/schemes/smirnov_mod5.txt", "p5"),
    ("Smirnov_mod7", "archive_work/mm3x3_campaign_archive/phase8/schemes/smirnov_mod7.txt", "p7"),
    ("LaneA139_mod5", "archive_work/mm3x3_campaign_archive/phase8/schemes/laneA_139_mod5.txt", "p5"),
    ("LaneA139_mod7", "archive_work/mm3x3_campaign_archive/phase8/schemes/laneA_139_mod7.txt", "p7"),
    ("C235e_mod5", "archive_work/mm3x3_campaign_archive/phase8/schemes/new139b_eq_HKS_i41w163c235e_mod5.txt", "p5"),
    ("C235e_mod7", "archive_work/mm3x3_campaign_archive/phase8/schemes/new139b_eq_HKS_i41w163c235e_mod7.txt", "p7"),
    ("ClassD_mod5", "archive_work/mm3x3_campaign_archive/phase8/schemes/new139_classD_flip_of_hks_10a4b4dj4n_mod5.txt", "p5"),
    ("ClassD_mod7", "archive_work/mm3x3_campaign_archive/phase8/schemes/new139_classD_flip_of_hks_10a4b4dj4n_mod7.txt", "p7"),
] + [(f"Img139_{i:02d}", f"archive_work/mm3x3_campaign_archive/phase8/schemes/{f}", "p3")
     for i, f in enumerate(sorted(x for x in os.listdir(os.path.join(os.path.dirname(os.path.dirname(HERE)), "archive_work", "mm3x3_campaign_archive", "phase8", "schemes"))
                                 if x.startswith("img139_")))] if os.path.isdir(os.path.join(os.path.dirname(os.path.dirname(HERE)), "archive_work")) else []

def parse(path):
    """Return a list of products (u, v, w) of Fractions.  Text files: rank, then 27 numbers per product.
    JSON files: keys u, v, w; a rational is an integer or a two-element list [numerator, denominator]."""
    s = open(path, encoding="utf-8").read()
    if s.lstrip().startswith("{"):
        d = json.loads(s); cv = lambda x: Fr(x[0], x[1]) if isinstance(x, list) else Fr(x)
        return [([cv(x) for x in d["u"][t]], [cv(x) for x in d["v"][t]], [cv(x) for x in d["w"][t]]) for t in range(len(d["u"]))]
    tok = s.split(); r = int(tok[0]); vals = [Fr(x) for x in tok[1:1 + 27 * r]]
    return [(vals[27 * t:27 * t + 9], vals[27 * t + 9:27 * t + 18], vals[27 * t + 18:27 * t + 27]) for t in range(r)]

def main():
    os.makedirs(SRC, exist_ok=True)
    man_path = os.path.join(SRC, "MANIFEST.json")
    if SOURCES:   # first run inside the campaign directory: copy the source files
        base = os.path.dirname(os.path.dirname(HERE))
        man = []
        for name, rel, ring in SOURCES:
            dst = os.path.join(SRC, name + os.path.splitext(rel)[1] if not rel.endswith(".json.scheme.txt") else name + ".txt")
            if rel.endswith(".json"): dst = os.path.join(SRC, name + ".json")
            shutil.copy2(os.path.join(base, rel), dst)
            man.append(dict(name=name, file=os.path.basename(dst), origin=rel, ring=ring))
        json.dump(man, open(man_path, "w"), indent=1)
    man = json.load(open(man_path))
    out = ["/- Generated by tools/gen_data.py from the files in data_src/.  Do not edit by hand. -/",
           "import Mm3x3Verify.Basic", "", "namespace Mm3x3.Data", "open Mm3x3", "",
           "def mkP (u v w : List Int) : Prod := ⟨u, v, w⟩", ""]
    cert = ["/- Generated by tools/gen_data.py.  Every theorem below is checked by the Lean kernel (`decide +kernel`). -/",
            "import Mm3x3Verify.Basic", "import Mm3x3Verify.Data", "", "namespace Mm3x3.Certificates", "open Mm3x3 Mm3x3.Data", ""]
    entries = []
    for e in man:
        S = parse(os.path.join(SRC, e["file"]))
        d = math.lcm(*[x.denominator for q in S for vec in q for x in vec]) if e["ring"] == "Q" else 1
        rows = []
        for u, v, w in S:
            f = lambda vec: "[" + ", ".join(str(int(x * d)) for x in vec) + "]"
            rows.append(f"  mkP {f(u)} {f(v)} {f(w)}")
        sup = sum(1 for q in S for vec in q for x in vec if x != 0) if e["ring"] == "Q" else \
              sum(1 for q in S for vec in q for x in vec if x.numerator % int(e["ring"][1:]) != 0)
        out.append(f"/-- {e['name']}: {e['origin']} (ring {e['ring']}, common denominator {d}) -/")
        out.append(f"def {e['name']} : Scheme := [\n" + ",\n".join(rows) + "]")
        out.append(f"def {e['name']}_den : Nat := {d}")
        out.append("")
        n = e["name"]; r = len(S)
        cert.append(f"theorem {n}_wf : wellFormed {n} = true := by decide +kernel")
        cert.append(f"theorem {n}_rank : {n}.length = {r} := by decide +kernel")
        if e["ring"] == "Q":
            D = d ** 3
            cert.append(f"theorem {n}_support : support {n} = {sup} := by decide +kernel")
            cert.append(f"/-- {n} satisfies all 729 Brent identities over the rationals (stored with denominator {d}, scale {D}). -/")
            cert.append(f"theorem {n}_brent : brentOK {n} {D} = true := by decide +kernel")
            cert.append(f"/-- Hence {n} computes the product of any two integer matrices (times {D}, the cube of the denominator). -/")
            cert.append(f"theorem {n}_correct (a b : List Int) (k : Nat) (hk : k < 9) : run {n} a b k = {D} * mm a b k :=\n  correct {n} {D} {n}_brent a b k hk")
        else:
            p = int(e["ring"][1:])
            cert.append(f"theorem {n}_support_mod : supportMod {p} {n} = {sup} := by decide +kernel")
            cert.append(f"theorem {n}_brent_mod : brentModOK {n} {p} = true := by decide +kernel")
            cert.append(f"theorem {n}_correct_mod (a b : List Int) (k : Nat) (hk : k < 9) : ({p} : Int) ∣ run {n} a b k - mm a b k :=\n  correct_mod {n} {p} {n}_brent_mod a b k hk")
        cert.append("")
        entries.append(f"  ⟨\"{n}\", \"{e['file']}\", \"{e['origin']}\", \"{e['ring']}\", {d}, {r}, {sup}, {n}⟩")
    out.append("/-- One row per transcribed file: name, file in data_src, origin, ring, denominator, rank, support, scheme. -/")
    out.append("structure Entry where\n  name : String\n  file : String\n  origin : String\n  ring : String\n  den : Nat\n  rank : Nat\n  support : Nat\n  scheme : Scheme")
    out.append("def entries : List Entry := [\n" + ",\n".join(entries) + "]")
    out.append("\nend Mm3x3.Data")
    cert.append("end Mm3x3.Certificates")
    open(os.path.join(HERE, "Mm3x3Verify", "Data.lean"), "w", encoding="utf-8").write("\n".join(out) + "\n")
    open(os.path.join(HERE, "Mm3x3Verify", "Certificates.lean"), "w", encoding="utf-8").write("\n".join(cert) + "\n")
    print(f"{len(man)} schemes transcribed")

if __name__ == "__main__":
    main()
