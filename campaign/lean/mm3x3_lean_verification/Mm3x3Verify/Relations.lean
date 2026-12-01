/-
Mm3x3Verify/Relations.lean

Kernel-checked relations between the transcribed schemes (all by `decide +kernel`):
  * the three support-138 schemes R, A and B have the same reduction modulo 3 (same frame, up to product order
    and rescaling), and it is the stored mod-3 scheme ours138_mod3;
  * the reductions of R modulo 5, 7, 11 and 13 are the stored files of the study;
  * the reductions of the four support-139 classes modulo 5 and 7 are the stored files;
  * the Phase 5 gate outputs g_maxsat_m4 and g_rc2_m4 are images of R under explicit diagonal changes of basis;
  * the gate outputs g_inc_m4 and g_maxsat_m3 are the schemes A and B, and the text and JSON copies agree;
  * R, A and B are three different schemes (different canonical forms over Q).
-/
import Mm3x3Verify.Basic
import Mm3x3Verify.Canon
import Mm3x3Verify.Data

namespace Mm3x3.Relations
open Mm3x3 Mm3x3.Data

theorem mod3_R_eq_A : canonMod 3 8 R = canonMod 3 8 A := by decide +kernel
theorem mod3_R_eq_B : canonMod 3 8 R = canonMod 3 8 B := by decide +kernel
theorem mod3_R_eq_file : canonMod 3 8 R = canonMod 3 1 Ours138_mod3 := by decide +kernel
theorem mod5_R_eq_file : canonMod 5 8 R = canonMod 5 1 Ours138_mod5 := by decide +kernel
theorem mod7_R_eq_file : canonMod 7 8 R = canonMod 7 1 Ours138_mod7 := by decide +kernel
theorem mod11_R_eq_file : canonMod 11 8 R = canonMod 11 1 Ours138_mod11 := by decide +kernel
theorem mod13_R_eq_file : canonMod 13 8 R = canonMod 13 1 Ours138_mod13 := by decide +kernel

theorem mod5_Smirnov : canonMod 5 1 Smirnov = canonMod 5 1 Smirnov_mod5 := by decide +kernel
theorem mod7_Smirnov : canonMod 7 1 Smirnov = canonMod 7 1 Smirnov_mod7 := by decide +kernel
theorem mod5_LaneA : canonMod 5 1 LaneA139 = canonMod 5 1 LaneA139_mod5 := by decide +kernel
theorem mod7_LaneA : canonMod 7 1 LaneA139 = canonMod 7 1 LaneA139_mod7 := by decide +kernel
theorem mod5_C235e : canonMod 5 1 C235e = canonMod 5 1 C235e_mod5 := by decide +kernel
theorem mod7_C235e : canonMod 7 1 C235e = canonMod 7 1 C235e_mod7 := by decide +kernel
theorem mod5_ClassD : canonMod 5 1 ClassD = canonMod 5 1 ClassD_mod5 := by decide +kernel
theorem mod7_ClassD : canonMod 7 1 ClassD = canonMod 7 1 ClassD_mod7 := by decide +kernel

def q (n : Int) (d : Int := 1) : QQ := QQ.ofFrac n d

/-- g_maxsat_m4 = R under X = diag(4, -2, 1), Y = diag(-2, 1, 1), Z = diag(-1/2, 1, 1). -/
theorem gate_maxsat_m4_is_gauge_of_R :
    canonQ (gaugeScheme (diagQ (q 4) (q (-2)) (q 1)) (diagQ (q 1 4) (q (-1) 2) (q 1))
                        (diagQ (q (-2)) (q 1) (q 1)) (diagQ (q (-1) 2) (q 1) (q 1))
                        (diagQ (q (-1) 2) (q 1) (q 1)) (diagQ (q (-2)) (q 1) (q 1)) (toQ 8 R))
      = canonQ (toQ 8 G_maxsat_m4) := by decide +kernel

/-- g_rc2_m4 = R under X = diag(4, -8, 1), Y = identity, Z = diag(1/4, 1, 1). -/
theorem gate_rc2_m4_is_gauge_of_R :
    canonQ (gaugeScheme (diagQ (q 4) (q (-8)) (q 1)) (diagQ (q 1 4) (q (-1) 8) (q 1))
                        idQ idQ
                        (diagQ (q 1 4) (q 1) (q 1)) (diagQ (q 4) (q 1) (q 1)) (toQ 8 R))
      = canonQ (toQ 4 G_rc2_m4) := by decide +kernel

theorem gate_inc_m4_is_A : canonQ (toQ 8 G_inc_m4) = canonQ (toQ 8 A) := by decide +kernel
theorem gate_maxsat_m3_is_B : canonQ (toQ 8 G_maxsat_m3) = canonQ (toQ 8 B) := by decide +kernel
theorem A_txt_is_A : canonQ (toQ 8 A_txt) = canonQ (toQ 8 A) := by decide +kernel
theorem B_txt_is_B : canonQ (toQ 8 B_txt) = canonQ (toQ 8 B) := by decide +kernel
/-- The hill-format file smirnov139_solution.json, labelled "Smirnov 2013" in the inherited handover, is product for
    product the scheme stored in laneA_139.txt and ours139.txt (the "Lane A" class of the study).  It is not the scheme
    stored in smirnov.txt.  The four-class statement of the study is unaffected; only the attribution of names is. -/
theorem smirnov_json_is_laneA : canonQ (toQ 1 Smirnov_json) = canonQ (toQ 1 LaneA139) := by decide +kernel
theorem laneA_is_ours139 : canonQ (toQ 1 LaneA139) = canonQ (toQ 1 Ours139) := by decide +kernel
theorem smirnov_json_ne_smirnov_txt : canonQ (toQ 1 Smirnov_json) ≠ canonQ (toQ 1 Smirnov) := by decide +kernel

theorem R_ne_A : canonQ (toQ 8 R) ≠ canonQ (toQ 8 A) := by decide +kernel
theorem R_ne_B : canonQ (toQ 8 R) ≠ canonQ (toQ 8 B) := by decide +kernel
theorem A_ne_B : canonQ (toQ 8 A) ≠ canonQ (toQ 8 B) := by decide +kernel

end Mm3x3.Relations
