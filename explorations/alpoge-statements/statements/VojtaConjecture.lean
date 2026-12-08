/- Source: Levent Alpöge (@__alpoge__), statements_only bundle,
   https://alpo.ge/statements_only.tar.gz, announced https://x.com/__alpoge__/status/2130080183470411888.
   Retrieved 2026-12-07. UNLICENSED: no license was granted; all rights remain with the author.
   Statement only (ends in sorry), UNVERIFIED; the author says some files are garbage.
   Original file sha256: 85338fc1fa5666d25dfffaa21159c13a87d9a3db852a3f4a45e1ea6f7d69fcfd.
   Header added by Math-To-Manim; body unchanged. -/
import Mathlib

set_option autoImplicit false
set_option relaxedAutoImplicit false
set_option maxSynthPendingDepth 3
set_option linter.unusedVariables false

namespace VojtaConjecture

namespace AbcStatement

def tower : ℕ → ℕ → ℕ
  | 0, x => x
  | h + 1, x => 2 ^ tower h x

end AbcStatement

namespace Arithmetic.VojtaInequality.EffectiveForm

open MvPolynomial

def Bounded (g : ℕ) {σ : Type} (P : MvPolynomial σ ℤ) : Prop :=
  P.totalDegree ≤ g ∧ ∑ a ∈ P.support, (P.coeff a).natAbs ≤ 2 ^ g

def Exceptional (e : ℕ) {σ F : Type} [CommRing F] (t : σ → F) : Prop :=
  ∃ H : MvPolynomial σ ℤ, H ≠ 0 ∧ Bounded e H ∧ aeval t H = 0

def AlgOfSize (g : ℕ) {τ K : Type} [CommRing K] (y : τ → K) (x : K) : Prop :=
  Exceptional g fun o : Option τ => o.elim x y

end Arithmetic.VojtaInequality.EffectiveForm

noncomputable section

namespace Arithmetic.VojtaInequality.EffectiveForm

open MvPolynomial

abbrev generatedField {ι K : Type} [Field K] [CharZero K] (w : ι → K) : IntermediateField ℚ K :=
  IntermediateField.adjoin ℚ (Set.range w)

end Arithmetic.VojtaInequality.EffectiveForm

end

section

universe u

namespace Arithmetic.VojtaInequality.SchemeSetting

open AlgebraicGeometry CategoryTheory NumberField IsDedekindDomain Module MvPolynomial

def IsRegularAt {X : Scheme.{u}} [IsIntegral X] (x : X) (y : X.functionField) : Prop :=
  y ∈ Set.range (algebraMap (X.presheaf.stalk x) X.functionField)

end Arithmetic.VojtaInequality.SchemeSetting

end

section

noncomputable section

namespace Arithmetic.CompleteVarieties

open AlgebraicGeometry CategoryTheory NumberField Module IsLocalRing Filter Arithmetic.VojtaInequality.SchemeSetting

abbrev Place (F : Type) [Field F] [NumberField F] : Type := InfinitePlace F ⊕ FinitePlace F

namespace Place

variable {F : Type} [Field F] [NumberField F]

def norm : Place F → F → ℝ
  | .inl v, x => v x ^ v.mult
  | .inr v, x => v x

def logNorm : Place F → ℝ
  | .inl _ => 0
  | .inr v => Real.log (Ideal.absNorm v.maximalIdeal.asIdeal)

def bound (w : Place F) (N : ℕ+) : ℝ := max (w.norm ((N : ℕ) : F)) (w.norm ((N : ℕ) : F))⁻¹

def LiesOver {k : Type} [Field k] [NumberField k] [Algebra k F] (w : Place F) (v : Place k) : Prop :=
  ∀ c : k, w.norm (algebraMap k F c) < 1 ↔ v.norm c < 1

end Place

def IsPartOfParameters {R : Type} [CommRing R] [IsLocalRing R] {r : ℕ} (z : Fin r → R) : Prop :=
  (∀ i, z i ∈ maximalIdeal R) ∧ ∀ c : Fin r → R, ∑ i, c i * z i ∈ maximalIdeal R ^ 2 → ∀ i, c i ∈ maximalIdeal R

