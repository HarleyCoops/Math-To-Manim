/- Source: Levent Alpöge (@__alpoge__), statements_only bundle,
   https://alpo.ge/statements_only.tar.gz, announced https://x.com/__alpoge__/status/2130080183470411888.
   Retrieved 2026-12-07. UNLICENSED: no license was granted; all rights remain with the author.
   Statement only (ends in sorry), UNVERIFIED; the author says some files are garbage.
   Original file sha256: f161819761171e2896a388ac30e9165dc46c8e72fcbc70c5ffc856c143c32fe7.
   Header added by Math-To-Manim; body unchanged. -/
import Mathlib

set_option autoImplicit false
set_option relaxedAutoImplicit false
set_option maxSynthPendingDepth 3
set_option linter.unusedVariables false

namespace SkolemPositivity

noncomputable section

namespace Arithmetic.Roth.Subspace

open NumberField

def IsLinearRecurrence {k : ℕ} (a : Fin k → ℤ) (u : ℕ → ℤ) : Prop :=
  ∀ m, u (m + k) = ∑ i : Fin k, a i * u (m + i)

def recurrenceCharPoly {k : ℕ} (a : Fin k → ℤ) : Polynomial ℚ :=
  Polynomial.X ^ k - ∑ i : Fin k, Polynomial.C (a i : ℚ) * Polynomial.X ^ (i : ℕ)

def torsionBound (d : ℕ) : ℕ := (2 * d) ^ (d + 1)

end Arithmetic.Roth.Subspace

end

noncomputable section

namespace Arithmetic.Roth.Subspace

open NumberField Polynomial

def expPolySum {F : Type*} [Field F] {n : ℕ} (α : Fin n → F) (P : Fin n → F[X]) (k : ℕ) : F :=
  ∑ i, (P i).eval (k : F) * α i ^ k

def skolemPeriod (N : ℕ) : ℕ := (torsionBound N.factorial).factorial

end Arithmetic.Roth.Subspace

end

noncomputable section

namespace Arithmetic.Roth.Subspace

open NumberField

def recurrenceStep (a w : List ℤ) : List ℤ := w.tail ++ [(List.zipWith (· * ·) a w).sum]

def listRecurrence (a init : List ℤ) (m : ℕ) : ℤ := ((recurrenceStep a)^[m] init).headD 0

def IsSimpleList (a init : List ℤ) : Prop :=
  init.length = a.length ∧ (recurrenceCharPoly fun i : Fin a.length => a.get i).Separable ∧
    (recurrenceCharPoly fun i : Fin a.length => a.get i).coeff 0 ≠ 0

end Arithmetic.Roth.Subspace

end

noncomputable section

namespace Arithmetic.Roth.Positivity

open Arithmetic.Roth.Subspace Polynomial

def IsRecurrence (k H : ℕ) (a : Fin k → ℤ) (u : ℕ → ℤ) : Prop :=
  IsLinearRecurrence a u ∧ (recurrenceCharPoly a).coeff 0 ≠ 0 ∧ (∀ i, |a i| ≤ H) ∧
    ∀ i < k, |u i| ≤ H

def IsClassForm (u : ℕ → ℤ) (L r : ℕ) {s : ℕ} (β : Fin s → ℂ) (Q : Fin s → ℂ[X]) : Prop :=
  Function.Injective β ∧ (∀ i, β i ≠ 0) ∧ (∀ i, Q i ≠ 0) ∧
    ∀ m, (u (L * m + r) : ℂ) = expPolySum β Q m

def IsRecList (a init : List ℤ) : Prop :=
  init.length = a.length ∧ (recurrenceCharPoly fun i : Fin a.length => a.get i).coeff 0 ≠ 0

def dominantModulus {s : ℕ} (β : Fin s → ℂ) : ℝ :=
  ((Finset.univ.sup fun i => ‖β i‖₊ : NNReal) : ℝ)

def dominantIndices {s : ℕ} (β : Fin s → ℂ) : Finset (Fin s) :=
  Finset.univ.filter fun i => ‖β i‖ = dominantModulus β

def dominantPart {s : ℕ} (β : Fin s → ℂ) (Q : Fin s → ℂ[X]) (x : ℝ) (m : ℕ) : ℝ :=
  (∑ i ∈ dominantIndices β, (Q i).eval (x : ℂ) * β i ^ m).re

def dominantDegree {s : ℕ} (β : Fin s → ℂ) (Q : Fin s → ℂ[X]) : ℕ :=
  (dominantIndices β).sup fun i => (Q i).natDegree

