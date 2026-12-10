/-
  Mason–Stothers (the polynomial abc theorem), as a reading file for a possible
  Math-To-Manim film.   Part of explorations/alpoge-statements/mason-stothers/

  This file is Math-To-Manim's own (MIT, like the rest of the repo).  It does NOT contain or
  depend on any file of the Alpöge statements bundle.  Everything it uses is already in Mathlib:

    Polynomial.abc                         Mathlib/NumberTheory/FLT/MasonStothers.lean
    Polynomial.wronskian & friends         Mathlib/RingTheory/Polynomial/Wronskian.lean
    radical, divRadical                    Mathlib/RingTheory/Radical/Basic.lean, .../Polynomial/Radical.lean
    Polynomial.flt                         Mathlib/NumberTheory/FLT/Polynomial.lean

  No unfinished proofs, no new axioms; the last lines print the axioms.
-/
import Mathlib

open Polynomial UniqueFactorizationMonoid EuclideanDomain

namespace MasonStothersReading

/-! ## 0. The statement as Mathlib has it -/

-- The real name is `Polynomial.abc` (it is `protected`, so it must be written in full).
#check @Polynomial.abc

/-- Mathlib's statement, restated without change, so the film can put it on screen.
  `a + b + c = 0` (signs absorbed into `c`), `a b` coprime, all nonzero over a field `k`:
  either every one of `deg a, deg b, deg c` is `≤ deg (rad (a b c)) - 1`,
  or all three derivatives vanish (which in characteristic 0 means all three are constants). -/
theorem mason_stothers {k : Type*} [Field k] [DecidableEq k]
    {a b c : k[X]} (ha : a ≠ 0) (hb : b ≠ 0) (hc : c ≠ 0)
    (hab : IsCoprime a b) (hsum : a + b + c = 0) :
    (natDegree a + 1 ≤ (radical (a * b * c)).natDegree ∧
      natDegree b + 1 ≤ (radical (a * b * c)).natDegree ∧
      natDegree c + 1 ≤ (radical (a * b * c)).natDegree) ∨
      derivative a = 0 ∧ derivative b = 0 ∧ derivative c = 0 :=
  Polynomial.abc ha hb hc hab hsum

/-! ## 1. The reading in characteristic 0 (e.g. over `ℚ`), the case the film is about -/

/-- In characteristic 0 the escape clause just says "everything is constant".
  So for coprime `a + b = c` (signs as above) that are not all constant:
  `max (deg a, deg b, deg c) + 1 ≤ deg (rad (a b c))`, i.e. `max deg < number of distinct roots`
  (over the algebraic closure).  This is "abc with `c ≤ rad(abc)^1`, no `ε`, no constant". -/
theorem mason_stothers_charZero {k : Type*} [Field k] [DecidableEq k] [CharZero k]
    {a b c : k[X]} (ha : a ≠ 0) (hb : b ≠ 0) (hc : c ≠ 0)
    (hab : IsCoprime a b) (hsum : a + b + c = 0)
    (hnc : 0 < natDegree a ∨ 0 < natDegree b) :
    natDegree a + 1 ≤ (radical (a * b * c)).natDegree ∧
      natDegree b + 1 ≤ (radical (a * b * c)).natDegree ∧
      natDegree c + 1 ≤ (radical (a * b * c)).natDegree := by
  rcases mason_stothers ha hb hc hab hsum with h | ⟨da, db, -⟩
  · exact h
  · rw [Polynomial.derivative_eq_zero] at da db
    omega

/-! ## 2. The three ingredients of the proof, each checked against Mathlib -/

/-- (i) The Wronskian `W(a,b) = a b' - a' b`. -/
example {k : Type*} [Field k] (a b : k[X]) :
    wronskian a b = a * derivative b - derivative a * b := rfl

/-- (ii) If `a + b + c = 0` the three Wronskians agree: `W(a,b) = W(b,c) = W(c,a)`.
  (This is where `a + b = c` is used: differentiate it.) -/
example {k : Type*} [Field k] {a b c : k[X]} (h : a + b + c = 0) :
    wronskian a b = wronskian b c := wronskian_eq_of_sum_zero h

/-- (iii) `W(a,b)` is a degree drop: `deg W < deg a + deg b`.  (The leading terms cancel.) -/
example {k : Type*} [Field k] {a b : k[X]} (hw : wronskian a b ≠ 0) :
    (wronskian a b).natDegree < a.natDegree + b.natDegree := natDegree_wronskian_lt_add hw

/-- (iv) "Every repeated factor of `a` survives in `a'`": `a / rad a` divides `a'`, hence divides `W(a,b)`.
  (This is the derivative eating exactly one copy of each prime, and it is the *only* place the
  radical enters.) -/
