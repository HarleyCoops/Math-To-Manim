/- Source: Levent Alpöge (@__alpoge__), statements_only bundle,
   https://alpo.ge/statements_only.tar.gz, announced https://x.com/__alpoge__/status/2130080183470411888.
   Retrieved 2026-12-07. UNLICENSED: no license was granted; all rights remain with the author.
   Statement only (ends in sorry), UNVERIFIED; the author says some files are garbage.
   Original file sha256: 5f195ecbe9696f46b7e5f3d3a29296116d61c6ecaa4e0591ff724a464e274749.
   Header added by Math-To-Manim; body unchanged. -/
import Mathlib

set_option autoImplicit false
set_option relaxedAutoImplicit false
set_option maxSynthPendingDepth 3

noncomputable section

namespace ZilberPinkConjecture

namespace PureShimura

open Matrix Complex

structure LieLattice (n : ℕ) where
  c : Fin n → Matrix (Fin n) (Fin n) ℤ
  alt : ∀ i j k, c i k j = - c j k i
  jac : ∀ i j, c i * c j - c j * c i = ∑ k, c i k j • c k

variable {n : ℕ} (L : LieLattice n)

def adjointMatrix (R : Type) [CommRing R] (x : Fin n → R) : Matrix (Fin n) (Fin n) R :=
  ∑ i, x i • (L.c i).map (Int.cast : ℤ → R)

def killingMatrix (R : Type) [CommRing R] : Matrix (Fin n) (Fin n) R :=
  Matrix.of fun i j => (((L.c i * L.c j).trace : ℤ) : R)

def periodPoints : Set (Fin n → ℝ) :=
  {J | adjointMatrix L ℝ J ^ 3 = - adjointMatrix L ℝ J ∧ (-(killingMatrix L ℝ * (1 + (2 : ℝ) • adjointMatrix L ℝ J ^ 2))).PosDef}

variable (J₀ : Fin n → ℝ)

def hermitianDomain : Set (Fin n → ℝ) := connectedComponentIn (periodPoints L) J₀

def complexDimension : ℕ := (adjointMatrix L ℝ J₀).rank / 2

abbrev FrameMatrix := Fin n → Fin (complexDimension L J₀) → ℂ

def IsFrame (J : Fin n → ℝ) (B : FrameMatrix L J₀) : Prop :=
  J ∈ hermitianDomain L J₀ ∧ (adjointMatrix L ℝ J).map ofReal * Matrix.of B = I • Matrix.of B ∧ (Matrix.of B).rank = complexDimension L J₀

def arithmeticAction (γ : GL (Fin n) ℤ) (J : Fin n → ℝ) : Fin n → ℝ := (γ.1.map (Int.cast : ℤ → ℝ)) *ᵥ J

def IsAut (γ : GL (Fin n) ℤ) : Prop :=
  (∀ x, γ.1 * adjointMatrix L ℤ x = adjointMatrix L ℤ (γ.1 *ᵥ x) * γ.1) ∧ arithmeticAction γ '' hermitianDomain L J₀ = hermitianDomain L J₀

def Arithmetic (Γ : Subgroup (GL (Fin n) ℤ)) : Prop :=
  (∀ γ ∈ Γ, IsAut L J₀ γ) ∧ ∃ T : Set (GL (Fin n) ℤ), T.Finite ∧
    ∀ γ, IsAut L J₀ γ → ∃ t ∈ T, t⁻¹ * γ ∈ Γ

variable (Γ : Subgroup (GL (Fin n) ℤ))