def dominantLead {s : ℕ} (β : Fin s → ℂ) (Q : Fin s → ℂ[X]) (m : ℕ) : ℝ :=
  (∑ i ∈ dominantIndices β, (Q i).coeff (dominantDegree β Q) * β i ^ m).re

def dominantCount {s : ℕ} (β : Fin s → ℂ) (Q : Fin s → ℂ[X]) : ℕ :=
  ∑ i ∈ dominantIndices β, ((Q i).natDegree + 1)

def IsStableClass {s : ℕ} (β : Fin s → ℂ) (Q : Fin s → ℂ[X]) : Prop :=
  ∃ X : ℝ, ∀ x : ℝ, X ≤ x → ∀ m : ℕ, 0 ≤ dominantPart β Q x m

def IsOscillatingClass {s : ℕ} (β : Fin s → ℂ) (Q : Fin s → ℂ[X]) : Prop :=
  ∃ m : ℕ, dominantLead β Q m < 0

def IsCriticalClass (c : ℝ) {s : ℕ} (β : Fin s → ℂ) (Q : Fin s → ℂ[X]) : Prop :=
  ∃ (l z : ℂ) (A B C : ℝ), ‖l‖ = 1 ∧ ‖z‖ = 1 ∧ 0 < A ∧ 0 < |B| ∧ |B| < c * A ∧
    ∀ (x : ℝ) (m : ℕ), dominantPart β Q x m =
      dominantModulus β ^ m * ((A * x + C) * (1 - (l ^ m / z).re) + B * (l ^ m / z).im)

def IsTameClass {s : ℕ} (β : Fin s → ℂ) (Q : Fin s → ℂ[X]) : Prop :=
  IsStableClass β Q ∨ IsOscillatingClass β Q ∨ dominantCount β Q ≤ 5 ∨ dominantCount β Q = 7 ∨
    (dominantCount β Q = 6 ∧ ¬IsCriticalClass 7 β Q)

def ClassesSatisfy (P : (s : ℕ) → (Fin s → ℂ) → (Fin s → ℂ[X]) → Prop) (k : ℕ) (u : ℕ → ℤ) :
    Prop :=
  ∀ r < skolemPeriod k, ∀ (s : ℕ) (β : Fin s → ℂ) (Q : Fin s → ℂ[X]),
    IsClassForm u (skolemPeriod k) r β Q → 0 < s → P s β Q

def ClassFormExists : Prop :=
  ∀ (k H : ℕ) (a : Fin k → ℤ) (u : ℕ → ℤ), IsRecurrence k H a u → ∀ r < skolemPeriod k,
    ∃ (s : ℕ) (β : Fin s → ℂ) (Q : Fin s → ℂ[X]), IsClassForm u (skolemPeriod k) r β Q

def ClassFormCount : Prop :=
  ∀ (k H : ℕ) (a : Fin k → ℤ) (u : ℕ → ℤ), IsRecurrence k H a u → ∀ r < skolemPeriod k,
    ∀ (s : ℕ) (β : Fin s → ℂ) (Q : Fin s → ℂ[X]), IsClassForm u (skolemPeriod k) r β Q →
      ∑ i, ((Q i).natDegree + 1) ≤ k

def SignThresholdWith (N : ℕ → ℕ → ℕ) : Prop :=
  ∀ (k H : ℕ) (a : Fin k → ℤ) (u : ℕ → ℤ), IsRecurrence k H a u → ∀ r < skolemPeriod k,
    ∀ (s : ℕ) (β : Fin s → ℂ) (Q : Fin s → ℂ[X]), IsClassForm u (skolemPeriod k) r β Q →
      0 < s → ∀ m, N k H ≤ m →
        0 < (u (skolemPeriod k * m + r) : ℝ) * dominantPart β Q m m

def SignThresholdEffective : Prop := ∃ N : ℕ → ℕ → ℕ, Computable₂ N ∧ SignThresholdWith N

