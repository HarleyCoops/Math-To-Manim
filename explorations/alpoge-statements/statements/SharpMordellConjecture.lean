/- Source: Levent Alpöge (@__alpoge__), statements_only bundle,
   https://alpo.ge/statements_only.tar.gz, announced https://x.com/__alpoge__/status/2130080183470411888.
   Retrieved 2026-12-07. UNLICENSED: no license was granted; all rights remain with the author.
   Statement only (ends in sorry), UNVERIFIED; the author says some files are garbage.
   Original file sha256: 2b81a4347503fd0e9083b6356b85c414acc34b54995a08212b87ced7f29d9283.
   Header added by Math-To-Manim; body unchanged. -/
import Mathlib

set_option autoImplicit false
set_option relaxedAutoImplicit false
set_option maxSynthPendingDepth 3

namespace SharpMordellConjecture

namespace Arithmetic.VojtaInequality.EffectiveForm
open MvPolynomial

def jump (G : ℕ → ℕ) (b : ℕ) : ℕ := G^[G^[99] b] b

end Arithmetic.VojtaInequality.EffectiveForm

noncomputable section

open NumberField Height Module Polynomial

namespace Arithmetic.MilnorWood

section
variable {F : Type} [Field F] [NumberField F]

def primeSum (S : Set (FinitePlace F)) : ℝ := ∑ᶠ w ∈ S, Real.log (Ideal.absNorm w.maximalIdeal.asIdeal)

def diffHeight {d : ℕ} (y : Fin d → F) : ℝ := logHeight fun p : Fin d × Fin d => y p.1 - y p.2

end

end Arithmetic.MilnorWood

end

noncomputable section

open NumberField Module
open scoped LaurentSeries

namespace Arithmetic.MilnorWood

variable {F E : Type} [Field F] [Field E] [Algebra F E]

def IsPointedCurve (g : ℕ) (A : Subalgebra F F⸨X⸩) : Prop :=
  Algebra.Smooth F A ∧ (∀ f ∈ A, f.order ≤ 0) ∧ {k : ℕ | ∀ f ∈ A, f.order ≠ -k}.encard = g

def IsDisc (g : ℕ) {A : Subalgebra F F⸨X⸩} (v : AbsoluteValue E ℝ) (ι : A →ₐ[F] E⸨X⸩) (μ : E) : Prop := μ ≠ 0 ∧
  (∀ f : A, (ι f).order = f.1.order ∧ (ι f).leadingCoeff = μ ^ f.1.order * algebraMap F E f.1.leadingCoeff) ∧
  ∀ k ∈ Set.Icc (2 * g) (4 * g), ∃ f ∈ Submodule.span E (Set.range ι),
    f.order = -(k : ℤ) ∧ f.leadingCoeff = 1 ∧ ∀ n, v (f.coeff n) ≤ 1

def GoodReduction (g : ℕ) (A : Subalgebra F F⸨X⸩) (w : AbsoluteValue F ℝ) : Prop :=
  ∃ (ι : A →ₐ[F] F⸨X⸩) (μ : F) (O : Subring F) (B : Subalgebra O A), IsDisc g w ι μ ∧ (∀ a, a ∈ O ↔ w a ≤ 1) ∧
    (∀ f, f ∈ B ↔ ∀ n, w ((ι f).coeff n) ≤ 1) ∧ Submodule.span F (B : Set A) = ⊤ ∧ Algebra.Smooth O B

def HeightLe (g : ℕ) (A : Subalgebra F F⸨X⸩) (h : ℝ) : Prop := ∃ (E : Type) (_ : Field E) (_ : NumberField E)
  (_ : Algebra F E) (μ : InfinitePlace E → E) (ν : FinitePlace E → E),
    (∀ v, ∃ ι : A →ₐ[F] E⸨X⸩, IsDisc g v.1 ι (μ v)) ∧ (∀ v, ∃ ι : A →ₐ[F] E⸨X⸩, IsDisc g v.1 ι (ν v)) ∧
    {v : FinitePlace E | v (ν v) ≠ 1}.Finite ∧
    -(∑ v : InfinitePlace E, v.mult * Real.log (v (μ v)) + ∑ᶠ v : FinitePlace E, Real.log (v (ν v))) ≤ finrank F E * h

def PointHeightAt (g r : ℕ) (ε B : ℝ) : Prop := ∀ (F : Type) [Field F] [NumberField F], finrank ℚ F ≤ r →
  ∀ (A : Subalgebra F F⸨X⸩) (S : Finset (FinitePlace F)), IsPointedCurve g A → (∀ w ∉ S, GoodReduction g A w.1) →
    HeightLe g A ((1 + ε) * (primeSum (S : Set (FinitePlace F)) + Real.log |(NumberField.discr F : ℝ)|) + B)

end Arithmetic.MilnorWood

end

namespace Arithmetic.MilnorWood

def nestedBound (n : ℕ) : ℕ → ℕ := VojtaInequality.EffectiveForm.jump^[n] fun b => ack (4 * b + 21) (b + 5)

def PointHeightDiagonal : Prop := Computable (nestedBound 22) ∧
  ∀ s g : ℕ, 0 < g → g ≤ s → PointHeightAt g s (1 / (s + 1)) (nestedBound 22 s)

end Arithmetic.MilnorWood

noncomputable section

open NumberField Module MeasureTheory
open scoped LaurentSeries

namespace Arithmetic.MilnorWood

variable {F : Type} [Field F]

def IsPluriform (m : ℕ) (A : Subalgebra F F⸨X⸩) (η : F⸨X⸩) : Prop := (∀ n < 0, η.coeff n = 0) ∧
  η ∈ Submodule.span A (Set.range fun a : Fin m → A => ∏ i, LaurentSeries.derivative F (a i).1)

def IsIntegralForm (m : ℕ) (A : Subalgebra F F⸨X⸩) (η : F⸨X⸩) (v : AbsoluteValue F ℝ) : Prop :=
  ∀ O : ValuationSubring F⸨X⸩, (∀ a, algebraMap F F⸨X⸩ a ∈ O ↔ v a ≤ 1) → ∃ u ∈ Subfield.closure (A : Set F⸨X⸩),
    O.valuation η ≤ O.valuation (LaurentSeries.derivative F u / u) ^ m

def HasUnitMass (m : ℕ) (A : Subalgebra F F⸨X⸩) (η : F⸨X⸩) (σ : F →+* ℂ) : Prop := ∃ φ a b : A, b ≠ 0 ∧
  b.1 * η = a.1 * LaurentSeries.derivative F φ.1 ^ m ∧
    ∫⁻ T : ℂ, ∑' x : {x : A →+* ℂ // x.comp (algebraMap F A) = σ ∧ x φ = T}, ‖x.1 a / x.1 b‖ₑ ^ (2 / m : ℝ) ≤ 1