structure IsForm (k : ℕ) (f : FrameMatrix L J₀ → ℂ) : Prop where
  holo : AnalyticOn ℂ f {B | ∃ J, IsFrame L J₀ J B}
  wt : ∀ J B, IsFrame L J₀ J B → ∀ g : Matrix (Fin (complexDimension L J₀)) (Fin (complexDimension L J₀)) ℂ, g.det ≠ 0 →
    f (Matrix.of B * g) * g.det ^ k = f B
  inv : ∀ γ ∈ Γ, ∀ J B, IsFrame L J₀ J B →
    f (γ.1.map (Int.cast : ℤ → ℂ) * Matrix.of B) = f B
  bdd : ∃ C : ℝ, ∀ J B, IsFrame L J₀ J B →
    ‖f B‖ ^ 2 * ‖((Matrix.of B)ᴴ * killingMatrix L ℂ * Matrix.of B).det‖ ^ k ≤ C

def Closed (W : Set (Fin n → ℝ)) : Prop :=
  ∃ T : Set (FrameMatrix L J₀ → ℂ), (∀ f ∈ T, ∃ k, IsForm L J₀ Γ k f) ∧
    W = {J ∈ hermitianDomain L J₀ | ∀ f ∈ T, ∀ B, IsFrame L J₀ J B → f B = 0}

def Subvariety (W : Set (Fin n → ℝ)) : Prop :=
  Closed L J₀ Γ W ∧ W.Nonempty ∧
    ∀ A B, Closed L J₀ Γ A → Closed L J₀ Γ B → W ⊆ A ∪ B → W ⊆ A ∨ W ⊆ B

def chains (W : Set (Fin n → ℝ)) : Set ℕ :=
  {m | ∃ c : Fin (m + 1) → Set (Fin n → ℝ), StrictMono c ∧ ∀ i, Subvariety L J₀ Γ (c i) ∧ c i ⊆ W}

def krullDimension (W : Set (Fin n → ℝ)) : ℕ := sSup (chains L J₀ Γ W)

def domain (U : Submodule ℚ (Fin n → ℚ)) : Set (Fin n → ℝ) :=
  {J ∈ hermitianDomain L J₀ | J ∈ Submodule.span ℝ ((fun (x : Fin n → ℚ) (i : Fin n) => (x i : ℝ)) '' (U : Set (Fin n → ℚ)))}

def Special (S : Set (Fin n → ℝ)) : Prop :=
  ∃ U : Submodule ℚ (Fin n → ℚ), (∀ x ∈ U, ∀ y ∈ U, adjointMatrix L ℚ x *ᵥ y ∈ U) ∧
    (domain L J₀ U).Nonempty ∧ S = {J | ∃ γ ∈ Γ, ∃ J' ∈ domain L J₀ U, J = arithmeticAction γ J'}

def defect (W : Set (Fin n → ℝ)) : ℤ :=
  (sInf {m | ∃ S, Special L J₀ Γ S ∧ W ⊆ S ∧ krullDimension L J₀ Γ S = m} : ℕ) - (krullDimension L J₀ Γ W : ℤ)

def Optimal (V W : Set (Fin n → ℝ)) : Prop :=
  Subvariety L J₀ Γ W ∧ W ⊆ V ∧
    ∀ W', Subvariety L J₀ Γ W' → W ⊂ W' → W' ⊆ V → defect L J₀ Γ W < defect L J₀ Γ W'

def Atypical (S V W : Set (Fin n → ℝ)) : Prop :=
  ∃ T, Special L J₀ Γ T ∧ T ⊆ S ∧ Maximal (fun Y => Subvariety L J₀ Γ Y ∧ Y ⊆ V ∩ T) W ∧
    krullDimension L J₀ Γ V + krullDimension L J₀ Γ T < krullDimension L J₀ Γ W + krullDimension L J₀ Γ S

def AtypFinite : Prop :=
  ∀ S V, Special L J₀ Γ S → Subvariety L J₀ Γ V → V ⊆ S → ∃ 𝒬 : Set (Set (Fin n → ℝ)), 𝒬.Finite ∧
    (∀ Q ∈ 𝒬, Atypical L J₀ Γ S V Q) ∧ ∀ W, Atypical L J₀ Γ S V W → ∃ Q ∈ 𝒬, W ⊆ Q

