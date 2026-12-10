/- Source: Levent Alpöge (@__alpoge__), statements_only bundle,
   https://alpo.ge/statements_only.tar.gz, announced https://x.com/__alpoge__/status/2130080183470411888.
   Retrieved 2026-12-07. UNLICENSED: no license was granted; all rights remain with the author.
   Statement only (ends in sorry), UNVERIFIED; the author says some files are garbage.
   Original file sha256: 4f9466274fd650396006e1d18a877d755c09e73ea7d721bc511311e0a1590566.
   Header added by Math-To-Manim; body unchanged. -/
import Mathlib

set_option autoImplicit false
set_option relaxedAutoImplicit false
set_option maxSynthPendingDepth 3

noncomputable section
namespace EffectiveMordellSharp

namespace AbcStatement
open NumberField Height IsDedekindDomain Real Module
variable {F : Type} [Field F] [NumberField F]

noncomputable def absoluteLogHeight (x : F) : ℝ := logHeight₁ x / finrank ℚ F

end AbcStatement

namespace Arithmetic.D
open NumberField Polynomial
variable {F : Type} [Field F]

def Smooth (N : ℕ) (G : MvPolynomial (Fin 3) F) : Prop :=
  G.IsHomogeneous N ∧ ∀ P : Fin 3 → AlgebraicClosure F, P ≠ 0 →
    ∃ i, MvPolynomial.eval P (MvPolynomial.pderiv i (MvPolynomial.map (algebraMap F (AlgebraicClosure F)) G)) ≠ 0

def SuperellipticCondition (N m : ℕ) : Prop := 2 ≤ N ∧ ∃ a : ℕ, 3 ≤ a * (N - 1) ∧ (m = a * N ∨ m + 1 = a * N)

end Arithmetic.D

namespace Arithmetic.D
open NumberField Polynomial
variable {F : Type} [Field F] [NumberField F]

def hP {σ : Type} (P : MvPolynomial σ F) : ℝ := ∑ m ∈ P.support, AbcStatement.absoluteLogHeight (P.coeff m)

def hU (f : F[X]) : ℝ := ∑ i ∈ f.support, AbcStatement.absoluteLogHeight (f.coeff i)

end Arithmetic.D

namespace Arithmetic.PlaneModel
open NumberField MvPolynomial IntermediateField Module
open scoped WithZero

abbrev AlgebraicNumbers := AlgebraicClosure ℚ

end Arithmetic.PlaneModel

namespace Arithmetic.PlaneModel
open NumberField MvPolynomial IntermediateField Module
open scoped WithZero
variable (Ω : Type) [Field Ω] [Algebra AlgebraicNumbers Ω]