def ClassDichotomyWith (P : (s : ℕ) → (Fin s → ℂ) → (Fin s → ℂ[X]) → Prop)
    (N N' : ℕ → ℕ → ℕ) : Prop :=
  ∀ (k H : ℕ) (a : Fin k → ℤ) (u : ℕ → ℤ), IsRecurrence k H a u → ∀ r < skolemPeriod k,
    ∀ (s : ℕ) (β : Fin s → ℂ) (Q : Fin s → ℂ[X]), IsClassForm u (skolemPeriod k) r β Q →
      0 < s → P s β Q →
        (∀ m, N k H ≤ m → 0 ≤ u (skolemPeriod k * m + r)) ∨
          ((∃ m, N k H ≤ m ∧ m ≤ N' k H ∧ u (skolemPeriod k * m + r) < 0) ∧
            ∀ M, ∃ m, M ≤ m ∧ u (skolemPeriod k * m + r) < 0)

def ClassDichotomyEffective (P : (s : ℕ) → (Fin s → ℂ) → (Fin s → ℂ[X]) → Prop) : Prop :=
  ∃ N N' : ℕ → ℕ → ℕ, Computable₂ N ∧ Computable₂ N' ∧ ClassDichotomyWith P N N'

def PositivityDecisionOn (P : (s : ℕ) → (Fin s → ℂ) → (Fin s → ℂ[X]) → Prop) : Prop :=
  ∃ f : List ℤ × List ℤ → Bool, Computable f ∧ ∀ a init : List ℤ, IsRecList a init →
    ClassesSatisfy P a.length (listRecurrence a init) →
      (f (a, init) = true ↔ ∀ m, 0 ≤ listRecurrence a init m)

def UltimatePositivityDecisionOn (P : (s : ℕ) → (Fin s → ℂ) → (Fin s → ℂ[X]) → Prop) : Prop :=
  ∃ f : List ℤ × List ℤ → Bool, Computable f ∧ ∀ a init : List ℤ, IsRecList a init →
    ClassesSatisfy P a.length (listRecurrence a init) →
      (f (a, init) = true ↔ ∀ᶠ m in Filter.atTop, 0 ≤ listRecurrence a init m)

def PositivityStableOrOscillating : Prop :=
  ClassDichotomyEffective (fun _ β Q => IsStableClass β Q ∨ IsOscillatingClass β Q) ∧
    PositivityDecisionOn (fun _ β Q => IsStableClass β Q ∨ IsOscillatingClass β Q) ∧
      UltimatePositivityDecisionOn (fun _ β Q => IsStableClass β Q ∨ IsOscillatingClass β Q)

def PositivitySimpleDominant : Prop :=
  PositivityDecisionOn (fun _ β Q => dominantDegree β Q = 0) ∧
    UltimatePositivityDecisionOn (fun _ β Q => dominantDegree β Q = 0)

def PositivityTame : Prop :=
  ClassDichotomyEffective (fun _ β Q => IsTameClass β Q) ∧
    PositivityDecisionOn (fun _ β Q => IsTameClass β Q) ∧
      UltimatePositivityDecisionOn (fun _ β Q => IsTameClass β Q)

def PositivityOrderFive : Prop :=
  ∃ f g : List ℤ × List ℤ → Bool, Computable f ∧ Computable g ∧
    ∀ a init : List ℤ, IsRecList a init → a.length ≤ 5 →
      (f (a, init) = true ↔ ∀ m, 0 ≤ listRecurrence a init m) ∧
        (g (a, init) = true ↔ ∀ᶠ m in Filter.atTop, 0 ≤ listRecurrence a init m)

end Arithmetic.Roth.Positivity

end

noncomputable section

namespace Arithmetic.Roth.Positivity

open Arithmetic.Roth.Subspace Polynomial

def simpleListDominant : Prop :=
    ∀ a init : List ℤ, IsSimpleList a init → IsRecList a init ∧
      ClassesSatisfy (fun _ β Q => dominantDegree β Q = 0) a.length (listRecurrence a init)

def positivitySimple : Prop :=
    ∃ f : List ℤ × List ℤ → Bool, Computable f ∧ ∀ a init : List ℤ, IsSimpleList a init →
      (f (a, init) = true ↔ ∀ m, 0 ≤ listRecurrence a init m)

def ultimatePositivitySimple : Prop :=
    ∃ g : List ℤ × List ℤ → Bool, Computable g ∧ ∀ a init : List ℤ, IsSimpleList a init →
      (g (a, init) = true ↔ ∀ᶠ m in Filter.atTop, 0 ≤ listRecurrence a init m)

end Arithmetic.Roth.Positivity

end

def Statement : Prop :=
  Arithmetic.Roth.Positivity.ClassFormExists ∧
  Arithmetic.Roth.Positivity.ClassFormCount ∧
  Arithmetic.Roth.Positivity.SignThresholdEffective ∧
  Arithmetic.Roth.Positivity.PositivityStableOrOscillating ∧
  Arithmetic.Roth.Positivity.PositivityTame ∧
  Arithmetic.Roth.Positivity.PositivitySimpleDominant ∧
  Arithmetic.Roth.Positivity.PositivityOrderFive ∧
  Arithmetic.Roth.Positivity.simpleListDominant ∧
  Arithmetic.Roth.Positivity.positivitySimple ∧
  Arithmetic.Roth.Positivity.ultimatePositivitySimple

theorem statement : Statement := sorry

end SkolemPositivity
