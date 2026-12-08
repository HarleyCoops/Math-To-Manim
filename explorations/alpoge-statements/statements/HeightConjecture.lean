/- Source: Levent Alpöge (@__alpoge__), statements_only bundle,
   https://alpo.ge/statements_only.tar.gz, announced https://x.com/__alpoge__/status/2130080183470411888.
   Retrieved 2026-12-07. UNLICENSED: no license was granted; all rights remain with the author.
   Statement only (ends in sorry), UNVERIFIED; the author says some files are garbage.
   Original file sha256: 0ae41a03687473843492c08245cd240257787bbc67f46e0eead8e643570f56a1.
   Header added by Math-To-Manim; body unchanged. -/
import Mathlib

set_option autoImplicit false
set_option relaxedAutoImplicit false
set_option maxSynthPendingDepth 3

namespace HeightConjecture

noncomputable section

namespace Arithmetic.AbelianHeights

open NumberField Height Module IsDedekindDomain MvPolynomial

variable {g : ℕ}

structure TopFormModel (L K : Type) [Field L] [Field K] [Algebra L K] (g : ℕ) where
  ring : Subalgebra L K
  ring_fg : ring.FG
  isFractionRing : IsFractionRing ring K
  coord : Fin g → ring
  isTranscendenceBasis : IsTranscendenceBasis L fun j => (coord j : K)
  coeff : ring
  coeff_ne_zero : coeff ≠ 0

namespace TopFormModel

variable {L K : Type} [Field L] [Field K] [Algebra L K] (m : TopFormModel L K g)

def archSqNorm (s : L →+* ℂ) : ENNReal :=
  ∫⁻ z : Fin g → ℂ,
    ∑' φ : {φ : m.ring →+* ℂ // φ.comp (algebraMap L m.ring) = s ∧ ∀ j, φ (m.coord j) = z j},
    (‖φ.1 m.coeff‖₊ : ENNReal) ^ 2

def Regular : Prop := ∀ s : L →+* ℂ, 0 < m.archSqNorm s ∧ m.archSqNorm s < ⊤

end TopFormModel

namespace TopFormModel

variable {L K : Type} [Field L] [NumberField L] [Field K] [Algebra L K] (m : TopFormModel L K g)