def FormsLe [NumberField F] (m : ℕ) (A : Subalgebra F F⸨X⸩) (h : ℝ) : Prop :=
  ∀ (η : InfinitePlace F → F⸨X⸩) (θ : FinitePlace F → F⸨X⸩),
    (∀ v, IsPluriform m A (η v) ∧ (η v).coeff 0 ≠ 0 ∧ ∀ σ, InfinitePlace.mk σ = v → HasUnitMass m A (η v) σ) →
    (∀ v, IsPluriform m A (θ v) ∧ (θ v).coeff 0 ≠ 0 ∧ IsIntegralForm m A (θ v) v.1) →
    {v : FinitePlace F | v ((θ v).coeff 0) ≠ 1}.Finite →
      ∑ v : InfinitePlace F, v.mult * Real.log (v ((η v).coeff 0)) +
        ∑ᶠ v : FinitePlace F, Real.log (v ((θ v).coeff 0)) ≤ h

def extend (A : Subalgebra F F⸨X⸩) (E : Type) [Field E] [Algebra F E] : Subalgebra E E⸨X⸩ :=
  Algebra.adjoin E ((fun y : F⸨X⸩ => y.map (algebraMap F E)) '' A)

end Arithmetic.MilnorWood

end

noncomputable section

open NumberField Height Module Filter IntermediateField
open scoped LaurentSeries

namespace Arithmetic.MilnorWood

section
variable (k : Type) {K : Type} [Field k] [Field K] [Algebra k K]

variable {k}

def regularOff (j : K →ₐ[k] k⸨X⸩) : Subalgebra k k⸨X⸩ := Algebra.adjoin k
  (j '' {f | ∀ P : ValuationSubring K, (∀ a, algebraMap k K a ∈ P) → (∃ y ∈ P, (j y).order < 0) → f ∈ P})

end

end Arithmetic.MilnorWood

end

noncomputable section

open NumberField Module
open scoped LaurentSeries

namespace Arithmetic.MilnorWood

variable {F E : Type} [Field F] [Field E] [Algebra F E] {n : ℕ} {A : Subalgebra F F⸨X⸩}

def IsMarkedDisc (g : ℕ) (χ : Fin n → A →ₐ[F] F) (v : AbsoluteValue E ℝ) (ι : A →ₐ[F] E⸨X⸩) (μ : E) : Prop := μ ≠ 0 ∧
  (∀ f : A, (ι f).order = f.1.order ∧ (ι f).leadingCoeff = μ ^ f.1.order * algebraMap F E f.1.leadingCoeff) ∧
  ∀ k ∈ Set.Icc (2 * g) (4 * g), ∃ (c : A →₀ E) (f : E⸨X⸩), f = (c.sum fun a e => e • ι a) ∧ f.order = -(k : ℤ) ∧
    f.leadingCoeff = 1 ∧ (∀ m, v (f.coeff m) ≤ 1) ∧ ∀ i, v (c.sum fun a e => e * algebraMap F E (χ i a)) ≤ 1

def MarkedReduction (g : ℕ) (χ : Fin n → A →ₐ[F] F) (w : AbsoluteValue F ℝ) : Prop :=
  ∃ (ι : A →ₐ[F] F⸨X⸩) (μ : F) (O : Subring F) (B : Subalgebra O A), IsDisc g w ι μ ∧ (∀ a, a ∈ O ↔ w a ≤ 1) ∧
    (∀ f, f ∈ B ↔ ∀ m, w ((ι f).coeff m) ≤ 1) ∧ Submodule.span F (B : Set A) = ⊤ ∧ Algebra.Smooth O B ∧
    ∀ i, (∀ f ∈ B, w (χ i f) ≤ 1) ∧ ∀ j ≠ i, ∃ f ∈ B, w (χ i f - χ j f) = 1

def MarkedHeightLe (g : ℕ) (χ : Fin n → A →ₐ[F] F) (h : ℝ) : Prop := ∃ (E : Type) (_ : Field E) (_ : NumberField E)
  (_ : Algebra F E) (μ : InfinitePlace E → E) (ν : FinitePlace E → E),
    (∀ v, ∃ ι : A →ₐ[F] E⸨X⸩, IsMarkedDisc g χ v.1 ι (μ v)) ∧ (∀ v, ∃ ι : A →ₐ[F] E⸨X⸩, IsMarkedDisc g χ v.1 ι (ν v)) ∧
    {v : FinitePlace E | v (ν v) ≠ 1}.Finite ∧
    -(∑ v : InfinitePlace E, v.mult * Real.log (v (μ v)) + ∑ᶠ v : FinitePlace E, Real.log (v (ν v))) ≤ finrank F E * h

def MarkedHeightAt (g n r : ℕ) (ε B : ℝ) : Prop := ∀ (F : Type) [Field F] [NumberField F], finrank ℚ F ≤ r →
  ∀ (A : Subalgebra F F⸨X⸩) (χ : Fin n → A →ₐ[F] F) (S : Finset (FinitePlace F)), IsPointedCurve g A →
    Function.Injective χ → (∀ w ∉ S, MarkedReduction g χ w.1) →
      MarkedHeightLe g χ ((1 + ε) * (primeSum (S : Set (FinitePlace F)) + Real.log |(NumberField.discr F : ℝ)|) + B)

end Arithmetic.MilnorWood

end

noncomputable section

open NumberField Module
open scoped LaurentSeries

namespace Arithmetic.MilnorWood

variable {F E : Type} [Field F] [Field E] [Algebra F E] {n : ℕ} {A : Subalgebra F F⸨X⸩}

def IsDivisorDisc (g : ℕ) (χ : Fin n → A →ₐ[F] E) (v : AbsoluteValue E ℝ) (ι : A →ₐ[F] E⸨X⸩) (μ : E) : Prop := μ ≠ 0 ∧
  (∀ f : A, (ι f).order = f.1.order ∧ (ι f).leadingCoeff = μ ^ f.1.order * algebraMap F E f.1.leadingCoeff) ∧
  ∀ k ∈ Set.Icc (2 * g) (4 * g), ∃ (c : A →₀ E) (f : E⸨X⸩), f = (c.sum fun a e => e • ι a) ∧ f.order = -(k : ℤ) ∧
    f.leadingCoeff = 1 ∧ (∀ m, v (f.coeff m) ≤ 1) ∧ ∀ i, v (c.sum fun a e => e * χ i a) ≤ 1

def DivisorReduction (g : ℕ) (I : Ideal A) (w : AbsoluteValue F ℝ) : Prop :=
  ∃ (ι : A →ₐ[F] F⸨X⸩) (μ : F) (O : Subring F) (B : Subalgebra O A), IsDisc g w ι μ ∧ (∀ a, a ∈ O ↔ w a ≤ 1) ∧
    (∀ f, f ∈ B ↔ ∀ m, w ((ι f).coeff m) ≤ 1) ∧ Submodule.span F (B : Set A) = ⊤ ∧ Algebra.Smooth O B ∧
    Module.Finite O (B ⧸ I.comap B.val) ∧ Algebra.FormallyUnramified O (B ⧸ I.comap B.val)