example {k : Type*} [Field k] [DecidableEq k] (a b : k[X]) :
    divRadical a ∣ wronskian a b := divRadical_dvd_wronskian_left a b

example {k : Type*} [Field k] [DecidableEq k] (a : k[X]) :
    divRadical a ∣ derivative a := divRadical_dvd_derivative a

/-- (v) `a b c = rad(abc) * (abc / rad(abc))`, the degree bookkeeping. -/
example {k : Type*} [Field k] [DecidableEq k] (a : k[X]) :
    radical a * divRadical a = a := radical_mul_divRadical

/-! ## 3. Worked examples over `ℚ` -/

section examples

/-- Example 1.  `1 + X = (1 + X)`, i.e. `a = 1`, `b = X`, `c = -(1 + X)`.
  The hypotheses are checked by hand, and the theorem gives `deg rad ≥ 2`. -/
example :
    natDegree (1 : ℚ[X]) + 1 ≤ (radical (1 * X * (-(1 + X)) : ℚ[X])).natDegree ∧
    natDegree (X : ℚ[X]) + 1 ≤ (radical (1 * X * (-(1 + X)) : ℚ[X])).natDegree ∧
    natDegree (-(1 + X) : ℚ[X]) + 1 ≤ (radical (1 * X * (-(1 + X)) : ℚ[X])).natDegree := by
  classical
  have h1 : (X + 1 : ℚ[X]) ≠ 0 := by simpa using X_add_C_ne_zero (1 : ℚ)
  exact mason_stothers_charZero (a := 1) (b := X) (c := -(1 + X))
    one_ne_zero X_ne_zero (neg_ne_zero.mpr (by rwa [add_comm])) isCoprime_one_left (by ring)
    (Or.inr (by simp))

/-- Example 1 is sharp: the radical of `1 * X * (-(1+X))` has degree exactly `2`, so
  `deg c + 1 = deg rad` and Mason–Stothers holds with equality. -/
example : (radical (1 * X * (-(1 + X)) : ℚ[X])).natDegree = 2 := by
  classical
  have hX : Prime (X : ℚ[X]) := prime_X
  have h1X : Prime (X + 1 : ℚ[X]) := by
    simpa [sub_eq_add_neg] using prime_X_sub_C (-1 : ℚ)
  have hcop : IsRelPrime (X : ℚ[X]) (X + 1) :=
    (show IsCoprime (X : ℚ[X]) (X + 1) from ⟨-1, 1, by ring⟩).isRelPrime
  have e : (1 * X * (-(1 + X)) : ℚ[X]) = (-1) * (X * (X + 1)) := by ring
  have hu : IsUnit (-1 : ℚ[X]) := isUnit_one.neg
  rw [e, radical_mul_of_isUnit_left hu, radical_mul hcop, radical_of_prime hX,
    radical_of_prime h1X]
  have h1 : (X + 1 : ℚ[X]) ≠ 0 := by simpa using X_add_C_ne_zero (1 : ℚ)
  have n1 : normalize (X : ℚ[X]) = X := (normalize_eq_self_iff_monic X_ne_zero).mpr monic_X
  have n2 : normalize (X + 1 : ℚ[X]) = X + 1 :=
    (normalize_eq_self_iff_monic h1).mpr (by simpa using monic_X_add_C (1 : ℚ))
  rw [n1, n2, natDegree_mul X_ne_zero h1]
  simp

/-- Example 3 (the one the film traces by hand).  `a = X^2`, `b = 1`, `c = -(X^2 + 1)`.
  The three Wronskians agree and equal `-2X`: degree `1 < 2 + 0`, and `a / rad a = X` divides it. -/
example :
    wronskian (X ^ 2 : ℚ[X]) 1 = -2 * X ∧
    wronskian (1 : ℚ[X]) (-(X ^ 2 + 1)) = -2 * X ∧
    wronskian (-(X ^ 2 + 1) : ℚ[X]) (X ^ 2) = -2 * X := by
  refine ⟨?_, ?_, ?_⟩ <;> simp [wronskian] <;> ring

/-- Example 2.  `(X+1)^2 - X^2 = 2X + 1`:  `a = (X+1)^2`, `b = -X^2`, `c = -(2X+1)`.
  Coprime by the explicit Bézout identity `(1-2X)(X+1)^2 + (2X+3) X^2 = 1`.  The theorem gives
  `deg rad(abc) ≥ 3` (by hand, `rad = X (X+1) (2X+1)` has degree exactly 3, so this is sharp too; only the inequality is checked in Lean). -/