def WellDefined : Prop :=
  (∀ J ∈ hermitianDomain L J₀, Subvariety L J₀ Γ {J' | ∃ γ ∈ Γ, J' = arithmeticAction γ J}) ∧
  (∀ S, Special L J₀ Γ S → Subvariety L J₀ Γ S) ∧
  IsGreatest (chains L J₀ Γ (hermitianDomain L J₀)) (complexDimension L J₀) ∧
  ∀ W, Subvariety L J₀ Γ W → ∃ S, IsLeast {S | Special L J₀ Γ S ∧ W ⊆ S} S

def ZilberPink : Prop :=
  ∀ (n : ℕ) (L : LieLattice n) (J₀ : Fin n → ℝ) (Γ : Subgroup (GL (Fin n) ℤ)),
    J₀ ∈ periodPoints L → Arithmetic L J₀ Γ →
      WellDefined L J₀ Γ ∧ (∀ V, Subvariety L J₀ Γ V → {W | Optimal L J₀ Γ V W}.Finite) ∧ AtypFinite L J₀ Γ

end PureShimura

namespace OptimalSubvarieties

open Matrix Complex

attribute [local instance] LieRing.ofAssociativeRing LieAlgebra.ofAssociativeAlgebra

section

variable {A : Type} (X : Set A) (𝓕 : Set (A → ℂ)) (SpecialSet : Set A → Prop)

def Closed (W : Set A) : Prop := ∃ T ⊆ 𝓕, W = {p ∈ X | ∀ f ∈ T, f p = 0}

def Subvariety (W : Set A) : Prop :=
  Closed X 𝓕 W ∧ W.Nonempty ∧ ∀ Y Z, Closed X 𝓕 Y → Closed X 𝓕 Z → W ⊆ Y ∪ Z → W ⊆ Y ∨ W ⊆ Z

def chains (W : Set A) : Set ℕ :=
  {n | ∃ c : Fin (n + 1) → Set A, StrictMono c ∧ ∀ i, Subvariety X 𝓕 (c i) ∧ c i ⊆ W}

def krullDimension (W : Set A) : ℕ := sSup (chains X 𝓕 W)

def defect (W : Set A) : ℤ := (sInf {n | ∃ S, SpecialSet S ∧ W ⊆ S ∧ krullDimension X 𝓕 S = n} : ℕ) - (krullDimension X 𝓕 W : ℤ)

def Optimal (V W : Set A) : Prop := Subvariety X 𝓕 W ∧ W ⊆ V ∧
  ∀ W', Subvariety X 𝓕 W' → W ⊂ W' → W' ⊆ V → defect X 𝓕 SpecialSet W < defect X 𝓕 SpecialSet W'

def Atypical (S V W : Set A) : Prop :=
  ∃ T, SpecialSet T ∧ T ⊆ S ∧ Maximal (fun Y => Subvariety X 𝓕 Y ∧ Y ⊆ V ∩ T) W ∧
    krullDimension X 𝓕 V + krullDimension X 𝓕 T < krullDimension X 𝓕 W + krullDimension X 𝓕 S

def OptFinite : Prop := ∀ V, Subvariety X 𝓕 V → {W | Optimal X 𝓕 SpecialSet V W}.Finite

def AtypFinite : Prop :=
  ∀ S V, SpecialSet S → Subvariety X 𝓕 V → V ⊆ S → ∃ 𝒬 : Set (Set A), 𝒬.Finite ∧
    (∀ Q ∈ 𝒬, Atypical X 𝓕 SpecialSet S V Q) ∧ ∀ W, Atypical X 𝓕 SpecialSet S V W → ∃ Q ∈ 𝒬, W ⊆ Q

def hull (R : A → A → Prop) (D : Set A) : Set A := {q | ∃ p ∈ D, R p q}

