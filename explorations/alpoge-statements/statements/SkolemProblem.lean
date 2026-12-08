/- Source: Levent Alpöge (@__alpoge__), statements_only bundle,
   https://alpo.ge/statements_only.tar.gz, announced https://x.com/__alpoge__/status/2130080183470411888.
   Retrieved 2026-12-07. UNLICENSED: no license was granted; all rights remain with the author.
   Statement only (ends in sorry), UNVERIFIED; the author says some files are garbage.
   Original file sha256: 5f819c7d08826e7ef3391ecaaf0547d56b1f05c4b093e170213f497bba86a19b.
   Header added by Math-To-Manim; body unchanged. -/
import Mathlib

set_option autoImplicit false
set_option relaxedAutoImplicit false
set_option maxSynthPendingDepth 3
set_option linter.unusedVariables false

namespace SkolemProblem

namespace AbcStatement

def tower : ℕ → ℕ → ℕ
  | 0, x => x
  | h + 1, x => 2 ^ tower h x

end AbcStatement

namespace Arithmetic.Roth.Subspace

def recStep (N : ℕ) (c : Fin N → ℤ) (s : Fin N → ℤ) : Fin N → ℤ :=
  fun j => if h : j.val + 1 < N then s ⟨j.val + 1, h⟩ else ∑ i : Fin N, c i * s (Fin.rev i)

def recSeq (N : ℕ) (c u0 : Fin N → ℤ) (k : ℕ) : ℤ :=
  if h : 0 < N then (recStep N c)^[k] u0 ⟨0, h⟩ else 0

def SkolemBound (B : ℕ → ℕ → ℕ) : Prop :=
  ∀ (N M : ℕ) (c u0 : Fin N → ℤ), (∀ i, |c i| ≤ M) → (∀ i, |u0 i| ≤ M) →
    (∃ k, recSeq N c u0 k = 0) → ∃ k ≤ B N M, recSeq N c u0 k = 0

def recSeqList (c u0 : List ℤ) (k : ℕ) : ℤ :=
  recSeq c.length (fun i => c.get i) (fun i => u0.getD i 0) k

def SkolemDecidable : Prop := ComputablePred fun p : List ℤ × List ℤ => ∃ k, recSeqList p.1 p.2 k = 0

def SkolemZeroSet : Prop :=
  ∃ Z : List ℤ × List ℤ → List ℕ × List (ℕ × ℕ), Computable Z ∧ ∀ (p : List ℤ × List ℤ) (k : ℕ),
    recSeqList p.1 p.2 k = 0 ↔ k ∈ (Z p).1 ∨ ∃ progression ∈ (Z p).2, progression.1 ≤ k ∧ k % progression.2 = progression.1 % progression.2

end Arithmetic.Roth.Subspace

noncomputable section

namespace Arithmetic.Roth.Subspace

open NumberField

def IsLinearRecurrence {k : ℕ} (a : Fin k → ℤ) (u : ℕ → ℤ) : Prop :=
  ∀ m, u (m + k) = ∑ i : Fin k, a i * u (m + i)

def recurrenceCharPoly {k : ℕ} (a : Fin k → ℤ) : Polynomial ℚ :=
  Polynomial.X ^ k - ∑ i : Fin k, Polynomial.C (a i : ℚ) * Polynomial.X ^ (i : ℕ)

def IsSimpleRecurrence (k H : ℕ) (a : Fin k → ℤ) (u : ℕ → ℤ) : Prop :=
  IsLinearRecurrence a u ∧ (recurrenceCharPoly a).Separable ∧ (recurrenceCharPoly a).coeff 0 ≠ 0 ∧
    (∀ i, |a i| ≤ H) ∧ ∀ i < k, |u i| ≤ H

def torsionBound (d : ℕ) : ℕ := (2 * d) ^ (d + 1)

end Arithmetic.Roth.Subspace

end

noncomputable section

namespace Arithmetic.Roth.Subspace

open NumberField Polynomial

def ZerosPeriodicFrom (f : ℕ → ℤ) (L B : ℕ) : Prop :=
  ∀ k k', B < k → B < k' → k % L = k' % L → (f k = 0 ↔ f k' = 0)

