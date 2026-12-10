/- Source: Levent Alpöge (@__alpoge__), statements_only bundle,
   https://alpo.ge/statements_only.tar.gz, announced https://x.com/__alpoge__/status/2130080183470411888.
   Retrieved 2026-12-07. UNLICENSED: no license was granted; all rights remain with the author.
   Statement only (ends in sorry), UNVERIFIED; the author says some files are garbage.
   Original file sha256: d354dfbd3fbecd32f074da5291bb9b642f463c50a55f3ad24ce0c7504d61107a.
   Header added by Math-To-Manim; body unchanged. -/
import Mathlib

set_option autoImplicit false
set_option relaxedAutoImplicit false
set_option maxSynthPendingDepth 3

noncomputable section
namespace PolynomialValues

namespace Arithmetic.Deduction.BinaryValues
open MvPolynomial

abbrev BinaryPolynomial : Type := MvPolynomial (Fin 2) ℚ

def evaluation (f : BinaryPolynomial) (z : ℚ × ℚ) : ℚ := eval ![z.1, z.2] f

def integerEvaluation (f : BinaryPolynomial) (z : ℤ × ℤ) : ℚ := evaluation f ((z.1 : ℚ), (z.2 : ℚ))

def LandauFew (f : BinaryPolynomial) : Prop := ∃ C : ℝ, ∀ N : ℝ, 2 ≤ N → ∀ T : Finset ℚ,
  (∀ r ∈ T, r ∈ Set.range (integerEvaluation f) ∧ |(r : ℝ)| ≤ N) → (T.card : ℝ) ≤ C * N / Real.sqrt (Real.log N)

def FewIfBelow : Prop := ∀ f : BinaryPolynomial, BddBelow (Set.range (integerEvaluation f)) → LandauFew f

end Arithmetic.Deduction.BinaryValues

namespace Arithmetic.Deduction.SectorPacking
open MvPolynomial Arithmetic.Deduction.BinaryValues

def SectorPacking : Prop := ∀ (α : ℝ) (f : MvPolynomial (Fin 2) ℝ), 0 < α →
  Set.BijOn (fun z : ℕ × ℕ => eval ![(z.1 : ℝ), (z.2 : ℝ)] f) {z | (z.2 : ℝ) ≤ α * z.1} (Set.range (Nat.cast : ℕ → ℝ)) →
    f.totalDegree = 2 ∧ ¬ Irrational α

end Arithmetic.Deduction.SectorPacking

namespace Arithmetic.Deduction.AnySector
open MvPolynomial Arithmetic.Deduction.BinaryValues Arithmetic.Deduction.SectorPacking

def sector (s t : ℝ) : Set (ℝ × ℝ) :=
  {z | ∃ r θ : ℝ, 0 ≤ r ∧ s ≤ θ ∧ θ ≤ t ∧ z = (r * Real.cos θ, r * Real.sin θ)}

def DegreeTwo : Prop := ∀ (s t : ℝ) (f : MvPolynomial (Fin 2) ℝ), s < t →
  Set.BijOn (fun z : ℤ × ℤ => eval ![(z.1 : ℝ), (z.2 : ℝ)] f) {z | ((z.1 : ℝ), (z.2 : ℝ)) ∈ sector s t}
    (Set.range (Nat.cast : ℕ → ℝ)) → f.totalDegree = 2

end Arithmetic.Deduction.AnySector

def FewValues : Prop :=
  Arithmetic.Deduction.BinaryValues.FewIfBelow

def Sectors : Prop :=
  Arithmetic.Deduction.AnySector.DegreeTwo ∧ Arithmetic.Deduction.SectorPacking.SectorPacking

def Statement : Prop :=
  FewValues ∧ Sectors

theorem statement : Statement := sorry

end PolynomialValues