def formIn (L' K' : Type) [Field L'] [Field K'] [Algebra L' K'] [Algebra K K'] : ⋀[K']^g Ω[K'⁄L'] :=
  algebraMap K K' (m.coeff : K) • exteriorPower.ιMulti K' g
    (fun j => KaehlerDifferential.D L' K' (algebraMap K K' (m.coord j : K)))

end TopFormModel

end Arithmetic.AbelianHeights

end

noncomputable section

namespace Arithmetic.AbelianHeights

open CategoryTheory AlgebraicGeometry Limits NumberField IsDedekindDomain Module

structure AbelianVariety (F : Type) [Field F] where
  toOver : Over (Spec (.of F))
  grp : GrpObj toOver
  proper : IsProper toOver.hom
  integral : GeometricallyIntegral toOver.hom

attribute [instance] AbelianVariety.grp AbelianVariety.proper AbelianVariety.integral

namespace AbelianVariety

variable {F : Type} [Field F]

abbrev specOver {R : Type} [CommRing R] (i : F →+* R) : Over (Spec (.of F)) :=
  Over.mk (Spec.map (CommRingCat.ofHom i))

instance (A : AbelianVariety F) : IsCommMonObj A.toOver :=
  isCommMonObj_of_isProper_of_geometricallyIntegral A.toOver

def points (A : AbelianVariety F) {R : Type} [CommRing R] (i : F →+* R) : Type :=
  Additive (specOver i ⟶ A.toOver)

open MonObj in
instance (A : AbelianVariety F) {R : Type} [CommRing R] (i : F →+* R) : AddCommGroup (A.points i) :=
  inferInstanceAs (AddCommGroup (Additive (specOver i ⟶ A.toOver)))

def pointsMap (A : AbelianVariety F) {R R' : Type} [CommRing R] [CommRing R'] {i : F →+* R}
    {i' : F →+* R'} (ψ : R →+* R') (h : ψ.comp i = i') : A.points i →+ A.points i' where
  toFun P := Additive.ofMul ((Over.homMk (U := specOver i') (V := specOver i)
    (Spec.map (CommRingCat.ofHom ψ)) (by
      simp only [Over.mk_hom, ← Spec.map_comp, ← CommRingCat.ofHom_comp, h])) ≫ Additive.toMul P)
  map_zero' := congrArg Additive.ofMul (MonObj.comp_one _)
  map_add' P Q := congrArg Additive.ofMul (MonObj.comp_mul _ (Additive.toMul P) (Additive.toMul Q))

def dim (A : AbelianVariety F) : ℕ := ((topologicalKrullDim A.toOver.left).unbotD 0).toNat

instance (A : AbelianVariety F) : IsIntegral A.toOver.left :=
  GeometricallyIntegral.isIntegral_of_subsingleton A.toOver.hom

abbrev functionField (A : AbelianVariety F) : Type := A.toOver.left.functionField

instance (A : AbelianVariety F) : Nonempty (⊤ : A.toOver.left.Opens) :=
  ⟨⟨(inferInstance : Nonempty A.toOver.left).some, trivial⟩⟩

instance (A : AbelianVariety F) : Algebra F A.functionField :=
  ((Scheme.ΓSpecIso (.of F)).inv ≫ A.toOver.hom.appTop ≫
    A.toOver.left.germToFunctionField ⊤).hom.toAlgebra

section NumberField

variable {K : IntermediateField ℚ (AlgebraicClosure ℚ)}

abbrev geometricPoints (A : AbelianVariety K) : Type := A.points (algebraMap K (AlgebraicClosure ℚ))

def galoisAct (A : AbelianVariety K) (γ : AlgebraicClosure ℚ ≃ₐ[ℚ] AlgebraicClosure ℚ)
    (hγ : ∀ x : K, γ x = x) : A.geometricPoints →+ A.geometricPoints :=
  A.pointsMap (γ : AlgebraicClosure ℚ →+* AlgebraicClosure ℚ) (RingHom.ext hγ)

def IsInertiaAt (w : HeightOneSpectrum (𝓞 K)) (γ : AlgebraicClosure ℚ ≃ₐ[ℚ] AlgebraicClosure ℚ) :
    Prop :=
  ∃ (p : ℕ) (_ : Fact p.Prime) (e : AlgebraicClosure ℚ →+* PadicAlgCl p),
    (∀ z : 𝓞 K, z ∈ w.asIdeal ↔ ‖e ((z : K) : AlgebraicClosure ℚ)‖ < 1) ∧
    ∀ z, ‖e z‖ ≤ 1 → ‖e (γ z - z)‖ < 1

def HasGoodReductionAt (A : AbelianVariety K) (w : HeightOneSpectrum (𝓞 K)) : Prop :=
  ∀ (γ : AlgebraicClosure ℚ ≃ₐ[ℚ] AlgebraicClosure ℚ) (hγ : ∀ x : K, γ x = x), IsInertiaAt w γ →
    ∀ (n : ℕ) (P : A.geometricPoints), (n : 𝓞 K) ∉ w.asIdeal → n • P = 0 → A.galoisAct γ hγ P = P

end NumberField

end AbelianVariety

def IsCompositum {K L E E' : Type} [Field K] [Field L] [Field E] [Field E'] (a : K →+* L) (b : K →+* E)
    (c : L →+* E') (φ : E →+* E') : Prop :=
  φ.comp b = c.comp a ∧
    (letI := b.toAlgebra; letI := c.toAlgebra
      ∀ (n : ℕ) (x : Fin n → E), LinearIndependent K x → LinearIndependent L (φ ∘ x)) ∧
    Subfield.closure (Set.range c ∪ Set.range φ) = ⊤

end Arithmetic.AbelianHeights

end

noncomputable section

namespace Arithmetic.AbelianHeights.Neron

open CategoryTheory AlgebraicGeometry Limits NumberField IsDedekindDomain Height Module

open scoped nonZeroDivisors

section Forms

variable (L : Type) {K : Type} [Field L] [Field K] [Algebra L K] {g : ℕ}

def RegularOn (R : Set K) (ω : ⋀[K]^g Ω[K⁄L]) : Prop :=
  ∃ (n : ℕ) (a : Fin n → K) (f : Fin n → Fin g → K), (∀ j, a j ∈ R ∧ ∀ i, f j i ∈ R) ∧
    ω = ∑ j, a j • exteriorPower.ιMulti K g fun i => KaehlerDifferential.D L K (f j i)

def IsSmoothPlace (O : Subalgebra (𝓞 L) K) : Prop :=
  (∀ x : K, x ∈ O ∨ x⁻¹ ∈ O) ∧ Algebra.EssFiniteType (𝓞 L) O ∧ Algebra.FormallySmooth (𝓞 L) O

def smoothMultipliers (R : Type) [CommRing R] [Algebra R L] (ω : ⋀[K]^g Ω[K⁄L]) : Set L :=
  {c | ∀ O, IsSmoothPlace L O → (∀ r : R, algebraMap L K (algebraMap R L r) ∈ O) →
    RegularOn L O (algebraMap L K c • ω)}

end Forms

variable {L : Type} [Field L]

structure SmoothModel (A : AbelianVariety L) (R : Type) [CommRing R] [Algebra R L] where
  left : Scheme.{0}
  hom : left ⟶ Spec (.of R)
  smooth : Smooth hom
  separated : IsSeparated hom
  quasiCompact : QuasiCompact hom
  generic : A.toOver.left ⟶ left
  isPullback : IsPullback generic A.toOver.hom hom (Spec.map (CommRingCat.ofHom (algebraMap R L)))

namespace SmoothModel

variable {A : AbelianVariety L} {R : Type} [CommRing R] [Algebra R L] (𝒩 : SmoothModel A R)

def IsNeron : Prop := ∀ (Y Y' : Scheme.{0}) (y : Y ⟶ Spec (.of R)) (y' : Y' ⟶ Spec (.of L)) (j : Y' ⟶ Y),
  Smooth y → IsPullback j y' y (Spec.map (CommRingCat.ofHom (algebraMap R L))) →
    ∀ φ : Y' ⟶ A.toOver.left, φ ≫ A.toOver.hom = y' → ∃! f : Y ⟶ 𝒩.left, f ≫ 𝒩.hom = y ∧ j ≫ f = φ ≫ 𝒩.generic

def localRing (z : 𝒩.left) : Set A.functionField :=
  {x | ∃ (U : 𝒩.left.Opens) (_ : z ∈ U) (_ : Nonempty (𝒩.generic ⁻¹ᵁ U)) (s : Γ(𝒩.left, U)),
    x = A.toOver.left.germToFunctionField (𝒩.generic ⁻¹ᵁ U) (𝒩.generic.app U s)}

def multipliers {g : ℕ} (ω : ⋀[A.functionField]^g Ω[A.functionField⁄L]) : Set L :=
  {c | ∀ z, RegularOn L (𝒩.localRing z) (algebraMap L A.functionField c • ω)}

end SmoothModel

variable [NumberField L]

def DegreeBelow {K L' : Type} [Field K] [Algebra L K] [Field L'] [NumberField L'] {g : ℕ} (m : TopFormModel L K g)
    (𝔞 : Set L') (H : ℝ) : Prop := ∃ I : FractionalIdeal (𝓞 L')⁰ L', I ≠ 0 ∧ (I : Set L') = 𝔞 ∧
  -(Real.log (FractionalIdeal.absNorm I) / finrank ℚ L' +
    (∑ s : L →+* ℂ, Real.log (m.archSqNorm s).toReal / 2) / finrank ℚ L) ≤ H

def Eventually (L K : Type) [Field L] [Field K] [Algebra L K]
    (P : ∀ (L' K' : Type) [Field L'] [NumberField L'] [Field K'] [Algebra L' K'] [Algebra K K'], Prop) : Prop :=
  ∃ (L₁ : Type) (_ : Field L₁) (_ : NumberField L₁) (a : L →+* L₁), ∀ (L' K' : Type) [Field L'] [NumberField L']
    [Field K'] [Algebra L' K'] [Algebra K K'] (b : L₁ →+* L'),
    IsCompositum (b.comp a) (algebraMap L K) (algebraMap L' K') (algebraMap K K') → P L' K'

end Arithmetic.AbelianHeights.Neron

end

noncomputable section

namespace Arithmetic.AbelianHeights.Dual

open AlgebraicGeometry NumberField IsDedekindDomain Module Neron

def ForAllVarieties (C : ℕ → ℕ → ℕ → ℕ) (P : ∀ (K : Type) [Field K] [NumberField K] (A : AbelianVariety K),
    TopFormModel K A.functionField A.dim → ℝ → Prop) : Prop :=
  ∀ (n : ℕ) (K : IntermediateField ℚ (AlgebraicClosure ℚ)) [NumberField K] (A : AbelianVariety K)
    (S : Finset (HeightOneSpectrum (𝓞 K))), (∀ w ∉ S, A.HasGoodReductionAt w) →
    ∀ m : TopFormModel K A.functionField A.dim, m.Regular → P K A m (((A.dim : ℝ) / 2 + 1 / (n + 1 : ℝ)) *
      ((∑ w ∈ S, Real.log (Ideal.absNorm w.asIdeal) + Real.log |(discr K : ℝ)|) / finrank ℚ K) +
        C A.dim n (finrank ℚ K))

def StableNeronHeightWith (C : ℕ → ℕ → ℕ → ℕ) : Prop := ForAllVarieties C fun K _ _ A m H =>
  ∃ (L₁ : Type) (_ : Field L₁) (_ : NumberField L₁) (a : K →+* L₁), ∀ (L' : Type) [Field L'] [NumberField L']
    (b : L₁ →+* L') (A' : AbelianVariety L') [Algebra A.functionField A'.functionField],
    IsCompositum (b.comp a) (algebraMap K _) (algebraMap L' _) (algebraMap A.functionField A'.functionField) →
      ∀ 𝒩 : SmoothModel A' (𝓞 L'), 𝒩.IsNeron ∨ IsProper 𝒩.hom →
        DegreeBelow m (𝒩.multipliers (m.formIn L' A'.functionField)) H

def AllVarietiesOccurInFamilies : Prop :=
  ∀ (K : IntermediateField ℚ (AlgebraicClosure ℚ)) [NumberField K] (A : AbelianVariety K),
    (∃ S : Finset (HeightOneSpectrum (𝓞 K)), ∀ w ∉ S, A.HasGoodReductionAt w) ∧
    ∃ m : TopFormModel K A.functionField A.dim, m.Regular ∧ ∀ m' : TopFormModel K A.functionField A.dim,
      m'.Regular ↔ ∃ a : K, m'.formIn K A.functionField = algebraMap K A.functionField a • m.formIn K A.functionField

end Arithmetic.AbelianHeights.Dual

end

noncomputable section

namespace Arithmetic.AbelianHeights.Semiabelian

open CategoryTheory AlgebraicGeometry Limits MonObj CartesianMonoidalCategory NumberField IsDedekindDomain

open Neron Arithmetic.AbelianHeights.Dual Module

abbrev GroupScheme (R : Type) [CommRing R] : Type 1 := Grp (Over (Spec (.of R)))

abbrev baseChange {R S : Type} [CommRing R] [CommRing S] (e : R →+* S) (G : GroupScheme R) : GroupScheme S :=
  (Over.pullback (Spec.map (CommRingCat.ofHom e))).mapGrp.obj G

def splitTorus (R : Type) [CommRing R] (r : ℕ) : GroupScheme R :=
  .mk ((Spec (.of (AddMonoidAlgebra R (Fin r → ℤ)))).asOver (Spec (.of R)))

variable {k : Type} [Field k]

def IsTorus (T : GroupScheme k) : Prop :=
  ∃ r, Nonempty (baseChange (algebraMap k (AlgebraicClosure k)) T ≅ splitTorus _ r)

def IsSemiabelian (G : GroupScheme k) : Prop := ∃ (T : GroupScheme k) (B : AbelianVariety k) (i : T ⟶ G)
  (π : G ⟶ .mk B.toOver), IsTorus T ∧ Surjective π.hom.hom.left ∧ IsPullback i.hom.hom (toUnit _) π.hom.hom η

def HasSemiabelianComponent (G : GroupScheme k) : Prop :=
  ∃ (G₀ : GroupScheme k) (j : G₀ ⟶ G), IsOpenImmersion j.hom.hom.left ∧ IsSemiabelian G₀

variable {R : Type} [CommRing R] [Algebra R k] {A : AbelianVariety k}

def IsLaw (𝒩 : SmoothModel A R) (_ : GrpObj (Over.mk 𝒩.hom)) : Prop :=
  ∃ φ : Grp.mk A.toOver ⟶ baseChange (algebraMap R k) (.mk (Over.mk 𝒩.hom)),
    φ.hom.hom.left ≫ pullback.fst _ _ = 𝒩.generic

def HasSemiabelianReduction (𝒩 : SmoothModel A R) : Prop := ∃ law : GrpObj (Over.mk 𝒩.hom), IsLaw 𝒩 law ∧
  ∀ (κ : Type) [Field κ] (e : R →+* κ), Function.Surjective e →
    HasSemiabelianComponent (baseChange e (.mk (Over.mk 𝒩.hom)))

def bounds [NumberField k] (m : TopFormModel k A.functionField A.dim) : Set ℝ := {H |
  Eventually k A.functionField fun L' K' _ _ _ _ _ => DegreeBelow m (smoothMultipliers L' (𝓞 L') (m.formIn L' K')) H}

def stableHeight [NumberField k] (m : TopFormModel k A.functionField A.dim) : ℝ := sInf (bounds m)

def DegreeIsStable : Prop := ∀ (K L : IntermediateField ℚ (AlgebraicClosure ℚ)) [NumberField K] [NumberField L]
  (A : AbelianVariety K) (m : TopFormModel K A.functionField A.dim) (b : K →+* L) (A' : AbelianVariety L)
  [Algebra A.functionField A'.functionField], m.Regular →
  IsCompositum b (algebraMap K _) (algebraMap L _) (algebraMap A.functionField A'.functionField) →
    ∀ 𝒢 𝒩 : SmoothModel A' (𝓞 L), HasSemiabelianReduction 𝒢 → 𝒩.IsNeron ∨ 𝒩 = 𝒢 →
      ∀ H, DegreeBelow m (𝒩.multipliers (m.formIn L A'.functionField)) H ↔ stableHeight m ≤ H

def StableHeightWith (C : ℕ → ℕ → ℕ → ℕ) : Prop :=
  ForAllVarieties C fun _ _ _ _ m H => IsGLB (bounds m) (stableHeight m) ∧ stableHeight m ≤ H

def SlopeSharp : Prop := ∀ (K : IntermediateField ℚ (AlgebraicClosure ℚ)) [NumberField K] (g : ℕ) (a C : ℝ),
  0 < g → a < g / 2 → ∃ (A : AbelianVariety K) (S : Finset (HeightOneSpectrum (𝓞 K)))
    (m : TopFormModel K A.functionField A.dim), A.dim = g ∧ (∀ w ∉ S, A.HasGoodReductionAt w) ∧ m.Regular ∧
      a * ((∑ w ∈ S, Real.log (Ideal.absNorm w.asIdeal) + Real.log |(discr K : ℝ)|) / finrank ℚ K) + C < stableHeight m

end Arithmetic.AbelianHeights.Semiabelian

end

def Statement : Prop :=
  Arithmetic.AbelianHeights.Semiabelian.StableHeightWith (fun g n d => ack 28 (g + n + d + 5)) ∧
  Arithmetic.AbelianHeights.Dual.StableNeronHeightWith (fun g n d => ack 28 (g + n + d + 5)) ∧
  Arithmetic.AbelianHeights.Semiabelian.DegreeIsStable ∧
  Arithmetic.AbelianHeights.Semiabelian.SlopeSharp ∧
  Arithmetic.AbelianHeights.Dual.AllVarietiesOccurInFamilies

theorem statement : Statement := sorry

end HeightConjecture