def ZilberPinkHolds (R : A → A → Prop) (N : ℕ) : Prop :=
  ((∀ p ∈ X, Subvariety X 𝓕 (hull R {p})) ∧ (∀ W, Closed X 𝓕 W → hull R W = W) ∧
    (∀ S, SpecialSet S → Subvariety X 𝓕 S) ∧ IsGreatest (chains X 𝓕 X) N ∧
    ∀ W, Subvariety X 𝓕 W → ∃ S, IsLeast {S | SpecialSet S ∧ W ⊆ S} S) ∧
  OptFinite X 𝓕 SpecialSet ∧ AtypFinite X 𝓕 SpecialSet

end

def exponentialCharacter (t : ℂ) : ℂ := exp (2 * Real.pi * I * t)

def spanOver (K : Type) [Field K] {ι : Type} (B : Set (ι → ℚ)) : Submodule K (ι → K) :=
  Submodule.span K ((fun b i => (b i : K)) '' B)

end OptimalSubvarieties

namespace MixedShimura

open Matrix Complex PureShimura

variable {n : ℕ}

def cast (R : Type) [Field R] (x : Fin n → ℚ) : Fin n → R := fun i => (x i : R)

def gradedPart (L : LieLattice n) (w : Fin n → ℚ) (R : Type) [Field R] (k : ℕ) : Set (Fin n → R) :=
  {x | adjointMatrix L R (cast R w) *ᵥ x = (k : R) • x}

structure Datum (n : ℕ) where
  L : LieLattice n
  w : Fin n → ℚ
  u : Submodule ℚ (Fin n → ℚ)
  deg : adjointMatrix L ℚ w * (adjointMatrix L ℚ w - 1) * (adjointMatrix L ℚ w - 2) = 0
  cen : ∀ x ∈ gradedPart L w ℚ 0, x ⬝ᵥ killingMatrix L ℚ *ᵥ w = 0 → ∀ s ∈ gradedPart L w ℚ 2, adjointMatrix L ℚ x *ᵥ s = 0
  low : (u : Set (Fin n → ℚ)) ⊆ gradedPart L w ℚ 2

variable (D : Datum n)

def Pure (J : Fin n → ℝ) : Prop :=
  J ∈ gradedPart D.L D.w ℝ 0 ∧
  (∀ x ∈ gradedPart D.L D.w ℝ 0, (adjointMatrix D.L ℝ J ^ 3) *ᵥ x = -(adjointMatrix D.L ℝ J *ᵥ x) ∧ (x ≠ 0 → x ⬝ᵥ killingMatrix D.L ℝ *ᵥ cast ℝ D.w = 0 →
    x ⬝ᵥ (killingMatrix D.L ℝ * (1 + (2 : ℝ) • adjointMatrix D.L ℝ J ^ 2)) *ᵥ x < 0)) ∧
  (∃ χ : Fin n → ℝ, ∀ v ∈ gradedPart D.L D.w ℝ 1, ((4 : ℝ) • adjointMatrix D.L ℝ J ^ 2) *ᵥ v = -v ∧
    (v ≠ 0 → 0 < χ ⬝ᵥ adjointMatrix D.L ℝ v *ᵥ adjointMatrix D.L ℝ J *ᵥ v)) ∧
  ∀ s ∈ gradedPart D.L D.w ℝ 2, adjointMatrix D.L ℝ J *ᵥ s = 0

def periodPoints : Set (Fin n → ℂ) :=
  {μ | ∃ J v s, Pure D J ∧ v ∈ gradedPart D.L D.w ℝ 1 ∧ s ∈ gradedPart D.L D.w ℂ 2 ∧
    μ = ((1 + adjointMatrix D.L ℂ s) * (1 + adjointMatrix D.L ℝ v + (2 : ℝ)⁻¹ • adjointMatrix D.L ℝ v ^ 2).map ofReal) *ᵥ
      fun i => -I * J i - D.w i / 2}

variable (μ₀ : Fin n → ℂ)

def hermitianDomain : Set (Fin n → ℂ) := connectedComponentIn (periodPoints D) μ₀

