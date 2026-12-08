/- Source: Levent Alpöge (@__alpoge__), statements_only bundle,
   https://alpo.ge/statements_only.tar.gz, announced https://x.com/__alpoge__/status/2130080183470411888.
   Retrieved 2026-12-07. UNLICENSED: no license was granted; all rights remain with the author.
   Statement only (ends in sorry), UNVERIFIED; the author says some files are garbage.
   Original file sha256: a753bc1bb1db405210164e92c3853bb2bdc9b36cba8c22ea7befaa2a34f4ca43.
   Header added by Math-To-Manim; body unchanged. -/
import Mathlib

set_option autoImplicit false
set_option relaxedAutoImplicit false
set_option maxSynthPendingDepth 3

namespace ShafarevichVarieties

noncomputable section

open MvPolynomial NumberField IsDedekindDomain

namespace SmoothHypersurfaces

def IsSmoothForm {A : Type} [CommRing A] {n : ℕ} (F : MvPolynomial (Fin n) A) : Prop :=
  ∀ (k : Type) [Field k] (φ : A →+* k) (x : Fin n → k), eval₂ φ x F = 0 → (∀ i, eval₂ φ x (pderiv i F) = 0) → x = 0

def subst {A : Type} [CommRing A] {n : ℕ} (g : Matrix (Fin n) (Fin n) A) (F : MvPolynomial (Fin n) A) :
    MvPolynomial (Fin n) A := aeval (fun i => ∑ j, C (g i j) * X j) F

end SmoothHypersurfaces

end

noncomputable section

open MvPolynomial NumberField IsDedekindDomain

namespace SmoothHypersurfaces.Quantitative

def GoodReduction {n : ℕ} {K : Type} [Field K] [NumberField K] (v : HeightOneSpectrum (𝓞 K))
    (F : MvPolynomial (Fin n) K) : Prop := ∃ (a : Kˣ) (g : GL (Fin n) K)
  (F₀ : MvPolynomial (Fin n) (v.valuation K).valuationSubring),
    map (v.valuation K).valuationSubring.subtype F₀ = C (a : K) * subst g.val F ∧ IsSmoothForm F₀

end SmoothHypersurfaces.Quantitative

end

noncomputable section

open MvPolynomial NumberField IsDedekindDomain Module

namespace SmoothHypersurfaces.EffectiveCase

def cond {K : Type} [Field K] [NumberField K] (S : Finset (HeightOneSpectrum (𝓞 K))) : ℝ :=
  1 + ∑ v ∈ S, Real.log (Ideal.absNorm v.asIdeal) + Real.log |(discr K : ℝ)|

def Szpiro : Prop := ∃ G : ℕ → ℕ, Computable G ∧ ∀ (n d : ℕ), 3 ≤ d → ∀ (K : Type) [Field K] [NumberField K]
  (S : Finset (HeightOneSpectrum (𝓞 K))) (F : MvPolynomial (Fin n) K), F.IsHomogeneous d →
  (∀ v ∉ S, Quantitative.GoodReduction v F) → ∃ (a : Kˣ) (g : GL (Fin n) K), ∀ α,
    Height.logHeight₁ ((C (a : K) * subst g.val F).coeff α) ≤ (2 * finrank ℚ K) ^ G (n + d) * cond S

def Count : Prop := ∃ G : ℕ → ℕ, Computable G ∧ ∀ (n d : ℕ), 3 ≤ d → ∀ (K : Type) [Field K] [NumberField K]
  (S : Finset (HeightOneSpectrum (𝓞 K))), ∃ T : Finset (MvPolynomial (Fin n) K),
  (T.card : ℝ) ≤ Real.exp ((2 * finrank ℚ K) ^ G (n + d) * cond S) ∧ ∀ F : MvPolynomial (Fin n) K, F.IsHomogeneous d →
    (∀ v ∉ S, Quantitative.GoodReduction v F) → ∃ (a : Kˣ) (g : GL (Fin n) K), C (a : K) * subst g.val F ∈ T