example :
    natDegree ((X + 1) ^ 2 : ℚ[X]) + 1 ≤
      (radical ((X + 1) ^ 2 * (-X ^ 2) * (-(2 * X + 1)) : ℚ[X])).natDegree := by
  classical
  have h1 : (X + 1 : ℚ[X]) ≠ 0 := by simpa using X_add_C_ne_zero (1 : ℚ)
  have hA : ((X + 1) ^ 2 : ℚ[X]) ≠ 0 := pow_ne_zero _ h1
  have hB : (-X ^ 2 : ℚ[X]) ≠ 0 := neg_ne_zero.mpr (pow_ne_zero _ X_ne_zero)
  have hC : (-(2 * X + 1) : ℚ[X]) ≠ 0 := by
    intro h
    have := congrArg (fun p => p.coeff 0) h
    simp at this
  have hcop : IsCoprime ((X + 1) ^ 2 : ℚ[X]) (-X ^ 2) :=
    ⟨1 - 2 * X, -(2 * X + 3), by ring⟩
  exact (mason_stothers_charZero hA hB hC hcop (by ring) (Or.inl (by simp))).1

/-- The escape clause is real.  In characteristic 2, `1 + X^2 = (1 + X)^2` is a coprime
  "abc triple" `a = 1`, `b = X^2`, `c = 1 + X^2` (signs are irrelevant mod 2) with `deg c = 2`
  and all three derivatives `0`; Mason–Stothers makes no claim here (the derivative is
  the wrong kind of object when `d/dX X^2 = 0`). -/
example :
    (1 : (ZMod 2)[X]) + X ^ 2 + (1 + X ^ 2) = 0 ∧
    IsCoprime (1 : (ZMod 2)[X]) (X ^ 2) ∧
    derivative ((X : (ZMod 2)[X]) ^ 2) = 0 ∧
    derivative (1 + X ^ 2 : (ZMod 2)[X]) = 0 := by
  have h2 : (2 : (ZMod 2)[X]) = 0 := CharP.ofNat_eq_zero _ 2
  refine ⟨?_, isCoprime_one_left, ?_, ?_⟩
  · calc (1 : (ZMod 2)[X]) + X ^ 2 + (1 + X ^ 2) = 2 * (1 + X ^ 2) := by ring
      _ = 0 := by rw [h2, zero_mul]
  · simp
    exact one_add_one_eq_two.trans h2
  · simp
    exact one_add_one_eq_two.trans h2

end examples

/-! ## 4. Corollary: Fermat's Last Theorem for polynomials (it is in Mathlib) -/

/-- Mathlib derives FLT over `k[X]` from Mason–Stothers (`Polynomial.flt`, proved by
  `Polynomial.flt_catalan`).  Over `ℚ`: for `n ≥ 3`, coprime nonzero `a, b, c` with
  `a^n + b^n = c^n` must all be constants.  The proof is the degree count
  `n·deg a + 1 ≤ deg rad(a^n b^n c^n) ≤ deg a + deg b + deg c` run for each of `a, b, c`. -/
theorem polynomial_flt_rat {n : ℕ} (hn : 3 ≤ n)
    {a b c : ℚ[X]} (ha : a ≠ 0) (hb : b ≠ 0) (hc : c ≠ 0)
    (hab : IsCoprime a b) (heq : a ^ n + b ^ n = c ^ n) :
    a.natDegree = 0 ∧ b.natDegree = 0 ∧ c.natDegree = 0 :=
  Polynomial.flt hn (Nat.cast_ne_zero.mpr (by omega)) ha hb hc hab heq

-- Mathlib also has the version without the coprimality hypothesis:
#check @fermatLastTheoremWith'_polynomial

/-- The concrete shadow of FLT: `X^3 + 1 ≠ c^3` for any polynomial `c` (no cube is `X^3 + 1`).
  This is `polynomial_flt_rat` with `a = X`, `b = 1`; nonconstancy of `a` is the contradiction. -/
example (c : ℚ[X]) : (X : ℚ[X]) ^ 3 + 1 ^ 3 ≠ c ^ 3 := by
  intro h
  have hc : c ≠ 0 := by
    rintro rfl
    have := congrArg (fun p => p.coeff 0) h
    simp at this
  have := (polynomial_flt_rat (n := 3) le_rfl X_ne_zero one_ne_zero hc isCoprime_one_right h).1
  simp at this

end MasonStothersReading

#print axioms MasonStothersReading.mason_stothers
#print axioms MasonStothersReading.mason_stothers_charZero
#print axioms MasonStothersReading.polynomial_flt_rat
