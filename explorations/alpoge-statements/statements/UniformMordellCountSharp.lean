/- Source: Levent Alpöge (@__alpoge__), statements_only bundle,
   https://alpo.ge/statements_only.tar.gz, announced https://x.com/__alpoge__/status/2130080183470411888.
   Retrieved 2026-12-07. UNLICENSED: no license was granted; all rights remain with the author.
   Statement only (ends in sorry), UNVERIFIED; the author says some files are garbage.
   Original file sha256: 1db181196e4639ca695b149fec110603ae04a3df9f9116caba7b37e355166a19.
   Header added by Math-To-Manim; body unchanged. -/
import Mathlib

set_option autoImplicit false
set_option relaxedAutoImplicit false
set_option maxSynthPendingDepth 3

namespace UniformMordellCountSharp

namespace AbcStatement

open NumberField Height IsDedekindDomain Real Module

variable {F : Type} [Field F] [NumberField F]

noncomputable def absoluteLogHeight (x : F) : ℝ := logHeight₁ x / finrank ℚ F

end AbcStatement

noncomputable section
namespace Corollaries.Curves
open NumberField Module Polynomial IntermediateField

section Defs
variable (k K : Type) [Field k] [Field K] [Algebra k K]

variable {k K}

structure IsModel (G : k[X][X]) (t y : K) : Prop where
  transcendental : Transcendental k t
  adjoin_eq : k⟮t, y⟯ = ⊤
  root : G.eval₂ (aeval t : k[X] →ₐ[k] K).toRingHom y = 0
  natDegree_pos : 0 < G.natDegree
  natDegree_eq : G.natDegree = finrank k⟮t⟯ K

def DegreeLe (G : k[X][X]) (n : ℕ) : Prop := G.natDegree ≤ n ∧ ∀ i, (G.coeff i).natDegree ≤ n
end Defs

def height {F : Type} [Field F] [NumberField F] (G : F[X][X]) : ℝ :=
  ∑ i ∈ G.support, ∑ j ∈ (G.coeff i).support, AbcStatement.absoluteLogHeight ((G.coeff i).coeff j)

end Corollaries.Curves

end

namespace Arithmetic.CurveBounds

def strongBound (g : ℕ) : ℕ := ack 18 (g + 5)

end Arithmetic.CurveBounds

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

def Point : Type := {x : Spec (.of F) ⟶ C.X // x ≫ C.hom = 𝟙 _}

open NumberField IsDedekindDomain

def UniformPoints (G : ℕ → ℕ) : Prop := ∀ (F : Type) [Field F] [NumberField F] (C : SmoothCurve F), 2 ≤ C.genus →
  ENat.card C.Point ≤ G (C.genus + finrank ℚ F)

end SmoothCurve
end Arithmetic

end

namespace Arithmetic.SmoothCurve
open Corollaries.Curves Module NumberField Polynomial

def UniformModel (G : ℕ → ℕ) : Prop := ∀ (F : Type) [Field F] [NumberField F] (C : SmoothCurve F), 2 ≤ C.genus →
  G C.genus < ENat.card C.Point → ∃ (P : F[X][X]) (t y : C.field), IsModel P t y ∧ Corollaries.Curves.DegreeLe P (G C.genus) ∧
    height P ≤ G (C.genus + finrank ℚ F) * (1 + Real.log |(discr F : ℝ)|)

end Arithmetic.SmoothCurve

def Count : Prop :=
  Arithmetic.SmoothCurve.UniformPoints fun b => ack 11 (b + 5)

def Model : Prop :=
  Arithmetic.SmoothCurve.UniformModel Arithmetic.CurveBounds.strongBound

def Statement : Prop :=
  Count ∧ Model

theorem statement : Statement := sorry

end UniformMordellCountSharp