def DivisorHeightLe (g : ℕ) (I : Ideal A) (h : ℝ) : Prop := ∃ (E : Type) (_ : Field E) (_ : NumberField E)
  (_ : Algebra F E) (χ : Fin (finrank F (A ⧸ I)) → A →ₐ[F] E) (μ : InfinitePlace E → E) (ν : FinitePlace E → E),
    Function.Injective χ ∧ (∀ i, ∀ f ∈ I, χ i f = 0) ∧
    (∀ v, ∃ ι : A →ₐ[F] E⸨X⸩, IsDivisorDisc g χ v.1 ι (μ v)) ∧ (∀ v, ∃ ι : A →ₐ[F] E⸨X⸩, IsDivisorDisc g χ v.1 ι (ν v)) ∧
    {v : FinitePlace E | v (ν v) ≠ 1}.Finite ∧
    -(∑ v : InfinitePlace E, v.mult * Real.log (v (μ v)) + ∑ᶠ v : FinitePlace E, Real.log (v (ν v))) ≤ finrank F E * h

def DivisorHeightAt (g n r : ℕ) (ε B : ℝ) : Prop := ∀ (F : Type) [Field F] [NumberField F], finrank ℚ F ≤ r →
  ∀ (A : Subalgebra F F⸨X⸩) (I : Ideal A) (S : Finset (FinitePlace F)), IsPointedCurve g A → I ≠ ⊥ → I.IsRadical →
    finrank F (A ⧸ I) = n → (∀ w ∉ S, DivisorReduction g I w.1) →
      DivisorHeightLe g I ((1 + ε) * (primeSum (S : Set (FinitePlace F)) + Real.log |(NumberField.discr F : ℝ)|) + B)

def PairHeightWith (G : ℕ → ℕ) : Prop := ∀ s g n : ℕ, 0 < g → g + n ≤ s →
  MarkedHeightAt g n s (1 / (s + 1)) (G s) ∧ DivisorHeightAt g n s (1 / (s + 1)) (G s)

def PairHeightDiagonal : Prop := Computable (nestedBound 23) ∧ PairHeightWith (nestedBound 23)

end Arithmetic.MilnorWood

end

noncomputable section

open NumberField Module
open scoped LaurentSeries

namespace Arithmetic.MilnorWood

variable {F E : Type} [Field F] [Field E] [Algebra F E] {n : ℕ} {A : Subalgebra F F⸨X⸩}

def IsPolarForm (m : ℕ) (χ : Fin n → A →ₐ[F] F) (η : F⸨X⸩) : Prop := (∀ k < 0, η.coeff k = 0) ∧ ∃ N : ℕ, ∀ c : A,
  (∀ i, χ i c = 0) →
    c.1 ^ N * η ∈ Submodule.span A (Set.range fun a : Fin m → A => ∏ i, LaurentSeries.derivative F (a i).1)

def PolarFormsLe [NumberField F] (m : ℕ) (χ : Fin n → A →ₐ[F] F) (h : ℝ) : Prop :=
  ∀ (η : InfinitePlace F → F⸨X⸩) (θ : FinitePlace F → F⸨X⸩),
    (∀ v, IsPolarForm m χ (η v) ∧ (η v).coeff 0 ≠ 0 ∧ ∀ σ, InfinitePlace.mk σ = v → HasUnitMass m A (η v) σ) →
    (∀ v, IsPolarForm m χ (θ v) ∧ (θ v).coeff 0 ≠ 0 ∧ IsIntegralForm m A (θ v) v.1) →
    {v : FinitePlace F | v ((θ v).coeff 0) ≠ 1}.Finite →
      ∑ v : InfinitePlace F, v.mult * Real.log (v ((η v).coeff 0)) +
        ∑ᶠ v : FinitePlace F, Real.log (v ((θ v).coeff 0)) ≤ h

