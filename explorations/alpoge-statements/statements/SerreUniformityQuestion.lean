/- Source: Levent Alpöge (@__alpoge__), statements_only bundle,
   https://alpo.ge/statements_only.tar.gz, announced https://x.com/__alpoge__/status/2130080183470411888.
   Retrieved 2026-12-07. UNLICENSED: no license was granted; all rights remain with the author.
   Statement only (ends in sorry), UNVERIFIED; the author says some files are garbage.
   Original file sha256: 3b3654d52d7d8096451c355c56aec2aa982cf050ce5f8dd8384aad0d6473f8cc.
   Header added by Math-To-Manim; body unchanged. -/
import Mathlib

set_option autoImplicit false
set_option relaxedAutoImplicit false
set_option maxSynthPendingDepth 3

namespace SerreUniformityQuestion

section

open NumberField IsDedekindDomain Module WeierstrassCurve Height Matrix Real

open scoped Classical MatrixGroups

namespace GaloisImages

variable {F : Type} [Field F]

abbrev Points (W : WeierstrassCurve F) := (W.baseChange (AlgebraicClosure F)).toAffine.Point

noncomputable def arithmeticAction (W : WeierstrassCurve F) (σ : AlgebraicClosure F ≃ₐ[F] AlgebraicClosure F) :
    Points W →+ Points W :=
  Affine.Point.map (W' := W) (σ : AlgebraicClosure F →ₐ[F] AlgebraicClosure F)

def WithoutComplexMultiplication (W : WeierstrassCurve F) : Prop :=
  ∀ (σ : F →+* ℂ) (L : PeriodPair), L.g₂ = (W.map σ).c₄ / 12 ∧ L.g₃ = (W.map σ).c₆ / 216 → ∀ α : ℂ,
    (∀ ω ∈ L.lattice, α * ω ∈ L.lattice) → ∃ n : ℤ, α = n

def ContainsSpecialLinear (W : WeierstrassCurve F) (p : ℕ) : Prop :=
  ∃ e : (Fin 2 → ZMod p) →+ Points W, Function.Injective e ∧ (∀ T, p • T = 0 → T ∈ e.range) ∧
    ∀ g : SL(2, ZMod p), ∃ σ, ∀ v, arithmeticAction W σ (e v) = e (g.1 *ᵥ v)

def Full (W : WeierstrassCurve F) (p : ℕ) : Prop :=
  ∃ e : (Fin 2 → ZMod p) →+ Points W, Function.Injective e ∧ (∀ T, p • T = 0 → T ∈ e.range) ∧
    ∀ g : GL (Fin 2) (ZMod p), ∃ σ, ∀ v, arithmeticAction W σ (e v) = e (g.1 *ᵥ v)

end GaloisImages

end

section

open NumberField Module WeierstrassCurve

open scoped Classical

def StrongUniformity : Prop :=
  ∀ (F : Type) [Field F] [NumberField F] (W : WeierstrassCurve F) (p : ℕ), W.Δ ≠ 0 →
    (∀ (σ : F →+* ℂ) (L : PeriodPair), L.g₂ = (W.map σ).c₄ / 12 ∧ L.g₃ = (W.map σ).c₆ / 216 →
      ∀ α : ℂ, (∀ ω ∈ L.lattice, α * ω ∈ L.lattice) → ∃ n : ℤ, α = n) →
    p.Prime → 2 ^ 2 ^ 2 ^ (360 * finrank ℚ F ^ 2 + 13) < p →
      ∃ e : (Fin 2 → ZMod p) →+ (W.baseChange (AlgebraicClosure F)).toAffine.Point,
        (Function.Injective e ∧ ∀ T, p • T = 0 → T ∈ e.range) ∧
        ∀ g : GL (Fin 2) (ZMod p), (g : Matrix (Fin 2) (Fin 2) (ZMod p)).det = 1 ∨ ¬ (p : ℤ) ∣ discr F →
          ∃ σ : AlgebraicClosure F ≃ₐ[F] AlgebraicClosure F, ∀ v,
            Affine.Point.map (W' := W) (σ : AlgebraicClosure F →ₐ[F] AlgebraicClosure F) (e v) =
              e ((g : Matrix (Fin 2) (Fin 2) (ZMod p)).mulVec v)

end

section

open NumberField Module WeierstrassCurve

open scoped Classical

def SerreUniformity : Prop :=
  ∀ (F : Type) [Field F] [NumberField F] (W : WeierstrassCurve F) (p : ℕ), W.Δ ≠ 0 →
    (∀ (σ : F →+* ℂ) (L : PeriodPair), L.g₂ = (W.map σ).c₄ / 12 ∧ L.g₃ = (W.map σ).c₆ / 216 →
      ∀ α : ℂ, (∀ ω ∈ L.lattice, α * ω ∈ L.lattice) → ∃ n : ℤ, α = n) →
    p.Prime → 2 ^ 2 ^ (252500 * 2 ^ finrank ℚ F + 8) * (2 + Nat.log 2 (discr F).natAbs) ^ 120 < p →
    ¬ (p : ℤ) ∣ discr F →
      ∃ e : (Fin 2 → ZMod p) →+ (W.baseChange (AlgebraicClosure F)).toAffine.Point,
        (Function.Injective e ∧ ∀ T, p • T = 0 → T ∈ e.range) ∧
        ∀ g : GL (Fin 2) (ZMod p), ∃ σ : AlgebraicClosure F ≃ₐ[F] AlgebraicClosure F, ∀ v,
          Affine.Point.map (W' := W) (σ : AlgebraicClosure F →ₐ[F] AlgebraicClosure F) (e v) =
            e ((g : Matrix (Fin 2) (Fin 2) (ZMod p)).mulVec v)

end

section

open WeierstrassCurve Polynomial

open scoped Classical

def SerreUniformityRatAbove (B : ℕ) : Prop :=
  ∀ (W : WeierstrassCurve ℚ) (p : ℕ), W.Δ ≠ 0 →
    (∀ (σ : ℚ →+* ℂ) (L : PeriodPair), L.g₂ = (W.map σ).c₄ / 12 ∧ L.g₃ = (W.map σ).c₆ / 216 →
      ∀ α : ℂ, (∀ ω ∈ L.lattice, α * ω ∈ L.lattice) → ∃ n : ℤ, α = n) →
    p.Prime → B < p →
      ∃ e : (Fin 2 → ZMod p) →+ (W.baseChange (AlgebraicClosure ℚ)).toAffine.Point,
        (Function.Injective e ∧ ∀ T, p • T = 0 → T ∈ e.range) ∧
        ∀ g : GL (Fin 2) (ZMod p), ∃ σ : AlgebraicClosure ℚ ≃ₐ[ℚ] AlgebraicClosure ℚ, ∀ v,
          Affine.Point.map (W' := W) (σ : AlgebraicClosure ℚ →ₐ[ℚ] AlgebraicClosure ℚ) (e v) =
            e ((g : Matrix (Fin 2) (Fin 2) (ZMod p)).mulVec v)

end

open NumberField Module GaloisImages in
def LargeImageAbove (c : ℕ) : Prop :=
  ∀ (F : Type) [Field F] [NumberField F] (W : WeierstrassCurve F) [W.IsElliptic], WithoutComplexMultiplication W → ∀ p : ℕ, p.Prime →
    c * finrank ℚ F ^ 4 < p → ContainsSpecialLinear W p ∧ (¬(p : ℤ) ∣ discr F → Full W p)

def Statement : Prop :=
  LargeImageAbove (2 ^ 2 ^ 2 ^ 20) ∧
  StrongUniformity ∧
  SerreUniformity ∧
  SerreUniformityRatAbove (2 ^ 2 ^ 161)

theorem statement : Statement := sorry

end SerreUniformityQuestion