def Place := {v : Valuation Ω ℤᵐ⁰ // Function.Surjective v ∧ ∀ a : AlgebraicNumbers, a ≠ 0 → v (algebraMap AlgebraicNumbers Ω a) = 1}

def Genus (g : ℕ) : Prop := ∃ N : ℤ, ∀ D : Place Ω →₀ ℤ, N ≤ D.degree →
  (finrank AlgebraicNumbers (Submodule.span AlgebraicNumbers {f : Ω | ∀ v, v.1 f ≤ WithZero.exp (D v)}) : ℤ) + g = D.degree + 1

end Arithmetic.PlaneModel

namespace Arithmetic.PlaneModel
open NumberField MvPolynomial IntermediateField Module
open scoped WithZero

def HasLargeHeight (G : MvPolynomial (Fin 2) AlgebraicNumbers) : Prop :=
  Irreducible G ∧ ∃ (Ω : Type) (_ : Field Ω) (_ : Algebra AlgebraicNumbers Ω) (x y : Ω) (g : ℕ),
    Transcendental AlgebraicNumbers x ∧ AlgebraicNumbers⟮x, y⟯ = ⊤ ∧ aeval ![x, y] G = 0 ∧ 2 ≤ g ∧ Genus Ω g

end Arithmetic.PlaneModel

namespace Arithmetic.CurveHeights
open NumberField Polynomial D

def Superelliptic : Prop := ∀ N m d : ℕ, SuperellipticCondition N m →
  ∀ (F : Type) [Field F] [NumberField F], Module.finrank ℚ F = d →
    ∀ f : F[X], Squarefree f → f.natDegree = m → ∀ s t : F, s ^ N = f.eval t →
      AbcStatement.absoluteLogHeight t ≤ (15 * (m + 1) * d : ℝ) ^ (2 * 10 ^ 8 * d) * (1 + hU f + Real.log |(discr F : ℝ)|) +
        (15 * (m + 1) * d : ℝ) ^ (4 * 10 ^ 15 * d)

def SmoothPlane : Prop := ∀ N d : ℕ, 4 ≤ N →
  ∀ (F : Type) [Field F] [NumberField F], Module.finrank ℚ F = d →
    ∀ G : MvPolynomial (Fin 3) F, Smooth N G → ∀ P : Fin 3 → F, MvPolynomial.eval P G = 0 → ∀ i j, P i ≠ 0 →
      AbcStatement.absoluteLogHeight (P j / P i) ≤ (15 * N * d : ℝ) ^ (2 * 10 ^ 8 * d) * (1 + hP G + Real.log |(discr F : ℝ)|) +
        (15 * N * d : ℝ) ^ (4 * 10 ^ 15 * d)

end Arithmetic.CurveHeights

namespace Arithmetic.IntegralPoints
open NumberField MvPolynomial IntermediateField Module PlaneModel IsDedekindDomain

def Type' (G : MvPolynomial (Fin 2) AlgebraicNumbers) (g n : ℕ) : Prop :=
  Irreducible G ∧ ∃ (Ω : Type) (_ : Field Ω) (_ : Algebra AlgebraicNumbers Ω) (x y : Ω),
    Transcendental AlgebraicNumbers x ∧ AlgebraicNumbers⟮x, y⟯ = ⊤ ∧ aeval ![x, y] G = 0 ∧ Genus Ω g ∧
      {v : Place Ω | 1 < v.1 x ∨ 1 < v.1 y}.encard = n

end Arithmetic.IntegralPoints

namespace Arithmetic.IntegralPoints.AllDegrees
open NumberField MvPolynomial Module PlaneModel IsDedekindDomain

def fieldTerm (K : Type) [Field K] [NumberField K] : ℝ :=
  Real.log |(discr K : ℝ)| / finrank ℚ K + (1 + Real.log (finrank ℚ K)) ^ 2 ^ 55

def Mordell : Prop := ∀ (δ : ℕ) (K : Type) [Field K] [NumberField K] (i : K →+* AlgebraicNumbers) (G : MvPolynomial (Fin 2) K) (H : ℝ),
  G.totalDegree ≤ δ → HasLargeHeight (map i G) → (∀ m, AbcStatement.absoluteLogHeight (G.coeff m) ≤ H) → ∀ P : Fin 2 → K, eval P G = 0 → ∀ j,
    AbcStatement.absoluteLogHeight (P j) ≤ (δ : ℝ) ^ 2 ^ 420 * (H + fieldTerm K)

def Siegel : Prop := ∀ (δ g n : ℕ) (K : Type) [Field K] [NumberField K] (i : K →+* AlgebraicNumbers) (G : MvPolynomial (Fin 2) K)
  (H : ℝ) (S : Finset (HeightOneSpectrum (𝓞 K))), G.totalDegree ≤ δ → Type' (map i G) g n → 2 < 2 * g + n →
    (∀ m, AbcStatement.absoluteLogHeight (G.coeff m) ≤ H) → ∀ P : Fin 2 → K, eval P G = 0 → (∀ v ∉ S, ∀ j, v.valuation K (P j) ≤ 1) → ∀ j,
      AbcStatement.absoluteLogHeight (P j) ≤ (δ : ℝ) ^ 2 ^ 420 *
        (H + (∑ v ∈ S, Real.log (Ideal.absNorm v.asIdeal)) / finrank ℚ K + fieldTerm K)

end Arithmetic.IntegralPoints.AllDegrees

def Special : Prop :=
  Arithmetic.CurveHeights.SmoothPlane ∧ Arithmetic.CurveHeights.Superelliptic

def AllDegrees : Prop :=
  Arithmetic.IntegralPoints.AllDegrees.Mordell ∧ Arithmetic.IntegralPoints.AllDegrees.Siegel

def Statement : Prop :=
  Special ∧ AllDegrees

theorem statement : Statement := sorry

end EffectiveMordellSharp