def SamePoints (χ : Fin n → A →ₐ[F] F) (χ' : Fin n → extend A E →ₐ[E] E) : Prop :=
  ∀ i (a : A) (a' : extend A E), a'.1 = a.1.map (algebraMap F E) → χ' i a' = algebraMap F E (χ i a)

end Arithmetic.MilnorWood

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

def Point : Type := {x : Spec (.of F) ⟶ C.X // x ≫ C.hom = 𝟙 _}

def Point.centre {C : SmoothCurve F} (x : C.Point) : C.X := x.1 (IsLocalRing.closedPoint F)

def HasGoodReduction (O : ValuationSubring F) : Prop := ∃ (𝒳 : Scheme.{0}) (t : 𝒳 ⟶ Spec (.of O)) (i : C.X ⟶ 𝒳),
  Smooth t ∧ IsProper t ∧ IsPullback i C.hom t (Spec.map (CommRingCat.ofHom O.subtype))

open NumberField IsDedekindDomain

def IsGoodOutside {F : Type} [Field F] [NumberField F] (C : SmoothCurve F) (S : Finset (HeightOneSpectrum (𝓞 F))) :
    Prop := ∀ l ∉ S, C.HasGoodReduction (l.valuation F).valuationSubring

end SmoothCurve
end Arithmetic

end

noncomputable section
namespace Arithmetic.SmoothCurve
open MilnorWood Module IntermediateField NumberField
open scoped LaurentSeries

def IsExpansion {F : Type} [Field F] {C : SmoothCurve F} (x : C.Point) (j : C.field →ₐ[F] F⸨X⸩) : Prop :=
  (∃ t, (j t).order = 1) ∧ ∀ f, 0 ≤ (j f).order ↔ f ∈ localRing x.centre

end Arithmetic.SmoothCurve

end

noncomputable section
namespace Arithmetic.SmoothCurve
open MilnorWood Module NumberField IsDedekindDomain
open scoped LaurentSeries

def HeightWith (g r : ℕ) (a b B : ℝ) : Prop := ∀ (F E : Type) [Field F] [NumberField F] [Field E] [NumberField E]
  [Algebra F E] (C : SmoothCurve F) (x : C.Point) (j : C.field →ₐ[F] F⸨X⸩) (S : Finset (HeightOneSpectrum (𝓞 F))),
  finrank ℚ F ≤ r → C.genus = g → IsExpansion x j → C.IsGoodOutside S → ∀ m : ℕ, 0 < m →
    FormsLe m (extend (regularOff j) E) (m * finrank F E *
      (a * ∑ l ∈ S, Real.log (Ideal.absNorm l.asIdeal) + b * Real.log |(discr F : ℝ)| + B))

end Arithmetic.SmoothCurve

end

noncomputable section
namespace Arithmetic.SmoothCurve
open MilnorWood CategoryTheory AlgebraicGeometry Module IntermediateField NumberField Polynomial
open scoped LaurentSeries

def VanishesAt {X : Scheme.{0}} [IsIntegral X] (x : X) (f : X.functionField) : Prop :=
  ∃ a ∈ IsLocalRing.maximalIdeal (X.presheaf.stalk x), algebraMap _ X.functionField a = f

variable {F : Type} [Field F]

def HasEtaleReduction (C : SmoothCurve F) (T : Set C.X) (O : ValuationSubring F) : Prop := ∃ (𝒳 Z : Scheme.{0})
  (t : 𝒳 ⟶ Spec (.of O)) (i : C.X ⟶ 𝒳) (z : Z ⟶ 𝒳), Smooth t ∧ IsProper t ∧
    IsPullback i C.hom t (Spec.map (CommRingCat.ofHom O.subtype)) ∧ IsClosedImmersion z ∧ Etale (z ≫ t) ∧
      i ⁻¹' Set.range z = T

variable (F) in
structure Pair : Type 1 where
  C : SmoothCurve F
  x : C.Point
  Δ : Finset C.X
  closed : ∀ y ∈ Δ, IsClosed {y}
  off : x.centre ∉ Δ

namespace Pair
variable (P : Pair F)

def degree : ℕ := ∑ y ∈ P.Δ, P.C.hom.residueDegree y

def IsGoodAt (O : ValuationSubring F) : Prop := P.C.HasEtaleReduction (insert P.x.centre P.Δ) O

def IsIdeal (j : P.C.field →ₐ[F] F⸨X⸩) (I : Ideal (regularOff j)) : Prop :=
  ∀ f (a : regularOff j), j f = a.1 → (a ∈ I ↔ ∀ y ∈ P.Δ, VanishesAt y f)

def IsPolynomial (u : P.C.field) (f : F[X]) : Prop := F⟮u⟯ = ⊤ ∧ u ∉ localRing P.x.centre ∧ f.Monic ∧
  ∀ p : F[X], f ∣ p ↔ ∀ y ∈ P.Δ, VanishesAt y (aeval u p)

end Pair

def IsValue {C : SmoothCurve F} (j : C.field →ₐ[F] F⸨X⸩) (y : C.Point) (χ : regularOff j →ₐ[F] F) : Prop :=
  ∀ f (a : regularOff j), j f = a.1 → VanishesAt y.centre (f - algebraMap F _ (χ a))

end Arithmetic.SmoothCurve

end

noncomputable section
namespace Arithmetic.SmoothCurve
open MilnorWood Module NumberField IsDedekindDomain Polynomial
open scoped LaurentSeries

section
variable {F : Type} [Field F] [NumberField F]

def Pair.IsGoodOutside (P : Pair F) (S : Finset (HeightOneSpectrum (𝓞 F))) : Prop :=
  ∀ l ∉ S, P.IsGoodAt (l.valuation F).valuationSubring

def bound (S : Finset (HeightOneSpectrum (𝓞 F))) (a b B : ℝ) : ℝ :=
  a * ∑ l ∈ S, Real.log (Ideal.absNorm l.asIdeal) + b * Real.log |(discr F : ℝ)| + B

end

def DiscHeightAt (g r : ℕ) (ε B : ℝ) : Prop := ∀ (F : Type) [Field F] [NumberField F] (C : SmoothCurve F) (x : C.Point)
  j S, finrank ℚ F ≤ r → C.genus = g → IsExpansion x j → C.IsGoodOutside S →
    HeightLe g (regularOff j) (bound S (1 + ε) (1 + ε) B)

def PairHeightAt (g n r : ℕ) (ε B : ℝ) : Prop := ∀ (F : Type) [Field F] [NumberField F] (P : Pair F) j I S,
  finrank ℚ F ≤ r → P.C.genus = g → P.degree = n → IsExpansion P.x j → P.IsIdeal j I → P.IsGoodOutside S →
    DivisorHeightLe g I (bound S (1 + ε) (1 + ε) B)

def PoleHeightAt (g n r : ℕ) (ε B : ℝ) : Prop := ∀ (F E : Type) [Field F] [NumberField F] [Field E] [NumberField E]
  [Algebra F E] (P : Pair F) j (y : Fin n → P.C.Point) (χ : Fin n → regularOff j →ₐ[F] F) S, finrank ℚ F ≤ r →
  P.C.genus = g → IsExpansion P.x j → Function.Injective y → (P.Δ : Set P.C.X) = .range (fun i => (y i).centre) →
  (∀ i, IsValue j (y i) (χ i)) → P.IsGoodOutside S → ∃ χ' : Fin n → extend (regularOff j) E →ₐ[E] E, SamePoints χ χ' ∧
    ∀ m : ℕ, 0 < m → PolarFormsLe m χ' (m * finrank F E * bound S (1 + ε) (1 + ε) B)

def LineHeightWith (n r : ℕ) (a b B : ℝ) : Prop := ∀ (F E : Type) [Field F] [NumberField F] [Field E] [NumberField E]
  [Algebra F E] (P : Pair F) u f (α : Fin n → E) S, finrank ℚ F ≤ r → P.IsPolynomial u f →
  f.map (algebraMap F E) = ∏ i, (Polynomial.X - C (α i)) → P.IsGoodOutside S → diffHeight α / finrank F E ≤ bound S a b B

end Arithmetic.SmoothCurve

end

noncomputable section
namespace Arithmetic.SmoothCurve
open MilnorWood CategoryTheory AlgebraicGeometry Module NumberField MeasureTheory PiTensorProduct KaehlerDifferential
open scoped LaurentSeries TensorProduct ENNReal

section
variable (k : Type) {K : Type} [Field k] [Field K] [Algebra k K] (m : ℕ)

def power (ω : Ω[K⁄k]) : ⨂[K]^m Ω[K⁄k] := tprod K fun _ => ω

def pluriformsOn (A : Set K) : Submodule k (⨂[K]^m Ω[K⁄k]) :=
  Submodule.span k {ω | ∃ c ∈ A, ∃ u : Fin m → K, (∀ i, u i ∈ A) ∧ ω = c • tprod K fun i => D k K (u i)}

variable {k m} in
def IsLogarithmic (ω : ⨂[K]^m Ω[K⁄k]) (v : AbsoluteValue k ℝ) : Prop := ∀ W : ValuationSubring K,
  (∀ a, algebraMap k K a ∈ W ↔ v a ≤ 1) → ∃ c ∈ W, ∃ u : K, ω = c • power k m (u⁻¹ • D k K u)

end

def HasValue {X : Scheme.{0}} [IsIntegral X] (p : Spec (.of ℂ) ⟶ X) (f : X.functionField) (z : ℂ) : Prop :=
  ∃ a, algebraMap _ X.functionField a = f ∧ Scheme.stalkClosedPointTo p a = z

variable {F : Type} [Field F] (C : SmoothCurve F)

def pluriforms (T : Set C.X) (m : ℕ) : Submodule F (⨂[C.field]^m Ω[C.field⁄F]) :=
  ⨅ y ∉ T, pluriformsOn F m (localRing y)

def mass (σ : F →+* ℂ) (m : ℕ) (s t : C.field) : ℝ≥0∞ := ∫⁻ T : ℂ, ∑' q : {q : (Spec (.of ℂ) ⟶ C.X) × ℂ //
  q.1 ≫ C.hom = Spec.map (CommRingCat.ofHom σ) ∧ HasValue q.1 t T ∧ HasValue q.1 s q.2}, ‖q.1.2‖ₑ ^ (2 / m : ℝ)

variable {C}

def IsParameter (x : C.Point) (t : C.field) : Prop := ∀ f, VanishesAt x.centre f ↔ ∃ a ∈ localRing x.centre, f = t * a

def IsSection (x : C.Point) (T : Set C.X) (m : ℕ) (t s : C.field) (a : F) : Prop :=
  s • power F m (D F _ t) ∈ C.pluriforms T m ∧ VanishesAt x.centre (s - algebraMap F _ a) ∧ a ≠ 0

def CanonicalLe [NumberField F] (x : C.Point) (T : Set C.X) (m : ℕ) (h : ℝ) : Prop := ∀ (t : C.field)
  (s : InfinitePlace F → C.field) (a : InfinitePlace F → F) (s' : FinitePlace F → C.field) (a' : FinitePlace F → F),
  IsParameter x t → (∀ v, IsSection x T m t (s v) (a v) ∧ ∀ σ, InfinitePlace.mk σ = v → C.mass σ m (s v) t ≤ 1) →
  (∀ v, IsSection x T m t (s' v) (a' v) ∧ IsLogarithmic (s' v • power F m (D F _ t)) v.1) →
  {v : FinitePlace F | v (a' v) ≠ 1}.Finite →
    ∑ v : InfinitePlace F, v.mult * Real.log (v (a v)) + ∑ᶠ v : FinitePlace F, Real.log (v (a' v)) ≤ h

def IsBaseChange {E : Type} [Field E] [Algebra F E] {C' : SmoothCurve E} (p : C'.X ⟶ C.X) : Prop :=
  IsPullback p C'.hom C.hom (Spec.map (CommRingCat.ofHom (algebraMap F E)))

def CanonicalHeightWith (g n r : ℕ) (a b B : ℝ) : Prop := ∀ (F E : Type) [Field F] [NumberField F] [Field E]
  [NumberField E] [Algebra F E] (P : Pair F) (C' : SmoothCurve E) (p : C'.X ⟶ P.C.X) (x' : C'.Point) S,
  finrank ℚ F ≤ r → P.C.genus = g → P.Δ.card = n → P.degree = n → IsBaseChange p → p x'.centre = P.x.centre →
  P.IsGoodOutside S → ∀ m : ℕ, 0 < m → CanonicalLe x' (p ⁻¹' P.Δ) m (m * finrank F E * bound S a b B)

end Arithmetic.SmoothCurve

end

noncomputable section
namespace Arithmetic.SmoothCurve
open CategoryTheory AlgebraicGeometry Module NumberField MvPolynomial KaehlerDifferential Height IsDedekindDomain

section
variable {A B : Type} [CommRing A] [CommRing B] [Algebra A B]

def jacobianWith {n : ℕ} (f : Fin n → MvPolynomial (Fin (n + 1)) A) (p : MvPolynomial (Fin (n + 1)) A) :
    MvPolynomial (Fin (n + 1)) A := (Matrix.of fun i j => pderiv j (Fin.cons (α := fun _ => _) p f i)).det

def IsDualising (δ : Derivation A B B) : Prop := ∃ (n : ℕ) (P : Algebra.Presentation A B (Fin (n + 1)) (Fin n)),
  ∀ p, δ (aeval P.val p) = aeval P.val (jacobianWith P.relation p)

def IsNodal (δ : Derivation A B B) : Prop := Algebra.FormallyUnramified A (B ⧸ Ideal.span (Set.range δ))

end

section
variable {X T : Scheme.{0}} [IsIntegral X]

def IsUnitAt (y : X) (f : X.functionField) : Prop := f ≠ 0 ∧ f ∈ localRing y ∧ f⁻¹ ∈ localRing y

def Value {L : Type} [Field L] (p : Spec (.of L) ⟶ X) (f : X.functionField) (z : L) : Prop :=
  ∃ a, algebraMap _ X.functionField a = f ∧ Scheme.stalkClosedPointTo p a = z

def IsFrame {n : ℕ} (y : X) (s : Fin n → X.functionField) (u : X.functionField) : Prop :=
  (∀ i, u * s i ∈ localRing y) ∧ ∃ i, IsUnitAt y (u * s i)

def IsImage {L : Type} [Field L] {n : ℕ} (p : Spec (.of L) ⟶ X) (s : Fin n → X.functionField) (a : Fin n → L) : Prop :=
  a ≠ 0 ∧ ∃ u, ∀ i, Value p (u * s i) (a i)

def IsPresentation {n n' : ℕ} (c : X → X.functionField) (s : Fin n → X.functionField) (r : Fin n' → X.functionField)
    (k : ℕ) : Prop := ∀ y, ∃ u, IsFrame y s u ∧ IsFrame y r (u * c y ^ k)

def Base (π : X ⟶ T) : Type := T.presheaf.stalk (π (genericPoint X))

instance (π : X ⟶ T) : CommRing (Base π) := inferInstanceAs (CommRing (T.presheaf.stalk _))

instance (π : X ⟶ T) : Algebra (Base π) X.functionField := (π.stalkMap (genericPoint X)).hom.toAlgebra

def IsNodalChart (π : X ⟶ T) (U : X.Opens) (θ : Ω[X.functionField⁄Base π]) : Prop := ∃ (V : T.Opens)
  (h : U ≤ π ⁻¹ᵁ V) (g : genericPoint X ∈ U), IsAffineOpen U ∧ IsAffineOpen V ∧ letI := (π.appLE V U h).hom.toAlgebra
    ∃ δ : Derivation Γ(T, V) Γ(X, U) Γ(X, U), IsDualising δ ∧ IsNodal δ ∧ ∀ a, D (Base π) X.functionField
      (X.presheaf.germ U _ g a) = (X.presheaf.germ U _ g (δ a) : X.functionField) • θ

end

structure NodalFamily : Type 1 where
  X : Scheme.{0}
  T : Scheme.{0}
  π : X ⟶ T
  b : T ⟶ Spec (.of ℚ)
  [integral : IsIntegral X]
  [proper : IsProper π]
  [properBase : IsProper b]
  [connected : GeometricallyConnected π]
  θ : Ω[X.functionField⁄Base π]
  ne : θ ≠ 0
  c : X → X.functionField
  chart : ∀ y, ∃ U e, y ∈ U ∧ IsNodalChart π U (e • θ) ∧ ∀ z ∈ U, IsUnitAt z (e / c z)

namespace NodalFamily
attribute [instance] integral proper properBase connected

end NodalFamily

end Arithmetic.SmoothCurve

end

noncomputable section
namespace Arithmetic.SmoothCurve
open CategoryTheory AlgebraicGeometry Module NumberField Height

def IsAmple {X T : Scheme.{0}} [IsIntegral X] (π : X ⟶ T) (c : X → X.functionField) : Prop := ∀ (O : X.Opens), ∀ y ∈ O,
  ∃ m > 0, ∃ (V : T.Opens) (s : X.functionField), π y ∈ V ∧ IsUnitAt y (s / c y ^ m) ∧
    ∀ z, π z ∈ V → s / c z ^ m ∈ localRing z ∧ (IsUnitAt z (s / c z ^ m) → z ∈ O)

structure PointedFamily : Type 1 extends NodalFamily where
  Z : Scheme.{0}
  z : Z ⟶ X
  [closed : IsClosedImmersion z]
  [etale : Etale (z ≫ π)]
  f : X → X.functionField
  equation : ∀ y, ∃ (U : X.affineOpens) (h : genericPoint X ∈ U.1) (a : Γ(X, U.1)), y ∈ U.1 ∧
    z.ker.ideal U = Ideal.span {a} ∧ ∀ w ∈ U.1, IsUnitAt w ((X.presheaf.germ U.1 _ h a : X.functionField) / f w)

structure Pair.Split {F : Type} [Field F] (P : Pair F) (E : Type) [Field E] [Algebra F E] (n : ℕ) : Type 1 where
  C : SmoothCurve E
  p : C.X ⟶ P.C.X
  x : C.Point
  y : Fin n → C.Point
  change : IsBaseChange p
  point : p x.centre = P.x.centre
  injective : Function.Injective y
  divisor : p ⁻¹' P.Δ = Set.range fun j => (y j).centre

def ForSplits (g n d : ℕ) (Q : ∀ {F E : Type} [Field F] [NumberField F] [Field E] [NumberField E] [Algebra F E]
    {P : Pair F}, P.Split E n → Finset (IsDedekindDomain.HeightOneSpectrum (𝓞 F)) → Prop) : Prop := ∀ (F E : Type)
  [Field F] [NumberField F] [Field E] [NumberField E] [Algebra F E] (P : Pair F) (σ : P.Split E n) S,
    finrank ℚ F ≤ d → P.C.genus = g → P.IsGoodOutside S → Q σ S

namespace PointedFamily
attribute [instance] closed etale
variable (Φ : PointedFamily)

def log (y : Φ.X) : Φ.X.functionField := Φ.c y / Φ.f y

def FiniteModuli (n : ℕ) : Prop := ∀ (K : Type) [Field K] (C : SmoothCurve K) (x : C.Point) (y : Fin n → C.Point),
  Function.Injective y → x ∉ Set.range y → {q : Spec (.of K) ⟶ Φ.X | ∃ i : C.X ⟶ Φ.X, IsPullback i C.hom Φ.π (q ≫ Φ.π) ∧
    x.1 ≫ i = q ∧ ∀ j, i (y j).centre ∈ Set.range Φ.z}.Finite

def HeightAt {ν ν' : ℕ} (s : Fin ν → Φ.X.functionField) (r : Fin ν' → Φ.X.functionField) (k g n d : ℕ) (ε B : ℝ) :
    Prop := ForSplits g n d fun {F E} _ _ _ _ _ {P} σ S => ∀ (t : Spec (.of E) ⟶ Φ.T) (i : σ.C.X ⟶ Φ.X) a b,
    IsPullback i σ.C.hom Φ.π t → i ⁻¹' Set.range Φ.z = σ.p ⁻¹' P.Δ → IsImage (σ.x.1 ≫ i) s a → IsImage (σ.x.1 ≫ i) r b →
      logHeight a - logHeight b ≤ k * finrank F E * bound S (1 + ε) (1 + ε) B

end PointedFamily

def PointedHeight (g n : ℕ) : Prop := ∀ (Φ : PointedFamily) (ν ν' : ℕ) (s : Fin ν → Φ.X.functionField)
  (r : Fin ν' → Φ.X.functionField) (k : ℕ), IsAmple Φ.π Φ.log → Φ.FiniteModuli n → 0 < k →
    IsPresentation Φ.log s r k → ∀ d : ℕ, ∀ ε > (0 : ℝ), ∃ B, Φ.HeightAt s r k g n d ε B

def SplittingProperties : Prop := ∀ (F : Type) [Field F] [NumberField F] (P : Pair F) (E : Type) [Field E] [NumberField E]
  [Algebra F E], (∀ n, P.Split E n → n = P.degree) ∧ ∃ (E' : Type) (_ : Field E') (_ : NumberField E')
    (_ : Algebra F E') (_ : Algebra E E') (_ : IsScalarTower F E E'), Nonempty (P.Split E' P.degree)

def DivisorFormsAt (g n d : ℕ) (ε B : ℝ) : Prop := ForSplits g n d fun {F E} _ _ _ _ _ {P} σ S => ∀ m : ℕ, 0 < m →
  CanonicalLe σ.x (σ.p ⁻¹' P.Δ) m (m * finrank F E * bound S (1 + ε) (1 + ε) B)

end Arithmetic.SmoothCurve

end

namespace Arithmetic.SmoothCurve
open Module NumberField Height

def DivisorForms : Prop := ∀ s n : ℕ,
  (2 ≤ n → n ≤ s → DivisorFormsAt 0 n s (1 / (s + 1)) (MilnorWood.nestedBound 24 s + 4 * s)) ∧
    ∀ g, 0 < g → g + n ≤ s → DivisorFormsAt g n s (1 / (s + 1)) (MilnorWood.nestedBound 23 s + 4 * s)

end Arithmetic.SmoothCurve

noncomputable section
namespace Arithmetic.SmoothCurve
open CategoryTheory AlgebraicGeometry Module NumberField Height IsDedekindDomain

def PairFunction : Type 1 := ∀ (F : Type) [Field F] [NumberField F], Pair F → ℝ

def PointedFamily.HasHeight (Φ : PointedFamily) {ν ν' : ℕ} (s : Fin ν → Φ.X.functionField)
    (r : Fin ν' → Φ.X.functionField) (k n : ℕ) {F : Type} [Field F] (P : Pair F) (w : ℝ) : Prop :=
  ∃ (E : Type) (_ : Field E) (_ : NumberField E) (_ : Algebra F E) (σ : P.Split E n) (t : Spec (.of E) ⟶ Φ.T)
    (i : σ.C.X ⟶ Φ.X) (a : Fin ν → E) (b : Fin ν' → E), IsPullback i σ.C.hom Φ.π t ∧
      i ⁻¹' Set.range Φ.z = σ.p ⁻¹' P.Δ ∧ IsImage (σ.x.1 ≫ i) s a ∧ IsImage (σ.x.1 ≫ i) r b ∧
        w = (logHeight a - logHeight b) / (k * finrank ℚ E)

def IsPsiHeight (γ n : ℕ) (h : PairFunction) : Prop := ∃ (Φ : PointedFamily) (ν ν' : ℕ)
  (s : Fin ν → Φ.X.functionField) (r : Fin ν' → Φ.X.functionField) (k : ℕ) (c : ℝ), IsAmple Φ.π Φ.log ∧
    Φ.FiniteModuli (n - 1) ∧ 0 < k ∧ IsPresentation Φ.log s r k ∧ ∀ (F : Type) [Field F] [NumberField F] (P : Pair F),
      P.C.genus = γ → P.degree = n - 1 → ∃ w, Φ.HasHeight s r k (n - 1) P w ∧ |h F P - w| ≤ c

def Pair.bad {F : Type} [Field F] [NumberField F] (P : Pair F) : Set (HeightOneSpectrum (𝓞 F)) :=
  {l | ¬ P.IsGoodAt (l.valuation F).valuationSubring}

def Pair.conductor {F : Type} [Field F] [NumberField F] (P : Pair F) : ℝ :=
  (∑ᶠ l ∈ P.bad, Real.log (Ideal.absNorm l.asIdeal) + Real.log |(discr F : ℝ)|) / finrank ℚ F

def FiniteBad : Prop := ∀ (F : Type) [Field F] [NumberField F] (P : Pair F), P.bad.Finite

def SharpMordell : Prop := ∀ γ n r : ℕ, 1 ≤ n → 1 ≤ r → 3 < 2 * γ + n → ∀ ε > (0 : ℝ), ∀ h, IsPsiHeight γ n h →
  ∃ C : ℝ, ∀ (F : Type) [Field F] [NumberField F], finrank ℚ F ≤ r → ∀ P : Pair F, P.C.genus = γ → P.degree = n - 1 →
    h F P ≤ (1 + ε) * P.conductor + C

def PsiFibre : Prop := ∃ h, IsPsiHeight 0 4 h

end Arithmetic.SmoothCurve

end

noncomputable section
namespace Arithmetic.SmoothCurve
open MilnorWood Module NumberField Polynomial

def Pair.DiscLe {F : Type} [Field F] [NumberField F] (P : Pair F) (h : ℝ) : Prop :=
  (∀ (E : Type) [Field E] [NumberField E] [Algebra F E] u f (n : ℕ) (α : Fin n → E), P.IsPolynomial u f →
    f.map (algebraMap F E) = ∏ i, (Polynomial.X - Polynomial.C (α i)) →
      diffHeight α ≤ finrank ℚ E * h) ∧
  ∀ j I, 0 < P.C.genus → IsExpansion P.x j → P.IsIdeal j I → DivisorHeightLe P.C.genus I (finrank ℚ F * h)

def ForHeights (g n : ℕ) (Q : ∀ {F : Type} [Field F] [NumberField F], Pair F → ℝ → ℝ → Prop) : Prop :=
  ∀ (Φ : PointedFamily) (ν ν' : ℕ) (s : Fin ν → Φ.X.functionField) (r : Fin ν' → Φ.X.functionField) (k : ℕ),
    IsAmple Φ.π Φ.log → 0 < k → IsPresentation Φ.log s r k → ∃ c : ℝ, ∀ (F : Type) [Field F] [NumberField F]
      (P : Pair F) (w : ℝ), P.C.genus = g → Φ.HasHeight s r k n P w → Q P w c

def WeilOfDiscs : Prop := ∀ g n, 2 < 2 * g + n → ForHeights g n fun P w c => ∀ h, P.DiscLe h → w ≤ h + c

def DiscsOfWeil : Prop := ∀ g n, 2 < 2 * g + n → ForHeights g n fun P w c => P.DiscLe (w + c)

def DiscMordell (G : ℕ → ℕ) : Prop := ∀ (s : ℕ) (F : Type) [Field F] [NumberField F] (P : Pair F), finrank ℚ F ≤ s →
  P.C.genus + P.degree ≤ s → P.DiscLe ((1 + 1 / (s + 1)) * P.conductor + G s)

def SharpMordellWith (G : ℕ → ℕ) : Prop := ∀ γ n : ℕ, 1 ≤ n → 3 < 2 * γ + n → ∀ h, IsPsiHeight γ n h → ∃ c : ℝ,
  ∀ (s : ℕ) (F : Type) [Field F] [NumberField F], finrank ℚ F ≤ s → γ + n ≤ s + 1 → ∀ P : Pair F, P.C.genus = γ →
    P.degree = n - 1 → h F P ≤ (1 + 1 / (s + 1)) * P.conductor + G s + c

end Arithmetic.SmoothCurve

end

namespace Arithmetic.SmoothCurve
open MilnorWood

def HeightAckermannBounds : Prop := ∀ s : ℕ,
  (∀ n ≤ s, LineHeightWith n s (1 + 1 / (s + 1)) (1 + 1 / (s + 1)) (ack 16 (s + 5))) ∧ ∀ g, 0 < g →
    (g ≤ s → DiscHeightAt g s (1 / (s + 1)) (ack 19 (s + 5)) ∧
      HeightWith g s (1 + 1 / (s + 1)) (1 + 1 / (s + 1)) (ack 19 (s + 5) + 4 * s)) ∧ ∀ n, g + n ≤ s →
    PairHeightAt g n s (1 / (s + 1)) (ack 19 (s + 5)) ∧ PoleHeightAt g n s (1 / (s + 1)) (ack 19 (s + 5) + 4 * s)

def CanonicalAckermannBounds : Prop := ∀ s g n : ℕ, 0 < g → g + n ≤ s →
  CanonicalHeightWith g n s (1 + 1 / (s + 1)) (1 + 1 / (s + 1)) (ack 19 (s + 5) + 4 * s)

def DivisorAckermannBounds : Prop := ∀ s n : ℕ,
  (2 ≤ n → n ≤ s → DivisorFormsAt 0 n s (1 / (s + 1)) (ack 16 (s + 5) + 4 * s)) ∧
    ∀ g, 0 < g → g + n ≤ s → DivisorFormsAt g n s (1 / (s + 1)) (ack 19 (s + 5) + 4 * s)

end Arithmetic.SmoothCurve

noncomputable section
namespace Arithmetic.SmoothCurve
open Module NumberField

structure WeilFamily : Type 1 extends PointedFamily where
  ν : ℕ
  ν' : ℕ
  s : Fin ν → X.functionField
  r : Fin ν' → X.functionField
  k : ℕ
  ample : IsAmple π toPointedFamily.log
  pos : 0 < k
  presentation : IsPresentation toPointedFamily.log s r k

def Complete : Prop := ∀ g m : ℕ, 2 < 2 * g + m → ∃ (N : ℕ) (Φ : Fin N → WeilFamily), ∀ (F : Type) [Field F]
  [NumberField F] (P : Pair F), P.C.genus = g → P.degree = m → ∃ i w, (Φ i).HasHeight (Φ i).s (Φ i).r (Φ i).k m P w

def IsHeightOfPsi (γ n : ℕ) (h : PairFunction) : Prop := ∀ Φ : WeilFamily, ∃ c : ℝ, ∀ (F : Type) [Field F]
  [NumberField F] (P : Pair F) (w : ℝ), P.C.genus = γ → Φ.HasHeight Φ.s Φ.r Φ.k (n - 1) P w → |h F P - w| ≤ c

def PsiExists : Prop := ∀ γ n : ℕ, 1 ≤ n → 3 < 2 * γ + n → ∃ h, IsHeightOfPsi γ n h ∧ ∀ h', IsHeightOfPsi γ n h' ↔
  ∃ c : ℝ, ∀ (F : Type) [Field F] [NumberField F] (P : Pair F), P.C.genus = γ → P.degree = n - 1 → |h' F P - h F P| ≤ c

def SharpMordellAll : Prop := ∀ γ n r : ℕ, 1 ≤ n → 1 ≤ r → 3 < 2 * γ + n → ∀ ε > (0 : ℝ), ∀ h, IsHeightOfPsi γ n h →
  ∃ C : ℝ, ∀ (F : Type) [Field F] [NumberField F], finrank ℚ F ≤ r → ∀ P : Pair F, P.C.genus = γ → P.degree = n - 1 →
    h F P ≤ (1 + ε) * P.conductor + C

def Comparable : Prop := ∀ (Φ Φ' : WeilFamily) (g m : ℕ), 2 < 2 * g + m → ∃ c : ℝ, ∀ (F : Type) [Field F]
  [NumberField F] (P : Pair F) (w w' : ℝ), P.C.genus = g → Φ.HasHeight Φ.s Φ.r Φ.k m P w →
    Φ'.HasHeight Φ'.s Φ'.r Φ'.k m P w' → w ≤ w' + c

def SharpMordellAllWith (G : ℕ → ℕ) : Prop := ∀ γ n : ℕ, 1 ≤ n → 3 < 2 * γ + n → ∀ h, IsHeightOfPsi γ n h → ∃ c : ℝ,
  ∀ (s : ℕ) (F : Type) [Field F] [NumberField F], finrank ℚ F ≤ s → γ + n ≤ s + 1 → ∀ P : Pair F, P.C.genus = γ →
    P.degree = n - 1 → h F P ≤ (1 + 1 / (s + 1)) * P.conductor + G s + c

def PsiOfOne : Prop := ∀ γ n : ℕ, 1 ≤ n → 3 < 2 * γ + n → ∀ h, IsPsiHeight γ n h → IsHeightOfPsi γ n h

end Arithmetic.SmoothCurve

end

noncomputable section
namespace Arithmetic.SmoothCurve
open Module NumberField

def discHeight : PairFunction := fun _ _ _ P => sInf {h | P.DiscLe h}

def DiscIsPsi : Prop := ∀ γ n : ℕ, 1 ≤ n → 3 < 2 * γ + n → IsHeightOfPsi γ n discHeight

def SharpMordellDisc (G : ℕ → ℕ) : Prop := ∀ (s : ℕ) (F : Type) [Field F] [NumberField F] (P : Pair F),
  finrank ℚ F ≤ s → 2 < 2 * P.C.genus + P.degree → P.C.genus + P.degree ≤ s →
    discHeight F P ≤ (1 + 1 / (s + 1)) * P.conductor + G s

end Arithmetic.SmoothCurve

end

namespace Arithmetic.SmoothCurve
open Module NumberField

def SharpMordellExplicit (G : ℕ → ℕ) : Prop := ∀ γ n : ℕ, 1 ≤ n → 3 < 2 * γ + n → IsHeightOfPsi γ n discHeight ∧
  ∀ (r s : ℕ) (ε : ℝ), r ≤ s → γ + n ≤ s + 1 → 1 ≤ ε * (s + 1) → ∀ (F : Type) [Field F] [NumberField F],
    finrank ℚ F ≤ r → ∀ P : Pair F, P.C.genus = γ → P.degree = n - 1 → discHeight F P ≤ (1 + ε) * P.conductor + G s

end Arithmetic.SmoothCurve

def ExplicitInequalities : Prop :=
  (Arithmetic.SmoothCurve.SharpMordellExplicit fun s => ack 19 (s + 5)) ∧
    Arithmetic.SmoothCurve.SharpMordellAllWith fun s => ack 19 (s + 5)

def SharpInequality : Prop :=
  Arithmetic.SmoothCurve.PsiExists ∧ Arithmetic.SmoothCurve.SharpMordellAll ∧ Arithmetic.SmoothCurve.FiniteBad

def Comparisons : Prop :=
  Arithmetic.SmoothCurve.Complete ∧ Arithmetic.SmoothCurve.Comparable ∧ Arithmetic.SmoothCurve.PsiOfOne ∧
    Arithmetic.SmoothCurve.SharpMordellAllWith (Arithmetic.MilnorWood.nestedBound 24)

def Least : Prop := ∀ (F : Type) [Field F] [NumberField F] (P : Arithmetic.SmoothCurve.Pair F),
  2 < 2 * P.C.genus + P.degree → IsGLB {h | P.DiscLe h} (Arithmetic.SmoothCurve.discHeight F P)

def ExplicitConstantsForm : Prop :=
  Arithmetic.SmoothCurve.DiscIsPsi ∧ Arithmetic.SmoothCurve.SharpMordellDisc (Arithmetic.MilnorWood.nestedBound 24) ∧
    Arithmetic.SmoothCurve.DiscsOfWeil ∧ Least

def AckermannBounds : Prop :=
  (Arithmetic.SmoothCurve.SharpMordellWith fun s => ack 19 (s + 5)) ∧
  (Arithmetic.SmoothCurve.DiscMordell fun s => ack 19 (s + 5)) ∧
  Arithmetic.SmoothCurve.HeightAckermannBounds ∧ Arithmetic.SmoothCurve.CanonicalAckermannBounds ∧ Arithmetic.SmoothCurve.DivisorAckermannBounds

def AuxiliaryInequalities : Prop :=
  Arithmetic.SmoothCurve.WeilOfDiscs ∧ Arithmetic.SmoothCurve.PsiFibre ∧ Arithmetic.SmoothCurve.SharpMordell

def Families : Prop :=
  (∀ g n : ℕ, 2 < 2 * g + n → Arithmetic.SmoothCurve.PointedHeight g n) ∧
  Arithmetic.SmoothCurve.DivisorForms ∧
  Arithmetic.SmoothCurve.SplittingProperties

def Rings : Prop :=
  Arithmetic.MilnorWood.PointHeightDiagonal ∧ Arithmetic.MilnorWood.PairHeightDiagonal

def Statement : Prop :=
  ExplicitInequalities ∧ SharpInequality ∧ Comparisons ∧ ExplicitConstantsForm ∧ AckermannBounds ∧ AuxiliaryInequalities ∧ Families ∧ Rings

theorem statement : Statement := sorry

end SharpMordellConjecture
