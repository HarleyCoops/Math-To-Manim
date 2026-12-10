/- Source: Levent Alpöge (@__alpoge__), statements_only bundle,
   https://alpo.ge/statements_only.tar.gz, announced https://x.com/__alpoge__/status/2130080183470411888.
   Retrieved 2026-12-07. UNLICENSED: no license was granted; all rights remain with the author.
   Statement only (ends in sorry), UNVERIFIED; the author says some files are garbage.
   Original file sha256: 2a090093480305844551f3e1e4eaef0bc8774b6fcbaf63c3359d900ed2c4abf1.
   Header added by Math-To-Manim; body unchanged. -/
import Mathlib

set_option autoImplicit false
set_option relaxedAutoImplicit false
set_option maxSynthPendingDepth 3

namespace LangSilvermanConjecture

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

def placeOrder {L : Type} [Field L] [NumberField L] (w : HeightOneSpectrum (𝓞 L)) (c : L) : ℤ :=
  -WithZero.log (w.valuation L c)

def IsAbovePlace {L L' : Type} [Field L] [NumberField L] [Field L'] [NumberField L'] [Algebra L L']
    (w : HeightOneSpectrum (𝓞 L)) (w' : HeightOneSpectrum (𝓞 L')) : Prop :=
  ∀ c : L, w'.valuation L' (algebraMap L L' c) < 1 ↔ w.valuation L c < 1

def normalizedLogAbs {L L' : Type} [Field L] [NumberField L] [Field L'] [NumberField L']
    [Algebra L L']
    (w : HeightOneSpectrum (𝓞 L)) (w' : HeightOneSpectrum (𝓞 L')) (c : L') : ℝ :=
  -((placeOrder w' c : ℝ) * placeOrder w (Ideal.absNorm w.asIdeal : L) /
      placeOrder w' (algebraMap L L' (Ideal.absNorm w.asIdeal : L))) *
    Real.log (Ideal.absNorm w.asIdeal)

def InLogLattice {L' K' : Type} [Field L'] [Field K'] [Algebra L' K'] (O : ValuationSubring K')
    (c : K')
    (ω : ⋀[K']^g Ω[K'⁄L']) : Prop :=
  ∃ (n : ℕ) (a : Fin n → K') (u : Fin n → Fin g → K'ˣ), (∀ j, a j ∈ O) ∧
    ω = c • ∑ j, a j • exteriorPower.ιMulti K' g
      (fun i => ((u j i : K')⁻¹) • KaehlerDifferential.D L' K' (u j i))

namespace TopFormModel

variable {L K : Type} [Field L] [NumberField L] [Field K] [Algebra L K] (m : TopFormModel L K g)

def formIn (L' K' : Type) [Field L'] [Field K'] [Algebra L' K'] [Algebra K K'] : ⋀[K']^g Ω[K'⁄L'] :=
  algebraMap K K' (m.coeff : K) • exteriorPower.ιMulti K' g
    (fun j => KaehlerDifferential.D L' K' (algebraMap K K' (m.coord j : K)))

def logNormSet {L' K' : Type} [Field L'] [NumberField L'] [Algebra L L'] [Field K'] [Algebra L' K']
    [Algebra K K'] (w : HeightOneSpectrum (𝓞 L)) (w' : HeightOneSpectrum (𝓞 L'))
    (O : ValuationSubring K') :
    Set ℝ :=
  {t : ℝ | ∃ c : L', c ≠ 0 ∧ InLogLattice O (algebraMap L' K' c) (m.formIn L' K') ∧
    t = normalizedLogAbs w w' c}

def finLogNorm (w : HeightOneSpectrum (𝓞 L)) : EReal :=
  ⨅ (L' : Type) (_ : Field L') (_ : NumberField L') (_ : Algebra L L')
    (K' : Type) (_ : Field K') (_ : Algebra L K') (_ : Algebra L' K') (_ : Algebra K K')
    (_ : IsScalarTower L L' K') (_ : IsScalarTower L K K') (w' : HeightOneSpectrum (𝓞 L'))
    (_ : Function.Injective (Algebra.TensorProduct.productMap (IsScalarTower.toAlgHom L K K')
      (IsScalarTower.toAlgHom L L' K')))
    (_ : IntermediateField.adjoin L' (Set.range (algebraMap K K')) = ⊤) (_ : IsAbovePlace w w'),
    ⨆ (O : ValuationSubring K') (_ : ∀ c : L', algebraMap L' K' c ∈ O ↔ w'.valuation L' c ≤ 1)
      (_ : ∀ a : K', ∃ k : ℕ, algebraMap L K' ((Ideal.absNorm w.asIdeal : L) ^ k) * a ∈ O),
      sInf ((fun t : ℝ => (t : EReal)) '' m.logNormSet w w' O)

def finLogNormSum : EReal :=
  ((∑' w : HeightOneSpectrum (𝓞 L), (m.finLogNorm w).toENNReal : ENNReal) : EReal) -
    ((∑' w : HeightOneSpectrum (𝓞 L), (-m.finLogNorm w).toENNReal : ENNReal) : EReal)

def relFaltingsHeight : EReal :=
  -(m.finLogNormSum + ∑ s : L →+* ℂ, ((1 / 2 : ℝ) : EReal) * ENNReal.log (m.archSqNorm s))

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

open Classical in

def sectionValue {R : Type} [CommRing R] {Y : Scheme} (P : Spec (.of R) ⟶ Y) (U : Y.Opens)
    (s : Γ(Y, U)) : R :=
  if h : ⊤ ≤ P ⁻¹ᵁ U then (Scheme.ΓSpecIso (.of R)).hom (P.appLE U ⊤ h s) else 0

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

namespace Arithmetic.AbelianHeights.Semistable

open CategoryTheory AlgebraicGeometry MonObj NumberField Neron

def IsSemistable {L R : Type} [Field L] [CommRing R] [Algebra R L] {A : AbelianVariety L} (𝒩 : SmoothModel A R) :
    Prop := Surjective 𝒩.hom ∧ ∀ n : ℕ, 0 < n → ∃ f : 𝒩.left ⟶ 𝒩.left, LocallyQuasiFinite f ∧ f ≫ 𝒩.hom = 𝒩.hom ∧
      𝒩.generic ≫ f = (𝟙 A.toOver ^ n).left ≫ 𝒩.generic

end Arithmetic.AbelianHeights.Semistable

end

noncomputable section

namespace Arithmetic.AbelianHeights.RelativeForm

open NumberField IsDedekindDomain Module Neron

def HeightBelow (K : Type) [Field K] [NumberField K] (A : AbelianVariety K) (m : TopFormModel K A.functionField A.dim)
    (H : ℝ) : Prop := DegreeBelow m (smoothMultipliers K (𝓞 K) (m.formIn K A.functionField)) H ∧
  ∀ 𝒩 : SmoothModel A (𝓞 K), 𝒩.IsNeron → DegreeBelow m (𝒩.multipliers (m.formIn K A.functionField)) H

end Arithmetic.AbelianHeights.RelativeForm

end

noncomputable section

namespace CanonicalHeights

open CategoryTheory AlgebraicGeometry NumberField IsDedekindDomain Module Filter Additive Arithmetic.AbelianHeights Arithmetic.AbelianHeights.Neron

open Arithmetic.AbelianHeights.AbelianVariety (sectionValue)

abbrev Ground := IntermediateField ℚ (AlgebraicClosure ℚ)

variable {K : Ground} {A : AbelianVariety K} {m r : ℕ}

def IsMember {R : Type} [CommRing R] {i : K →+* R} (P : A.points i) (U : A.toOver.left.Opens) : Prop := ⊤ ≤ (toMul P).left ⁻¹ᵁ U

structure Embedding (A : AbelianVariety K) (m : ℕ) where
  U : Fin m → A.toOver.left.Opens
  s : ∀ j, Fin m → Γ(A.toOver.left, U j)
  cover : ⨆ j, U j = ⊤
  self : ∀ j, s j j = 1
  inf : ∀ i j, U j ⊓ U i = A.toOver.left.basicOpen (s j i)
  mul : ∀ (R : Type) [Field R] (e : K →+* R) (P : A.points e) i j k, IsMember P (U i) → IsMember P (U j) →
    sectionValue (toMul P).left _ (s j k) = sectionValue (toMul P).left _ (s j i) * sectionValue (toMul P).left _ (s i k)
  inj : ∀ (R : Type) [Field R] (e : K →+* R) (P Q : A.points e) j, IsMember P (U j) → IsMember Q (U j) →
    (∀ i, sectionValue (toMul P).left _ (s j i) = sectionValue (toMul Q).left _ (s j i)) → P = Q

abbrev RationalPoint (A : AbelianVariety K) : Type := A.points (RingHom.id K)

def module (S : Set (RationalPoint A)) : AddSubgroup (RationalPoint A) :=
  .closure {Q | ∃ P ∈ S, ∃ f : A.toOver ⟶ A.toOver, IsMonHom f ∧ Q = ofMul (toMul P ≫ f)}

def Generates (S : Set (RationalPoint A)) : Prop :=
  ∃ n : ℕ, n ≠ 0 ∧ ∀ O : A.toOver.left.Opens, Nonempty O → ∃ Q, n • Q ∈ module S ∧ IsMember Q O

variable [NumberField K] (c : Embedding A m)

def Embedding.height (P : RationalPoint A) : ℝ :=
  (⨆ j, Height.logHeight fun i => sectionValue (toMul P).left _ (c.s j i)) / finrank ℚ K

def Embedding.canon (P : RationalPoint A) : ℝ := limUnder atTop fun n : ℕ => c.height (n • P) / n ^ 2

def Embedding.reg (P : Fin r → RationalPoint A) : ℝ :=
  (Matrix.of fun i j => (c.canon (P i + P j) - c.canon (P i) - c.canon (P j)) / 2).det

def Below (A : AbelianVariety K) (H : ℝ) : Prop := 1 ≤ H ∧
  (∃ S : Finset (HeightOneSpectrum (𝓞 K)), (∀ w ∉ S, A.HasGoodReductionAt w) ∧
    ∑ w ∈ S, Real.log (Ideal.absNorm w.asIdeal) ≤ H) ∧
  ∀ ω : TopFormModel K A.functionField A.dim, ω.Regular →
    (Eventually K A.functionField fun L' K' _ _ _ _ _ => DegreeBelow ω (smoothMultipliers L' (𝓞 L') (ω.formIn L' K')) H) ∧
    ω.relFaltingsHeight ≤ ((finrank ℚ K * H : ℝ) : EReal) ∧
    ∀ 𝒩 : SmoothModel A (𝓞 K), Semistable.IsSemistable 𝒩 ∨ IsProper 𝒩.hom →
      DegreeBelow ω (𝒩.multipliers (ω.formIn K A.functionField)) H

end CanonicalHeights

end

namespace CanonicalHeights.PolynomialBounds

open Module Arithmetic.AbelianHeights

def ForAllData (T : ∀ {K : Ground} [NumberField K] {A : AbelianVariety K} {m : ℕ}, Embedding A m → ℕ → Prop) : Prop :=
  ∀ (K : Ground) [NumberField K] (A : AbelianVariety K) (m : ℕ) (c : Embedding A m), T c ((2 * finrank ℚ K) ^ ack 32 A.dim)

def LangSilverman : Prop := ForAllData fun {_ _ A _} c B => A.dim ≠ 0 → ∀ P, Generates {P} → Below A (B * c.canon P)

def HeightGap : Prop := ForAllData fun {_ _ A _} c B => (∀ P, ¬ IsOfFinAddOrder P → 1 ≤ B * c.canon P) ∧
  ∀ (r T : ℕ) (Γ : AddSubgroup (RationalPoint A)), Module.rank ℤ Γ ≤ r →
    {P ∈ Γ | c.canon P ≤ T}.encard ≤ (B * ((B * T).sqrt + 1) ^ r : ℕ)

end CanonicalHeights.PolynomialBounds

namespace CanonicalHeights.PolynomialBounds

open Arithmetic.AbelianHeights

def Over {K : Ground} [NumberField K] (A : AbelianVariety K) (H : ℝ) : Prop :=
  1 ≤ H ∧ ∀ ω : TopFormModel K A.functionField A.dim, ω.Regular → RelativeForm.HeightBelow K A ω H

def OverGround : Prop := ForAllData fun {_ _ A _} c B => A.dim ≠ 0 → (∀ P, Generates {P} → Over A (B * c.canon P)) ∧
  (∀ t, Generates {P | c.canon P ≤ t} → Over A (B * t)) ∧ ∀ (r : ℕ) (P : Fin r → RationalPoint A), LinearIndependent ℤ P →
    Generates (Set.range P) → Over A ((B * r) ^ r * c.reg P)

end CanonicalHeights.PolynomialBounds

def Statement : Prop :=
  CanonicalHeights.PolynomialBounds.LangSilverman ∧ CanonicalHeights.PolynomialBounds.OverGround ∧ CanonicalHeights.PolynomialBounds.HeightGap

theorem statement : Statement := sorry

end LangSilvermanConjecture