end SmoothHypersurfaces.EffectiveCase

end

noncomputable section

namespace BirationalTypes

open MvPolynomial

section forms

variable (k K : Type) [Field k] [Field K] [Algebra k K]

variable {k K} in
def Regular {n : ℕ} (D : Fin n → Derivation k K K) (m : ℕ) (g : K) : Prop :=
  ∀ O : ValuationSubring K, IsDiscreteValuationRing O → (∀ c : k, algebraMap k K c ∈ O) →
    ∃ (a : O) (u : Fin n → O), g = a * (Matrix.of fun i j => D i (u j)).det ^ m

def GeneralType : Prop := (⊤ : IntermediateField k K).FG ∧
  ∃ (n : ℕ) (z : Fin n → K) (D : Fin n → Derivation k K K) (m : ℕ) (g : K), IsTranscendenceBasis k z ∧
    (Matrix.of fun i j => D i (z j)) = 1 ∧ 0 < m ∧ g ≠ 0 ∧ Regular D m g ∧ ∀ i, Regular D m (g * z i)

end forms

end BirationalTypes

end

noncomputable section

open MvPolynomial NumberField IsDedekindDomain

namespace ProjectiveVarieties

variable {N : ℕ} {A : Type} [CommRing A]

def IsSaturated (I : Ideal (MvPolynomial (Fin N) A)) (f : MvPolynomial (Fin N) A) : Prop := ∀ l, ∃ e : ℕ, X l ^ e * f ∈ I

def tangent (I : Ideal (MvPolynomial (Fin N) A)) {k : Type} [Field k] (φ : A →+* k) (x : Fin N → k) : Set (Fin N → k) :=
  {w | ∀ f ∈ I, ∑ i, eval₂ φ x (pderiv i f) * w i = 0}

def move (g : GL (Fin N) A) (I : Ideal (MvPolynomial (Fin N) A)) : Ideal (MvPolynomial (Fin N) A) :=
  Ideal.span (SmoothHypersurfaces.subst g.val '' I)

end ProjectiveVarieties

end

noncomputable section

open MvPolynomial NumberField IsDedekindDomain Module SmoothHypersurfaces.EffectiveCase

namespace ProjectiveVarieties.SmoothCase

variable {N : ℕ} {A : Type} [CommRing A]

structure IsSmooth (n : ℕ) (I : Ideal (MvPolynomial (Fin N) A)) : Prop where
  integral : ∀ (k : Type) [Field k] (φ : A →+* k), ∃ P : Ideal (MvPolynomial (Fin N) k), P.IsPrime ∧
    (∀ f, f ∈ P ↔ IsSaturated (I.map (map φ)) f) ∧ ∀ f ∈ P, f.IsHomogeneous 1 → f = 0
  smooth : ∀ (k : Type) [Field k] (φ : A →+* k) (x : Fin N → k), x ≠ 0 → (∀ f ∈ I, eval₂ φ x f = 0) →
    ∃ w : Fin (n + 1) → Fin N → k, LinearIndependent k w ∧
      (Submodule.span k (Set.range w) : Set (Fin N → k)) = tangent I φ x

end ProjectiveVarieties.SmoothCase

end

noncomputable section

open MvPolynomial NumberField IsDedekindDomain Module SmoothHypersurfaces.EffectiveCase ProjectiveVarieties.SmoothCase

namespace ProjectiveVarieties.BirationalCase

variable {N : ℕ} {K : Type} [Field K]

def IsFunctionField (I : Ideal (MvPolynomial (Fin N) K)) {R : Type} [Field R] [Algebra K R] (x : Fin N → R) : Prop :=
  (∀ (f : MvPolynomial (Fin N) K) (m : ℕ), f.IsHomogeneous m → (f ∈ I ↔ aeval x f = 0)) ∧
    IntermediateField.adjoin K {w | ∃ i j, w = x i / x j} = ⊤

