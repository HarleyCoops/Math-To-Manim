/- Source: Levent Alpöge (@__alpoge__), statements_only bundle,
   https://alpo.ge/statements_only.tar.gz, announced https://x.com/__alpoge__/status/2130080183470411888.
   Retrieved 2026-12-07. UNLICENSED: no license was granted; all rights remain with the author.
   Statement only (ends in sorry), UNVERIFIED; the author says some files are garbage.
   Original file sha256: 0fe297372b47e1874fa39ea69fc89ba00b86e05dd263e9aecac934272276f353.
   Header added by Math-To-Manim; body unchanged. -/
import Mathlib

set_option autoImplicit false
set_option relaxedAutoImplicit false
set_option maxSynthPendingDepth 3

namespace TorsionConjecture

namespace AbelianSetting

open CategoryTheory AlgebraicGeometry MonObj NumberField IsDedekindDomain IntermediateField Height Module Matrix

abbrev Algebraic := AlgebraicClosure ℚ

abbrev Ground := IntermediateField ℚ Algebraic

structure AbelianVariety (K : Type) [Field K] extends Grp (Over (Spec (.of K))) where
  proper : IsProper X.hom
  integral : GeometricallyIntegral X.hom

variable {K : Ground} {R S : Type} [CommRing R] [CommRing S] {g h m n : ℕ}

noncomputable abbrev specMap (i : R →+* S) : Spec (.of S) ⟶ Spec (.of R) := Spec.map (CommRingCat.ofHom i)

namespace AbelianVariety

abbrev Point {F : Type} [Field F] (A : AbelianVariety F) (i : F →+* R) : Type := Over.mk (specMap i) ⟶ A.X

variable (A : AbelianVariety K)

noncomputable def dimension : ℕ := ((topologicalKrullDim A.X.left).unbotD 0).toNat

end AbelianVariety

end AbelianSetting

noncomputable section

namespace TorsionPoints

open Module Matrix

def bound (g d : ℕ) : ℕ := (ack 6 (g + 9) * d) ^ ack 6 (g + 9)

end TorsionPoints

end

noncomputable section

namespace TorsionPoints

open AbelianSetting CategoryTheory AlgebraicGeometry MonObj NumberField Module

attribute [local instance] LieRing.ofAssociativeRing LieAlgebra.ofAssociativeAlgebra

variable {K : Ground} (X : ℕ) (A B : AbelianVariety K)

abbrev GeometricPoint : Type := A.Point (algebraMap K Algebraic)

variable {A} in
def arithmeticAction (s : Algebraic ≃ₐ[K] Algebraic) (P : GeometricPoint A) : GeometricPoint A :=
  (Over.homMk (specMap (s : Algebraic →+* Algebraic)) (by
    simp only [Over.mk_hom, specMap, ← Spec.map_comp, ← CommRingCat.ofHom_comp]
    exact congrArg (fun f => Spec.map (CommRingCat.ofHom f)) (RingHom.ext s.commutes)) :
    Over.mk (specMap (algebraMap K Algebraic)) ⟶ Over.mk (specMap (algebraMap K Algebraic))) ≫ P

def IsCM (x : Algebraic) : Prop := ∃ y, ∀ e : Algebraic →+* ℂ, e y = starRingEnd ℂ (e x)

def TorsionCM : Prop :=
  {P : GeometricPoint A | IsOfFinOrder P ∧ ∀ s, (∀ x, IsCM x → s x = x) → arithmeticAction s P = P}.encard ≤ X ∧
    {P : A.Point (RingHom.id K) | IsOfFinOrder P}.encard ≤ X

def CMFieldProperties : Prop := (∀ ζ, IsOfFinOrder ζ → IsCM ζ) ∧ ∀ (F : Ground) [NumberField F],
  IsTotallyReal F ∨ IsCMField F → ∀ x ∈ F, IsCM x

end TorsionPoints

end

open AbelianSetting Module in
def Torsion : Prop := ∀ g d (K : Ground) [NumberField K] (A : AbelianVariety K), finrank ℚ K ≤ d → A.dimension ≤ g →
  TorsionPoints.TorsionCM (TorsionPoints.bound g d) A

def Statement : Prop :=
  Torsion ∧ TorsionPoints.CMFieldProperties

theorem statement : Statement := sorry

end TorsionConjecture