def complexDimension : ℕ := n - (adjointMatrix D.L ℂ μ₀ + 1).rank

abbrev FrameMatrix := Fin n → Fin (complexDimension D μ₀) → ℂ

def IsFrame (μ : Fin n → ℂ) (B : FrameMatrix D μ₀) : Prop :=
  μ ∈ hermitianDomain D μ₀ ∧ (adjointMatrix D.L ℂ μ)ᵀ * Matrix.of B = -Matrix.of B ∧ (Matrix.of B).rank = complexDimension D μ₀

def IsAut (a : Matrix (Fin n) (Fin n) ℝ) : Prop :=
  a.det ≠ 0 ∧ (∀ x, a * adjointMatrix D.L ℝ x = adjointMatrix D.L ℝ (a *ᵥ x) * a) ∧ (∀ s ∈ gradedPart D.L D.w ℝ 2, a *ᵥ s = s) ∧
    (fun μ => a.map ofReal *ᵥ μ) '' hermitianDomain D μ₀ = hermitianDomain D μ₀

def Arithmetic (Γ : Subgroup (GL (Fin n) ℤ)) : Prop :=
  (∀ γ ∈ Γ, IsAut D μ₀ (γ.1.map (Int.cast : ℤ → ℝ))) ∧ ∃ T : Set (GL (Fin n) ℤ), T.Finite ∧
    ∀ γ : GL (Fin n) ℤ, IsAut D μ₀ (γ.1.map (Int.cast : ℤ → ℝ)) → ∃ t ∈ T, t⁻¹ * γ ∈ Γ

variable (Γ : Subgroup (GL (Fin n) ℤ))

structure IsForm (k : ℕ) (χ : Fin n → ℚ) (f : FrameMatrix D μ₀ → ℂ) : Prop where
  holo : AnalyticOn ℂ f {B | ∃ μ, IsFrame D μ₀ μ B}
  wt : ∀ μ B, IsFrame D μ₀ μ B → ∀ g : Matrix (Fin (complexDimension D μ₀)) (Fin (complexDimension D μ₀)) ℂ, g.det ≠ 0 →
    f (Matrix.of B * g) * g.det ^ k = f B
  inv : ∀ γ ∈ Γ, ∀ μ B, IsFrame D μ₀ μ B → f ((γ.1.map (Int.cast : ℤ → ℂ))ᵀ * Matrix.of B) = f B
  index : ∀ s ∈ gradedPart D.L D.w ℂ 2, ∀ μ B, IsFrame D μ₀ μ B →
    f ((1 + adjointMatrix D.L ℂ s)ᵀ * Matrix.of B) = OptimalSubvarieties.exponentialCharacter (cast ℂ χ ⬝ᵥ s) * f B
  bdd : ∀ μ B, IsFrame D μ₀ μ B → ∃ C : ℝ, ∀ a, IsAut D μ₀ a → ‖f ((a.map ofReal)ᵀ * Matrix.of B)‖ ≤ C

def forms : Set ((Fin n → ℂ) → ℂ) :=
  {F | ∃ (k : ℕ) (s : Finset (Fin n → ℚ)) (f : (Fin n → ℚ) → FrameMatrix D μ₀ → ℂ),
    (∀ χ ∈ s, IsForm D μ₀ Γ k χ (f χ) ∧ ∀ χ' ∈ s, ∀ x ∈ D.u, χ ⬝ᵥ x = χ' ⬝ᵥ x) ∧
      ∀ μ B, IsFrame D μ₀ μ B → (F μ = 0 ↔ ∑ χ ∈ s, f χ B = 0)}

