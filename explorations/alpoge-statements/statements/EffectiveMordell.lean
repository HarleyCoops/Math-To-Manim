/- Source: Levent Alpöge (@__alpoge__), statements_only bundle,
   https://alpo.ge/statements_only.tar.gz, announced https://x.com/__alpoge__/status/2130080183470411888.
   Retrieved 2026-12-07. UNLICENSED: no license was granted; all rights remain with the author.
   Statement only (ends in sorry), UNVERIFIED; the author says some files are garbage.
   Original file sha256: ce2d991133cb7bb241af7d03752acc94153e3a9bbf44dcb7d242ba00b6bf226a.
   Header added by Math-To-Manim; body unchanged. -/
import Mathlib

set_option autoImplicit false
set_option relaxedAutoImplicit false
set_option maxSynthPendingDepth 3

namespace EffectiveMordell

namespace AbcStatement

open NumberField Height IsDedekindDomain Real Module

variable {F : Type} [Field F] [NumberField F]

noncomputable def absoluteLogHeight (x : F) : ℝ := logHeight₁ x / finrank ℚ F

end AbcStatement

noncomputable section
namespace Arithmetic.PlaneModel
open NumberField MvPolynomial IntermediateField Module
open scoped WithZero

abbrev AlgebraicNumbers := AlgebraicClosure ℚ

section
variable (Ω : Type) [Field Ω] [Algebra AlgebraicNumbers Ω]

def Place := {v : Valuation Ω ℤᵐ⁰ // Function.Surjective v ∧ ∀ a : AlgebraicNumbers, a ≠ 0 → v (algebraMap AlgebraicNumbers Ω a) = 1}

def Genus (g : ℕ) : Prop := ∃ N : ℤ, ∀ D : Place Ω →₀ ℤ, N ≤ D.degree →
  (finrank AlgebraicNumbers (Submodule.span AlgebraicNumbers {f : Ω | ∀ v, v.1 f ≤ WithZero.exp (D v)}) : ℤ) + g = D.degree + 1
end

def HasLargeHeight (G : MvPolynomial (Fin 2) AlgebraicNumbers) : Prop :=
  Irreducible G ∧ ∃ (Ω : Type) (_ : Field Ω) (_ : Algebra AlgebraicNumbers Ω) (x y : Ω) (g : ℕ),
    Transcendental AlgebraicNumbers x ∧ AlgebraicNumbers⟮x, y⟯ = ⊤ ∧ aeval ![x, y] G = 0 ∧ 2 ≤ g ∧ Genus Ω g

end Arithmetic.PlaneModel

end

noncomputable section
namespace Arithmetic.CurveHeights
open NumberField Polynomial

def Plane : Prop := ∀ (d δ : ℕ) (K : Type) [Field K] [NumberField K] (i : K →+* PlaneModel.AlgebraicNumbers)
  (G : MvPolynomial (Fin 2) K) (H : ℝ), Module.finrank ℚ K = d → G.totalDegree ≤ δ →
    PlaneModel.HasLargeHeight (MvPolynomial.map i G) → (∀ m, AbcStatement.absoluteLogHeight (G.coeff m) ≤ H) →
    ∀ P : Fin 2 → K, MvPolynomial.eval P G = 0 → ∀ j,
      AbcStatement.absoluteLogHeight (P j) ≤ (15 * δ * d : ℝ) ^ (2 * 10 ^ 9 * d) * (1 + H + Real.log |(discr K : ℝ)|) +
        (15 * δ * d : ℝ) ^ (4 * 10 ^ 16 * d)

end Arithmetic.CurveHeights

end

noncomputable section
namespace Arithmetic
open CategoryTheory AlgebraicGeometry Module

def SmoothCurve.formsOn (k : Type) {K : Type} [Field k] [Field K] [Algebra k K] (A : Set K) : Submodule k Ω[K⁄k] :=
  Submodule.span k {s | ∃ c ∈ A, ∃ u ∈ A, s = c • KaehlerDifferential.D k K u}

def SmoothCurve.constants {R : Type} [CommRing R] {X : Scheme.{0}} [IsIntegral X] (t : X ⟶ Spec (.of R)) :
    R →+* X.functionField :=
  ((Scheme.ΓSpecIso (.of R)).inv ≫ t.appTop ≫ X.presheaf.germ ⊤ (genericPoint X) trivial).hom

def SmoothCurve.localRing {X : Scheme.{0}} [IsIntegral X] (x : X) : Subring X.functionField :=
  (algebraMap (X.presheaf.stalk x) X.functionField).range

structure SmoothCurve (F : Type) [Field F] : Type 1 where
  X : Scheme.{0}
  hom : X ⟶ Spec (.of F)
  [smooth : SmoothOfRelativeDimension 1 hom]
  [proper : IsProper hom]
  [integral : GeometricallyIntegral hom]

namespace SmoothCurve
attribute [instance] smooth proper integral
variable {F : Type} [Field F] (C : SmoothCurve F)

instance : IsIntegral C.X := GeometricallyIntegral.isIntegral_of_subsingleton C.hom

abbrev field : Type := C.X.functionField

instance : Algebra F C.field := (constants C.hom).toAlgebra

def forms : Submodule F Ω[C.field⁄F] := ⨅ x : C.X, formsOn F (localRing x)

def genus : ℕ := finrank F C.forms

end SmoothCurve
end Arithmetic

end

namespace Arithmetic.SmoothCurve
open PlaneModel MvPolynomial IntermediateField

def PlaneGenus : Prop := ∀ G : MvPolynomial (Fin 2) AlgebraicNumbers, HasLargeHeight G ↔ Irreducible G ∧
  ∃ (C : SmoothCurve AlgebraicNumbers) (x y : C.field), Transcendental AlgebraicNumbers x ∧ AlgebraicNumbers⟮x, y⟯ = ⊤ ∧ aeval ![x, y] G = 0 ∧ 2 ≤ C.genus

end Arithmetic.SmoothCurve

def Statement : Prop :=
  Arithmetic.CurveHeights.Plane ∧ Arithmetic.SmoothCurve.PlaneGenus

open Arithmetic Arithmetic.PlaneModel MvPolynomial IntermediateField in
def HasModel (G : MvPolynomial (Fin 2) AlgebraicNumbers) : Prop := Irreducible G ∧
  ∃ (C : SmoothCurve AlgebraicNumbers) (x y : C.field), Transcendental AlgebraicNumbers x ∧ AlgebraicNumbers⟮x, y⟯ = ⊤ ∧ aeval ![x, y] G = 0 ∧ 2 ≤ C.genus

open NumberField Polynomial in
def JointStatement : Prop := ∀ (d δ : ℕ) (K : Type) [Field K] [NumberField K] (i : K →+* Arithmetic.PlaneModel.AlgebraicNumbers)
  (G : MvPolynomial (Fin 2) K) (H : ℝ), Module.finrank ℚ K = d → G.totalDegree ≤ δ →
    HasModel (MvPolynomial.map i G) → (∀ m, AbcStatement.absoluteLogHeight (G.coeff m) ≤ H) →
    ∀ P : Fin 2 → K, MvPolynomial.eval P G = 0 → ∀ j,
      AbcStatement.absoluteLogHeight (P j) ≤ (15 * δ * d : ℝ) ^ (2 * 10 ^ 9 * d) * (1 + H + Real.log |(discr K : ℝ)|) +
        (15 * δ * d : ℝ) ^ (4 * 10 ^ 16 * d)

theorem statement : Statement := sorry

end EffectiveMordell