def skolemPeriod (N : ℕ) : ℕ := (torsionBound N.factorial).factorial

end Arithmetic.Roth.Subspace

end

noncomputable section

namespace Arithmetic.Roth.Subspace

open NumberField Polynomial

def SkolemZerosPeriodic (P : ℕ → ℕ) (B : ℕ → ℕ → ℕ) : Prop :=
  ∀ (N M : ℕ) (c u0 : Fin N → ℤ), (∀ i, |c i| ≤ M) → (∀ i, |u0 i| ≤ M) →
    0 < P N ∧ ZerosPeriodicFrom (recSeq N c u0) (P N) (B N M)

end Arithmetic.Roth.Subspace

end

namespace Arithmetic.Roth.Subspace

def skolemExplicit (N M : ℕ) : ℕ :=
  let F := N.factorial
  let P := ((2 * F) ^ (F + 1)).factorial
  let R := N ^ 2 * (M + 1) ^ P * (2 * P) ^ N * (F * (N ^ N * (M + 1) ^ N) ^ N)
  let T := (N + 1) * ((F + 1) * 2 ^ 2 ^ AbcStatement.tower 4 (N + N + F + 440)) *
      (1 + P * (M + 1) + N * R + (N + 1) * ((F + 1) * (2 * F ^ 3)) * (M + 2)) + R + 1
  (N + 1) * (P * (T + 1)) + N + P

def skolemBound_explicit : Prop := SkolemBound skolemExplicit

end Arithmetic.Roth.Subspace

namespace Arithmetic.Roth.Subspace

def computable_skolemExplicit : Prop := Computable₂ skolemExplicit

end Arithmetic.Roth.Subspace

namespace Arithmetic.Roth.Subspace

def skolemZerosPeriodic_explicit : Prop := SkolemZerosPeriodic skolemPeriod skolemExplicit

end Arithmetic.Roth.Subspace

noncomputable section

namespace Arithmetic.Roth.Subspace

open NumberField

def PositivityThresholdWith (N : ℕ → ℕ → ℕ) : Prop :=
  ∀ (k H : ℕ) (a : Fin k → ℤ) (u : ℕ → ℤ), IsSimpleRecurrence k H a u →
    (∀ᶠ m in Filter.atTop, 0 ≤ u m) → ∀ m, N k H ≤ m → 0 ≤ u m

def PositivityFiniteWith (N : ℕ → ℕ → ℕ) : Prop :=
  ∀ (k H : ℕ) (a : Fin k → ℤ) (u : ℕ → ℤ), IsSimpleRecurrence k H a u →
    (∀ m ≤ N k H, 0 ≤ u m) → ∀ m, 0 ≤ u m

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

namespace Arithmetic.Roth.Subspace

def positivityDecision : Prop :=
    ∃ f : List ℤ × List ℤ → Bool, Computable f ∧ ∀ a init : List ℤ, IsSimpleList a init →
      (f (a, init) = true ↔ ∀ m, 0 ≤ listRecurrence a init m)

end Arithmetic.Roth.Subspace

namespace Arithmetic.Roth.Subspace

open AbcStatement (tower)

def signsExplicit (k H : ℕ) : ℕ := (fun x : ℕ => 2 ^ x)^[7] (k.factorial + H + 490)

def positivity_explicit : Prop := PositivityThresholdWith signsExplicit ∧ PositivityFiniteWith signsExplicit

end Arithmetic.Roth.Subspace

def Statement : Prop :=
  Arithmetic.Roth.Subspace.SkolemDecidable ∧
  Arithmetic.Roth.Subspace.SkolemZeroSet ∧
  Arithmetic.Roth.Subspace.skolemBound_explicit ∧
  Arithmetic.Roth.Subspace.computable_skolemExplicit ∧
  Arithmetic.Roth.Subspace.positivityDecision ∧
  Arithmetic.Roth.Subspace.skolemZerosPeriodic_explicit ∧
  Arithmetic.Roth.Subspace.positivity_explicit

theorem statement : Statement := sorry

end SkolemProblem