def OrbitEquivalent (μ μ' : Fin n → ℂ) : Prop := ∃ γ ∈ Γ, ∃ s ∈ OptimalSubvarieties.spanOver ℂ (D.u : Set (Fin n → ℚ)),
  μ' = (γ.1.map (Int.cast : ℤ → ℂ) * (1 + adjointMatrix D.L ℂ s)) *ᵥ μ

def domain (U : Submodule ℚ (Fin n → ℚ)) : Set (Fin n → ℂ) :=
  {μ ∈ hermitianDomain D μ₀ | μ ∈ OptimalSubvarieties.spanOver ℂ (U : Set (Fin n → ℚ))}

def Special (S : Set (Fin n → ℂ)) : Prop :=
  ∃ U : Submodule ℚ (Fin n → ℚ), (∀ x ∈ U, ∀ y ∈ U, adjointMatrix D.L ℚ x *ᵥ y ∈ U) ∧ D.u ≤ U ∧
    (domain D μ₀ U).Nonempty ∧ S = OptimalSubvarieties.hull (OrbitEquivalent D Γ) (domain D μ₀ U)

def ZilberPink : Prop :=
  ∀ (n : ℕ) (D : Datum n) (μ₀ : Fin n → ℂ) (Γ : Subgroup (GL (Fin n) ℤ)), μ₀ ∈ periodPoints D → Arithmetic D μ₀ Γ →
    OptimalSubvarieties.ZilberPinkHolds (hermitianDomain D μ₀) (forms D μ₀ Γ) (Special D μ₀ Γ) (OrbitEquivalent D Γ) (complexDimension D μ₀ - Module.finrank ℚ D.u)

end MixedShimura

namespace PureShimuraBounds

open PureShimura MvPolynomial

variable {n : ℕ} (L : LieLattice n) (J₀ : Fin n → ℝ) (Γ : Subgroup (GL (Fin n) ℤ))

def Small (s : ℕ) : Prop := n ≤ s ∧ ∀ i j k, |L.c i j k| ≤ s

def Index (s : ℕ) : Prop := (∀ γ ∈ Γ, IsAut L J₀ γ) ∧
  ∃ T : Finset (GL (Fin n) ℤ), T.card ≤ s ∧ ∀ γ, IsAut L J₀ γ → ∃ t ∈ T, t⁻¹ * γ ∈ Γ

def Comp (W Z : Set (Fin n → ℝ)) : Prop := Maximal (fun Y => Subvariety L J₀ Γ Y ∧ Y ⊆ Z) W

def CutOutInWeight (δ : ℕ) (V : Set (Fin n → ℝ)) : Prop :=
  ∃ T : Set (FrameMatrix L J₀ → ℂ), (∀ f ∈ T, ∃ k ≤ δ, IsForm L J₀ Γ k f) ∧
    V = {J ∈ hermitianDomain L J₀ | ∀ f ∈ T, ∀ B, IsFrame L J₀ J B → f B = 0}

def OptimalBound (C : ℕ → ℕ) : Prop := ∀ V, Closed L J₀ Γ V → (∃ δ, CutOutInWeight L J₀ Γ δ V) ∧ ∀ δ, CutOutInWeight L J₀ Γ δ V →
  {W | Optimal L J₀ Γ V W}.Finite ∧ {W | Optimal L J₀ Γ V W}.ncard ≤ C δ ∧
    ∀ W, Optimal L J₀ Γ V W → ∃ Z, CutOutInWeight L J₀ Γ (C δ) Z ∧ Comp L J₀ Γ W Z

def EffectiveBound : Prop := ∀ (n : ℕ) (L : LieLattice n) (J₀ : Fin n → ℝ) (Γ : Subgroup (GL (Fin n) ℤ)) (s : ℕ),
  J₀ ∈ periodPoints L → Small L s → Index L J₀ Γ s → OptimalBound L J₀ Γ fun δ => ack 22 (δ + s + 1)

end PureShimuraBounds

namespace MixedShimuraBounds

open Matrix PureShimura MixedShimura

variable {n : ℕ}

def HeightAtMost (s : ℕ) (x : Fin n → ℚ) : Prop := ∀ i, (x i).num.natAbs ≤ s ∧ (x i).den ≤ s

variable (D : Datum n) (μ₀ : Fin n → ℂ) (Γ : Subgroup (GL (Fin n) ℤ))

def Small (s : ℕ) : Prop :=
  n ≤ s ∧ (∀ i j k, |D.L.c i j k| ≤ s) ∧ HeightAtMost s D.w ∧ D.u ≤ Submodule.span ℚ {x ∈ D.u | HeightAtMost s x}

def Index (s : ℕ) : Prop :=
  (∀ γ ∈ Γ, MixedShimura.IsAut D μ₀ (γ.1.map (Int.cast : ℤ → ℝ))) ∧ ∃ T : Finset (GL (Fin n) ℤ), T.card ≤ s ∧
    ∀ γ : GL (Fin n) ℤ, MixedShimura.IsAut D μ₀ (γ.1.map (Int.cast : ℤ → ℝ)) → ∃ t ∈ T, t⁻¹ * γ ∈ Γ

def formsLe (δ : ℕ) : Set ((Fin n → ℂ) → ℂ) :=
  {F | ∃ k ≤ δ, ∃ (s : Finset (Fin n → ℚ)) (f : (Fin n → ℚ) → MixedShimura.FrameMatrix D μ₀ → ℂ),
    (∀ χ ∈ s, HeightAtMost δ χ ∧ MixedShimura.IsForm D μ₀ Γ k χ (f χ) ∧ ∀ χ' ∈ s, ∀ x ∈ D.u, χ ⬝ᵥ x = χ' ⬝ᵥ x) ∧
      ∀ μ B, MixedShimura.IsFrame D μ₀ μ B → (F μ = 0 ↔ ∑ χ ∈ s, f χ B = 0)}

def CutOutInWeight (δ : ℕ) (V : Set (Fin n → ℂ)) : Prop := OptimalSubvarieties.Closed (MixedShimura.hermitianDomain D μ₀) (formsLe D μ₀ Γ δ) V

def OptimalWithin (V W : Set (Fin n → ℂ)) : Prop := OptimalSubvarieties.Optimal (MixedShimura.hermitianDomain D μ₀) (MixedShimura.forms D μ₀ Γ) (MixedShimura.Special D μ₀ Γ) V W

def Comp (W Z : Set (Fin n → ℂ)) : Prop := Maximal (fun Y => OptimalSubvarieties.Subvariety (MixedShimura.hermitianDomain D μ₀) (MixedShimura.forms D μ₀ Γ) Y ∧ Y ⊆ Z) W

def OptimalBound (C : ℕ → ℕ) : Prop := ∀ V, OptimalSubvarieties.Closed (MixedShimura.hermitianDomain D μ₀) (MixedShimura.forms D μ₀ Γ) V → (∃ δ, CutOutInWeight D μ₀ Γ δ V) ∧
  ∀ δ, CutOutInWeight D μ₀ Γ δ V → {W | OptimalWithin D μ₀ Γ V W}.Finite ∧ {W | OptimalWithin D μ₀ Γ V W}.ncard ≤ C δ ∧
    ∀ W, OptimalWithin D μ₀ Γ V W → ∃ Z, CutOutInWeight D μ₀ Γ (C δ) Z ∧ Comp D μ₀ Γ W Z

def EffectiveBound : Prop := ∀ (n : ℕ) (D : Datum n) (μ₀ : Fin n → ℂ) (Γ : Subgroup (GL (Fin n) ℤ)) (s : ℕ),
  μ₀ ∈ MixedShimura.periodPoints D → Small D s → Index D μ₀ Γ s → OptimalBound D μ₀ Γ fun δ => ack 26 (δ + s + 1)

end MixedShimuraBounds

def Statement : Prop :=
  PureShimura.ZilberPink ∧ MixedShimura.ZilberPink ∧ PureShimuraBounds.EffectiveBound ∧ MixedShimuraBounds.EffectiveBound

theorem statement : Statement := sorry

end ZilberPinkConjecture
