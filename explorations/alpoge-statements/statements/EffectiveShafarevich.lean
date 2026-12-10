/- Source: Levent Alpöge (@__alpoge__), statements_only bundle,
   https://alpo.ge/statements_only.tar.gz, announced https://x.com/__alpoge__/status/2130080183470411888.
   Retrieved 2026-12-07. UNLICENSED: no license was granted; all rights remain with the author.
   Statement only (ends in sorry), UNVERIFIED; the author says some files are garbage.
   Original file sha256: 6db94726324e3b09d3a19411c5a3735c53e7ee6b5bfbd566e4d5012b16be32dd.
   Header added by Math-To-Manim; body unchanged. -/
import Mathlib

set_option autoImplicit false
set_option relaxedAutoImplicit false
set_option maxSynthPendingDepth 3

namespace EffectiveShafarevich

namespace AbcStatement

open NumberField Height IsDedekindDomain Real Module

variable {F : Type} [Field F] [NumberField F]

noncomputable def absoluteLogHeight (x : F) : ℝ := logHeight₁ x / finrank ℚ F

end AbcStatement

noncomputable section

namespace Arithmetic.CurveReduction

open NumberField IsDedekindDomain IntermediateField Module AbcStatement

def HasPlaneModel (F : Type) [Field F] [NumberField F] (K : Type) [Field K] [Algebra F K] (n : ℕ) (B : ℝ) : Prop :=
  ∃ (z : Fin 2 → K) (G : MvPolynomial (Fin 2) F), adjoin F (Set.range z) = ⊤ ∧ Irreducible G ∧
    MvPolynomial.aeval z G = 0 ∧ G.totalDegree ≤ n ∧ ∑ m ∈ G.support, absoluteLogHeight (G.coeff m) ≤ B

def conductorSize (F : Type) [Field F] [NumberField F] (S : Finset (HeightOneSpectrum (𝓞 F))) : ℝ :=
  1 + (∑ l ∈ S, Real.log (Ideal.absNorm l.asIdeal)) / finrank ℚ F + Real.log |(discr F : ℝ)|

end Arithmetic.CurveReduction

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

def HasGoodReduction (O : ValuationSubring F) : Prop := ∃ (𝒳 : Scheme.{0}) (t : 𝒳 ⟶ Spec (.of O)) (i : C.X ⟶ 𝒳),
  Smooth t ∧ IsProper t ∧ IsPullback i C.hom t (Spec.map (CommRingCat.ofHom O.subtype))

open NumberField IsDedekindDomain

def IsGoodOutside {F : Type} [Field F] [NumberField F] (C : SmoothCurve F) (S : Finset (HeightOneSpectrum (𝓞 F))) :
    Prop := ∀ l ∉ S, C.HasGoodReduction (l.valuation F).valuationSubring

end SmoothCurve

end Arithmetic

end

namespace Arithmetic.SmoothCurve

open CurveReduction Module NumberField IsDedekindDomain IntermediateField Filter

def SmallModel (A : ℕ → ℕ) : Prop := ∀ (F : Type) [Field F] [NumberField F] (C : SmoothCurve F)
  (S : Finset (HeightOneSpectrum (𝓞 F))), 2 ≤ C.genus → C.IsGoodOutside S →
    HasPlaneModel F C.field (8 * C.genus - 8) (A (C.genus + finrank ℚ F) * conductorSize F S)

end Arithmetic.SmoothCurve

def Statement : Prop :=
  Arithmetic.SmoothCurve.SmallModel (fun b => ack 28 (b + 5))

theorem statement : Statement := sorry

end EffectiveShafarevich