def HasNormalCrossings {A : Type} [CommRing A] [IsLocalRing A] (h : A) : Prop :=
  ∃ (R : Type) (_ : CommRing R) (_ : IsLocalRing R) (_ : IsNoetherianRing R) (_ : Algebra A R),
    Module.Flat A R ∧ Algebra.FormallySmooth A R ∧ (maximalIdeal A).map (algebraMap A R) = maximalIdeal R ∧
      ∃ (r : ℕ) (z : Fin r → AdicCompletion (maximalIdeal R) R), IsPartOfParameters z ∧
        Associated (algebraMap R _ (algebraMap A R h)) (∏ i, z i)

structure Variety (k : Type) [Field k] : Type 1 where
  X : Scheme.{0}
  toBase : X ⟶ Spec (CommRingCat.of k)
  [isIntegral : IsIntegral X]
  [isProper : IsProper toBase]
  dim : ℕ
  [smooth : SmoothOfRelativeDimension dim toBase]
  [algebra : Algebra k X.functionField]
  algebraMap_eq : algebraMap k X.functionField =
    ((Scheme.ΓSpecIso (CommRingCat.of k)).inv ≫ toBase.appTop ≫ X.presheaf.germ ⊤ (genericPoint X) trivial).hom

attribute [instance] Variety.isIntegral Variety.isProper Variety.smooth Variety.algebra

namespace Variety

variable {k : Type} [Field k] (V : Variety k)

abbrev K : Type := V.X.functionField

structure Point (F : Type) [Field F] [Algebra k F] where
  pt : V.X
  eval : V.X.presheaf.stalk pt →+* F
  isLocalHom : IsLocalHom eval
  eval_const : ∀ c a, algebraMap _ V.K a = algebraMap k V.K c → eval a = algebraMap k F c

variable {V}

def Point.value {F : Type} [Field F] [Algebra k F] (P : V.Point F) : V.K → F :=
  Function.extend (algebraMap (V.X.presheaf.stalk P.pt) V.K) P.eval 0

def IsUnitAt (x : V.X) (f : V.K) : Prop := f ≠ 0 ∧ IsRegularAt x f ∧ IsRegularAt x f⁻¹

def IsCoordinates (U : V.X.affineOpens) {s : ℕ} (t : Fin s → V.K) : Prop :=
  ∀ f, (∀ x ∈ U.1, IsRegularAt x f) ↔ f ∈ Algebra.adjoin k (Set.range t)

def wedge (z : Fin V.dim → V.K) : ⋀[V.K]^V.dim Ω[V.K⁄k] :=
  exteriorPower.ιMulti V.K V.dim fun i => KaehlerDifferential.D k V.K (z i)

def IsRegularFormAt (x : V.X) (ω : ⋀[V.K]^V.dim Ω[V.K⁄k]) : Prop :=
  ∃ (T : ℕ) (c : Fin T → V.K) (z : Fin T → Fin V.dim → V.K), (∀ a, IsRegularAt x (c a)) ∧
    (∀ a i, IsRegularAt x (z a i)) ∧ ω = ∑ a, c a • wedge (z a)

variable (V) in
structure Divisor where
  eqn : V.X → V.K
  locally : ∀ x, ∃ U : V.X.Opens, x ∈ U ∧ ∀ y ∈ U, IsUnitAt y (eqn x / eqn y)

namespace Divisor

variable (D : V.Divisor)

def IsEquationOn (U : V.X.affineOpens) (f : V.K) : Prop := ∀ x ∈ U.1, IsUnitAt x (f / D.eqn x)

def support : Set V.X := {x | ¬ IsUnitAt x (D.eqn x)}

def IsSection (m : ℕ) (f : V.K) : Prop := ∀ x, IsRegularAt x (f * D.eqn x ^ m)

def IsBig : Prop :=
  ∃ c > (0 : ℝ), ∃ᶠ m : ℕ in atTop, c * m ^ V.dim ≤ finrank k (Submodule.span k {f | D.IsSection m f})

def IsDivisorOf (ω : ⋀[V.K]^V.dim Ω[V.K⁄k]) : Prop :=
  ω ≠ 0 ∧ ∀ x f, IsRegularFormAt x (f • ω) ↔ IsRegularAt x (f * D.eqn x)

def IsCanonical : Prop := ∃ ω, D.IsDivisorOf ω