def Birational (L : Type) [Field L] [Algebra K L] (I J : Ideal (MvPolynomial (Fin N) K)) : Prop :=
  ∃ (R : Type) (_ : Field R) (_ : Algebra L R) (x x' : Fin N → R), IsFunctionField (I.map (map (algebraMap K L))) x ∧
    IsFunctionField (J.map (map (algebraMap K L))) x'

end ProjectiveVarieties.BirationalCase

end

noncomputable section

open MvPolynomial NumberField IsDedekindDomain Module SmoothHypersurfaces.EffectiveCase ProjectiveVarieties.BirationalCase

namespace ProjectiveVarieties.FieldCase

variable {N : ℕ}

def Smooth {A : Type} [CommRing A] (n : ℕ) (I : Ideal (MvPolynomial (Fin N) A)) : Prop :=
  ∀ (k : Type) [Field k] (φ : A →+* k) (x : Fin N → k), x ≠ 0 → (∀ f ∈ I, eval₂ φ x f = 0) →
    ∃ w : Fin (n + 1) → Fin N → k, LinearIndependent k w ∧
      (Submodule.span k (Set.range w) : Set (Fin N → k)) = tangent I φ x

def GoodOutside {K : Type} [Field K] [NumberField K] (n : ℕ) (S : Finset (HeightOneSpectrum (𝓞 K)))
    (I : Ideal (MvPolynomial (Fin N) K)) : Prop :=
  ∀ v ∉ S, ∃ g : GL (Fin N) K, Smooth n ((move g I).comap (map (v.valuation K).valuationSubring.subtype))

def IsGeneral {K : Type} [Field K] (n d : ℕ) (I : Ideal (MvPolynomial (Fin N) K)) : Prop :=
  SmoothCase.IsSmooth n I ∧ (∀ f, f ∈ I ↔ IsSaturated (Ideal.span {g | g ∈ I ∧ g.IsHomogeneous d}) f) ∧
    ∀ (R : Type) [Field R] [Algebra K R] (x : Fin N → R), IsFunctionField I x → BirationalTypes.GeneralType K R

end ProjectiveVarieties.FieldCase

end

noncomputable section

open MvPolynomial NumberField IsDedekindDomain Module SmoothHypersurfaces.EffectiveCase ProjectiveVarieties.BirationalCase ProjectiveVarieties.FieldCase

namespace ProjectiveVarieties.GeneralTypeCase

variable {N N' : ℕ} (K : Type) {R : Type} [Field K] [Field R] [Algebra K R]

def Local (x : Fin N → R) (O : ValuationSubring R) : Set R := {a | ∃ (f g : MvPolynomial (Fin N) K) (m : ℕ) (l : Fin N),
  f.IsHomogeneous m ∧ g.IsHomogeneous m ∧ x l ≠ 0 ∧ (∀ j, x j / x l ∈ O) ∧ O.valuation (aeval x g / x l ^ m) = 1 ∧
    a = aeval x f / aeval x g}

def SameModel (x : Fin N → R) (x' : Fin N' → R) : Prop :=
  ∀ O : ValuationSubring R, (∀ c, algebraMap K R c ∈ O) → Local K x O = Local K x' O

def Generate (n : ℕ) (x : Fin N → R) (ψ : Fin N' → R) : Prop := ∃ (z : Fin n → R) (D : Fin n → Derivation K R R) (m : ℕ),
  IsTranscendenceBasis K z ∧ (Matrix.of fun i j => D i (z j)) = 1 ∧ 0 < m ∧ (∀ i, BirationalTypes.Regular D m (ψ i)) ∧
    ∀ O : ValuationSubring R, (∀ c, algebraMap K R c ∈ O) → ∃ i, ∀ u : Fin n → R, (∀ j, u j ∈ Local K x O) →
      O.valuation (Matrix.of fun i j => D i (u j)).det ^ m ≤ O.valuation (ψ i)

variable {K}

def Isomorphic (I J : Ideal (MvPolynomial (Fin N) K)) : Prop := ∃ (R : Type) (_ : Field R) (_ : Algebra K R)
  (x x' : Fin N → R), IsFunctionField I x ∧ IsFunctionField J x' ∧ SameModel K x x'

def IsCanonicallyPolarised (n d : ℕ) (I : Ideal (MvPolynomial (Fin N) K)) : Prop :=
  SmoothCase.IsSmooth n I ∧ (∀ f, f ∈ I ↔ IsSaturated (Ideal.span {g | g ∈ I ∧ g.IsHomogeneous d}) f) ∧
    ∀ (R : Type) [Field R] [Algebra K R] (x : Fin N → R), IsFunctionField I x →
      ∃ (r : ℕ) (ψ : Fin r → R), Generate K n x ψ ∧ SameModel K x ψ

def IsMinimalSurface (d : ℕ) (I : Ideal (MvPolynomial (Fin N) K)) : Prop := IsGeneral 2 d I ∧
  ∀ (R : Type) [Field R] [Algebra K R] (x : Fin N → R), IsFunctionField I x → ∃ (r : ℕ) (ψ : Fin r → R), Generate K 2 x ψ

def IsRigid (n d : ℕ) (I : Ideal (MvPolynomial (Fin N) K)) : Prop :=
  IsCanonicallyPolarised n d I ∨ n = 2 ∧ IsMinimalSurface d I

end ProjectiveVarieties.GeneralTypeCase

end

noncomputable section

open MvPolynomial NumberField IsDedekindDomain Module SmoothHypersurfaces.EffectiveCase ProjectiveVarieties.BirationalCase ProjectiveVarieties.FieldCase ProjectiveVarieties.GeneralTypeCase

namespace ProjectiveVarieties.GeneralCase

def General : Prop := ∃ G : ℕ → ℕ, Computable G ∧ ∀ (N n d : ℕ) (K : Type) [Field K] [NumberField K]
  (S : Finset (HeightOneSpectrum (𝓞 K))) (κ : ℕ), κ = (2 * finrank ℚ K) ^ G (N + d) →
  (∀ I : Ideal (MvPolynomial (Fin N) K), IsGeneral n d I → GoodOutside n S I → ∃ (L R : Type) (_ : Field L)
    (_ : NumberField L) (_ : Algebra K L) (_ : Field R) (_ : Algebra L R) (x : Fin N → R) (t : Fin (n + 1) → R)
    (χ : MvPolynomial (Fin (n + 1)) K), finrank ℚ L ≤ κ ∧ IsFunctionField (I.map (map (algebraMap K L))) x ∧
      IntermediateField.adjoin L (Set.range t) = ⊤ ∧ χ ≠ 0 ∧ aeval t (map (algebraMap K L) χ) = 0 ∧ χ.totalDegree ≤ κ ∧
        ∀ α, Height.logHeight₁ (χ.coeff α) ≤ κ * cond S) ∧
  (∃ T : Finset (Ideal (MvPolynomial (Fin N) K)), (T.card : ℝ) ≤ Real.exp (κ * cond S) ∧
    ∀ I, IsGeneral n d I → GoodOutside n S I → ∃ J ∈ T, Birational K I J) ∧
  ∃ T : Finset (Ideal (MvPolynomial (Fin N) K)), (T.card : ℝ) ≤ Real.exp (κ * cond S) ∧
    ∀ I, IsRigid n d I → GoodOutside n S I → ∃ J ∈ T, Isomorphic I J

end ProjectiveVarieties.GeneralCase

end

def Hypersurfaces : Prop :=
  SmoothHypersurfaces.EffectiveCase.Count ∧ SmoothHypersurfaces.EffectiveCase.Szpiro

def Varieties : Prop :=
  ProjectiveVarieties.GeneralCase.General

def Statement : Prop :=
  Hypersurfaces ∧ Varieties

theorem statement : Statement := sorry

end ShafarevichVarieties