def IsNormalCrossings : Prop := ∀ x : V.X, IsClosed ({x} : Set V.X) →
  ∃ h : V.X.presheaf.stalk x, algebraMap _ V.K h = D.eqn x ∧ HasNormalCrossings h

end Divisor

variable (V) in
def LocalHeight : Type 1 := ∀ (F : Type) [Field F] [NumberField F] [Algebra k F], V.Point F → Place F → ℝ

def Divisor.IsWeilFunction (D : V.Divisor) (l : V.LocalHeight) : Prop :=
  ∀ x : V.X, ∃ (U : V.X.affineOpens) (f : V.K) (s : ℕ) (t : Fin s → V.K), x ∈ U.1 ∧ D.IsEquationOn U f ∧
    IsCoordinates U t ∧ ∀ N, ∃ N', ∀ (F : Type) [Field F] [NumberField F] [Algebra k F] (P : V.Point F) (w : Place F),
      P.pt ∈ U.1 → P.pt ∉ D.support → (∀ j, w.norm (P.value (t j)) ≤ w.bound N) →
        |l F P w + Real.log (w.norm (P.value f))| ≤ Real.log (w.bound N')

namespace LocalHeight

variable (l : V.LocalHeight) {F : Type} [Field F] [NumberField F] [Algebra k F] (P : V.Point F)

def height : ℝ := (∑ᶠ w, l F P w) / finrank k F

variable [NumberField k] (S : Finset (Place k))

def truncatedCount : ℝ := (∑ᶠ (w : Place F) (_ : ∀ v ∈ S, ¬ w.LiesOver v), min (l F P w) w.logNorm) / finrank k F

end LocalHeight

end Variety

end Arithmetic.CompleteVarieties

end

end

section

namespace Arithmetic.CompleteVarieties

def factorial (g : ℕ) : ℕ+ := ⟨g.factorial, g.factorial_pos⟩

end Arithmetic.CompleteVarieties

noncomputable section

namespace Arithmetic.CompleteVarieties

open NumberField Module Arithmetic.VojtaInequality.EffectiveForm

namespace Variety

variable {k : Type} [Field k] [NumberField k] (V : Variety k)

instance : CharZero V.K := charZero_of_injective_algebraMap (algebraMap k V.K).injective

structure Atlas (q s : ℕ) where
  U : Fin (q + 1) → V.X.affineOpens
  t : Fin (q + 1) → Fin s → V.K
  base : Fin V.dim → Fin s
  covers : ∀ x, ∃ i, x ∈ (U i).1
  coordinates : ∀ i, IsCoordinates (U i) (t i)
  ne_zero : ∀ i j, t i j ≠ 0
  generates : generatedField (t 0) = ⊤
  independent : AlgebraicIndependent ℚ (t 0 ∘ base)

variable {V} {q s : ℕ}

def Atlas.τ (𝒜 : V.Atlas q s) : Fin V.dim → V.K := 𝒜.t 0 ∘ 𝒜.base

def Atlas.Size (𝒜 : V.Atlas q s) (g : ℕ) : Prop := q + s ≤ g ∧ ∀ i j, AlgOfSize g 𝒜.τ (𝒜.t i j)

def Atlas.IsEquation (𝒜 : V.Atlas q s) (g : ℕ) (D : V.Divisor) (i : Fin (q + 1)) (f : V.K) : Prop :=
  D.IsEquationOn (𝒜.U i) f ∧ AlgOfSize g 𝒜.τ f

def Divisor.IsBigBy (A : V.Divisor) (m : ℕ) (σ : Fin (V.dim + 1) → V.K) : Prop :=
  0 < m ∧ σ 0 ≠ 0 ∧ (∀ l, A.IsSection m (σ l)) ∧ AlgebraicIndependent k fun l : Fin V.dim => σ l.succ / σ 0

end Variety

end Arithmetic.CompleteVarieties

end

end

namespace Arithmetic.VojtaInequality.SharpForm

open Arithmetic.CompleteVarieties

def fiveExponentials (b : ℕ) : ℕ := AbcStatement.tower 5 (10 ^ 16 * (b + 1) ^ 5)

end Arithmetic.VojtaInequality.SharpForm

noncomputable section

namespace Arithmetic.VojtaInequality.SharpForm

open NumberField Module Arithmetic.VojtaInequality.EffectiveForm Arithmetic.CompleteVarieties

def threeFold (b j : ℕ) : ℕ := AbcStatement.tower 3 ((j + 2) ^ 2 ^ (2 * 10 ^ 15 * (b + 1) ^ 5))

end Arithmetic.VojtaInequality.SharpForm

end

noncomputable section

namespace Arithmetic.TowerBounds

open NumberField Module Arithmetic.VojtaInequality.EffectiveForm Arithmetic.CompleteVarieties

def HasModulus {k : Type} [Field k] [NumberField k] {V : Variety k} {q s : ℕ} (𝒜 : V.Atlas q s) (D : V.Divisor)
    (f : Fin (q + 1) → V.K) (l : V.LocalHeight) (M N : ℕ+) : Prop :=
  ∀ (F : Type) [Field F] [NumberField F] [Algebra k F] (P : V.Point F) (w : Place F) (i : Fin (q + 1)),
    P.pt ∈ (𝒜.U i).1 → P.pt ∉ D.support → (∀ j, w.norm (P.value (𝒜.t i j)) ≤ w.bound M) →
      |l F P w + Real.log (w.norm (P.value (f i)))| ≤ Real.log (w.bound N)

end Arithmetic.TowerBounds

end

noncomputable section

namespace Arithmetic.TowerBounds

open NumberField Module TopologicalSpace Arithmetic.VojtaInequality.EffectiveForm Arithmetic.CompleteVarieties Variety

section

variable {k : Type} [Field k] [NumberField k] {V : Variety k}

structure Data (K D A : V.Divisor) (g : ℕ) where
  q : ℕ
  s : ℕ
  atlas : V.Atlas q s
  φ : V.K
  κ : Fin (q + 1) → V.K
  h : Fin (q + 1) → V.K
  a : Fin (q + 1) → V.K
  m : ℕ
  σ : Fin (V.dim + 1) → V.K
  nonempty : ∀ i, ∃ x, x ∈ (atlas.U i).1
  size : atlas.Size g
  form : K.IsDivisorOf (φ • wedge atlas.τ) ∧ AlgOfSize g atlas.τ φ
  equations : ∀ i, atlas.IsEquation g K i (κ i) ∧ atlas.IsEquation g D i (h i) ∧ atlas.IsEquation g A i (a i)
  sections : A.IsBigBy m σ ∧ m ≤ g ∧ ∀ l, AlgOfSize g atlas.τ (σ l)

variable {K D A : V.Divisor} {g : ℕ}

def Data.exceptional (Δ : Data K D A g) (e : ℕ) : Set V.X :=
  K.support ∪ D.support ∪ A.support ∪ ({x | ∃ i, x ∉ (Δ.atlas.U i).1} ∪ {x | ¬ IsUnitAt x (Δ.σ 0)} ∪
    {x | ∃ H : MvPolynomial (Fin V.dim) ℤ, H ≠ 0 ∧ Bounded e H ∧ ¬ IsUnitAt x (MvPolynomial.aeval Δ.atlas.τ H)})

def Data.IsModulus (Δ : Data K D A g) (e : ℕ) (ε : ℝ) (lK lD lA : V.LocalHeight) (N : ℕ+) : Prop :=
  HasModulus Δ.atlas K Δ.κ lK (factorial e) N ∧ HasModulus Δ.atlas D Δ.h lD (factorial e) N ∧
    HasModulus Δ.atlas A Δ.a lA (factorial e) N ∧
    (1 < ε → ∀ (F : Type) [Field F] [NumberField F] [Algebra k F] (P : V.Point F), P.pt ∉ Δ.exceptional e →
      -Real.log (N : ℕ) ≤ lA.height P / finrank ℚ k)

def Inequality (lK lD lA : V.LocalHeight) (S : Finset (Place k)) (ε : ℝ) {F : Type} [Field F] [NumberField F]
    [Algebra k F] (P : V.Point F) (err : ℝ) : Prop :=
  lK.height P / finrank ℚ k + lD.height P / finrank ℚ k ≤
    lD.truncatedCount P S / finrank ℚ k + ε * (lA.height P / finrank ℚ k) + err

def weilTerm (S : Finset (Place k)) (ε : ℝ) (N : ℕ+) : ℝ :=
  (8 + ε) * Real.log (N : ℕ) + 2 * (Real.log 2 + ∑ v ∈ S, v.logNorm)

end

def logRoot (F : Type) [Field F] [NumberField F] : ℝ := Real.log |(discr F : ℝ)| / finrank ℚ F

def VojtaExplicitWith (G : ℕ → ℕ) (T : ℕ → ℕ → ℕ) : Prop :=
  ∀ (k : Type) [Field k] [NumberField k] (V : Variety k) (K D A : V.Divisor),
    K.IsCanonical → D.IsNormalCrossings → A.IsBig → (∃ g, Nonempty (Data K D A g)) ∧ ∀ (g : ℕ) (Δ : Data K D A g),
  (∀ e, IsClosed (Δ.exceptional e) ∧ Δ.exceptional e ≠ Set.univ) ∧ ∀ ε > (0 : ℝ), ∀ lK lD lA : V.LocalHeight,
    (K.IsWeilFunction lK → D.IsWeilFunction lD → A.IsWeilFunction lA → ∃ N, Δ.IsModulus (G g) ε lK lD lA N) ∧
  ∀ N, Δ.IsModulus (G g) ε lK lD lA N →
    ∀ (S : Finset (Place k)) (F : Type) [Field F] [NumberField F] [Algebra k F] (P : V.Point F) (B : ℕ),
      P.pt ∉ Δ.exceptional (max (G g) B) →
      (∀ r, finrank k F ≤ r → B = T (g + r * finrank ℚ k) ⌊ε⁻¹⌋₊ →
        Inequality lK lD lA S ε P (logRoot F + (B + weilTerm S ε N))) ∧
      (B = T g ⌊ε⁻¹⌋₊ → Inequality lK lD lA S ε P
        (2 ^ B * (B + weilTerm S ε N) * Real.log (2 * finrank ℚ F) ^ B * (1 + logRoot F)))

def VojtaBothDegrees : Prop :=
  ∀ (k : Type) [Field k] [NumberField k] (V : Variety k) (K D A : V.Divisor),
    K.IsCanonical → D.IsNormalCrossings → A.IsBig → ∀ ε > (0 : ℝ),
  (∀ r : ℕ, ∃ Z : Closeds V.X, Z ≠ ⊤ ∧ K.support ∪ D.support ∪ A.support ⊆ Z ∧
    ∀ (S : Finset (Place k)) (lK lD lA : V.LocalHeight),
      K.IsWeilFunction lK → D.IsWeilFunction lD → A.IsWeilFunction lA → ∃ C : ℝ,
    ∀ (F : Type) [Field F] [NumberField F] [Algebra k F], finrank k F ≤ r → ∀ P : V.Point F, P.pt ∉ Z →
      Inequality lK lD lA S ε P (logRoot F + C)) ∧
  ∃ (Z : Closeds V.X) (B : ℕ), Z ≠ ⊤ ∧ K.support ∪ D.support ∪ A.support ⊆ Z ∧
    ∀ (S : Finset (Place k)) (lK lD lA : V.LocalHeight),
      K.IsWeilFunction lK → D.IsWeilFunction lD → A.IsWeilFunction lA → ∃ C : ℝ,
    ∀ (F : Type) [Field F] [NumberField F] [Algebra k F] (P : V.Point F), P.pt ∉ Z →
      Inequality lK lD lA S ε P (C * Real.log (2 * finrank ℚ F) ^ B * (1 + logRoot F))

end Arithmetic.TowerBounds

end

noncomputable section

namespace Arithmetic.TowerBounds

open NumberField Module TopologicalSpace Arithmetic.VojtaInequality.EffectiveForm Arithmetic.CompleteVarieties Variety

open Arithmetic.VojtaInequality.SchemeSetting (IsRegularAt)

open Arithmetic.VojtaInequality.SharpForm

open Arithmetic.VojtaInequality.SchemeSetting in
def vojtaExplicit : Prop := VojtaExplicitWith fiveExponentials threeFold

def vojtaBothDegrees : Prop := VojtaBothDegrees

end Arithmetic.TowerBounds

end

def Statement : Prop :=
  Arithmetic.TowerBounds.vojtaExplicit ∧
  Arithmetic.TowerBounds.vojtaBothDegrees

theorem statement : Statement := sorry

end VojtaConjecture
