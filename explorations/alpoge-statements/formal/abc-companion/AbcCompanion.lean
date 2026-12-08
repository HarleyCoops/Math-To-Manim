/-
  AbcCompanion.lean

  Lean 4 / Mathlib formalization of elementary lemmas from the companion paper
  "The abc inequality over the rationals with an explicit tower constant:
   a reading of an announced Lean 4 statement" (Math-To-Manim, Mythos pipeline,
   December 8, 2026, 16 pp.).

  The definitions in the section `AlpogeDefinitions` below are copied VERBATIM
  from `AbcInequalityRationals.lean` in Levent Alpöge's statements bundle
  (https://alpo.ge/statements_only.tar.gz, announced at
  https://x.com/__alpoge__/status/2130080183470411888).  That file is
  unlicensed and is reproduced only for attribution and exact reference.
  The single change: Alpöge's final declaration `theorem statement`, whose proof
  is the unproved placeholder, is OMITTED.  Alpöge's `Statement` is never assumed as an axiom here; every
  conditional theorem takes it as an explicit hypothesis `(hA : Statement)`.

  Nothing in this file proves or refutes `Statement`.
-/
import Mathlib

/-! ### Alpöge's definitions (verbatim, minus the final unproved theorem) -/

set_option autoImplicit false
set_option relaxedAutoImplicit false
set_option maxSynthPendingDepth 3

namespace AbcInequalityRationals

section

namespace AbcStatement

open NumberField Height IsDedekindDomain Real Module

def naturalRadical (m : ℕ) : ℕ := ∏ p ∈ m.primeFactors, p

def NaturalInequalityAt (ε K : ℝ) : Prop :=
  ∀ a b c : ℕ, 0 < a → 0 < b → a.Coprime b → a + b = c → (c : ℝ) ≤ K * (naturalRadical (a * b * c) : ℝ) ^ (1 + ε)

end AbcStatement

end

section

namespace AbcStatement

def tower : ℕ → ℕ → ℕ
  | 0, x => x
  | h + 1, x => 2 ^ tower h x

end AbcStatement

end

section

namespace AbcStatement

def AbcInequality : Prop := ∀ n : ℕ, NaturalInequalityAt (1 / (n + 1)) (tower 3 (12 * n + 90) : ℕ)

end AbcStatement

end

def Statement : Prop :=
  AbcStatement.AbcInequality

-- (Alpöge's unproved `theorem statement : Statement` is intentionally omitted.)

end AbcInequalityRationals

/-! ### Companion-paper lemmas -/

namespace AbcCompanion

open AbcInequalityRationals AbcInequalityRationals.AbcStatement

local notation "rad" => naturalRadical

/-! #### Lemma 3.2 -/

theorem rad_dvd (m : ℕ) : rad m ∣ m := Nat.prod_primeFactors_dvd m

theorem one_le_rad (m : ℕ) : 1 ≤ rad m := by
  unfold naturalRadical
  exact Nat.one_le_iff_ne_zero.mpr
    (Finset.prod_ne_zero_iff.mpr fun p hp => (Nat.prime_of_mem_primeFactors hp).ne_zero)

/-- Lemma 3.2(1), upper bound. -/
theorem rad_le {m : ℕ} (hm : 1 ≤ m) : rad m ≤ m := Nat.le_of_dvd hm (rad_dvd m)

theorem prime_dvd_rad {m p : ℕ} (hm : m ≠ 0) (hp : p.Prime) (hpm : p ∣ m) : p ∣ rad m :=
  Finset.dvd_prod_of_mem _ (Nat.mem_primeFactors.mpr ⟨hp, hpm, hm⟩)

/-- Lemma 3.2(1), `rad m = 1 ↔ m = 1` for `m ≥ 1`. -/
theorem rad_eq_one_iff {m : ℕ} (hm : 1 ≤ m) : rad m = 1 ↔ m = 1 := by
  constructor
  · intro h
    by_contra hne
    obtain ⟨p, hp, hpm⟩ := Nat.exists_prime_and_dvd hne
    have := Nat.le_of_dvd (by omega) (prime_dvd_rad (by omega) hp hpm)
    have := hp.two_le
    omega
  · rintro rfl; simp [naturalRadical]

/-- Lemma 3.2(1), packaged. -/
theorem lemma_3_2_1 {m : ℕ} (hm : 1 ≤ m) : 1 ≤ rad m ∧ rad m ≤ m ∧ (rad m = 1 ↔ m = 1) :=
  ⟨one_le_rad m, rad_le hm, rad_eq_one_iff hm⟩

/-- Lemma 3.2(2): the radical is multiplicative on coprime arguments. -/
theorem lemma_3_2_2 {m m' : ℕ} (h : m.Coprime m') : rad (m * m') = rad m * rad m' := by
  unfold naturalRadical
  rw [Nat.Coprime.primeFactors_mul h, Finset.prod_union (Nat.Coprime.disjoint_primeFactors h)]

theorem rad_prime_pow {p v : ℕ} (hp : p.Prime) (hv : v ≠ 0) : rad (p ^ v) = p := by
  unfold naturalRadical
  rw [Nat.primeFactors_prime_pow hv hp, Finset.prod_singleton]

/-- Lemma 3.2(3): if `m = 2^v m₁` with `v ≥ 1` and `m₁` odd then `rad m ≤ 2 m₁`. -/
theorem lemma_3_2_3 {v m₁ : ℕ} (hv : 1 ≤ v) (hodd : Odd m₁) : rad (2 ^ v * m₁) ≤ 2 * m₁ := by
  have hcop : (2 ^ v).Coprime m₁ := Nat.Coprime.pow_left _ (Nat.coprime_two_left.mpr hodd)
  rw [lemma_3_2_2 hcop, rad_prime_pow Nat.prime_two (by omega)]
  exact Nat.mul_le_mul_left _ (rad_le (Nat.one_le_iff_ne_zero.mpr (by rintro rfl; simp at hodd)))

/-- Submultiplicativity (used for Prop 3.8; not stated in the paper). -/
theorem rad_mul_le {m m' : ℕ} (hm : m ≠ 0) (hm' : m' ≠ 0) : rad (m * m') ≤ rad m * rad m' := by
  unfold naturalRadical
  rw [Nat.primeFactors_mul hm hm', ← Finset.prod_union_inter]
  exact Nat.le_mul_of_pos_right _
    (Finset.prod_pos fun p hp => (Nat.prime_of_mem_primeFactors (Finset.mem_inter.mp hp).1).pos)

/-! #### Lemma 3.4 -/

/-- An abc triple (Definition 3.3), with exactly the hypotheses of Alpöge's file. -/
def IsAbcTriple (a b c : ℕ) : Prop := 0 < a ∧ 0 < b ∧ a.Coprime b ∧ a + b = c

/-- Lemma 3.4(1). -/
theorem lemma_3_4_1 {a b c : ℕ} (h : IsAbcTriple a b c) :
    2 ≤ c ∧ a.Coprime b ∧ a.Coprime c ∧ b.Coprime c := by
  obtain ⟨ha, hb, hab, rfl⟩ := h
  refine ⟨by omega, hab, ?_, ?_⟩
  · rw [add_comm]; exact Nat.coprime_add_self_right.mpr hab
  · exact Nat.coprime_add_self_right.mpr hab.symm

/-- Lemma 3.4(2). -/
theorem lemma_3_4_2 {a b c : ℕ} (h : IsAbcTriple a b c) :
    rad (a * b * c) = rad a * rad b * rad c := by
  obtain ⟨-, hab, hac, hbc⟩ := lemma_3_4_1 h
  rw [lemma_3_2_2 (Nat.coprime_mul_iff_left.mpr ⟨hac, hbc⟩), lemma_3_2_2 hab]

/-- Lemma 3.4(3), first part: `rad(abc)` is even. -/
theorem two_dvd_rad {a b c : ℕ} (h : IsAbcTriple a b c) : 2 ∣ rad (a * b * c) := by
  obtain ⟨ha, hb, hab, rfl⟩ := h
  apply prime_dvd_rad (by positivity) Nat.prime_two
  rcases Nat.even_or_odd a with ⟨x, hx⟩ | hao
  · exact Dvd.dvd.mul_right (Dvd.dvd.mul_right ⟨x, by omega⟩ _) _
  rcases Nat.even_or_odd b with ⟨y, hy⟩ | hbo
  · exact Dvd.dvd.mul_right (Dvd.dvd.mul_left ⟨y, by omega⟩ _) _
  · exact Dvd.dvd.mul_left (Odd.add_odd hao hbo).two_dvd _

/-- Lemma 3.4(3): `rad(abc) ≥ 2`, with equality only for `(1,1,2)`. -/
theorem lemma_3_4_3 {a b c : ℕ} (h : IsAbcTriple a b c) :
    2 ∣ rad (a * b * c) ∧ 2 ≤ rad (a * b * c) ∧
      (rad (a * b * c) = 2 ↔ a = 1 ∧ b = 1 ∧ c = 2) := by
  have h2 := two_dvd_rad h
  have hpos : 0 < rad (a * b * c) := one_le_rad _
  refine ⟨h2, Nat.le_of_dvd hpos h2, ?_, ?_⟩
  · intro heq
    obtain ⟨ha, hb, hab, hc⟩ := h
    rw [lemma_3_4_2 ⟨ha, hb, hab, hc⟩] at heq
    have h1 := one_le_rad a; have h2 := one_le_rad b; have h3 := one_le_rad c
    have hra : rad a ≤ 2 := Nat.le_of_dvd (by norm_num) ⟨rad b * rad c, by rw [← heq]; ring⟩
    have hrb : rad b ≤ 2 := Nat.le_of_dvd (by norm_num) ⟨rad a * rad c, by rw [← heq]; ring⟩
    have hrc : rad c ≤ 2 := Nat.le_of_dvd (by norm_num) ⟨rad a * rad b, by rw [← heq]; ring⟩
    have hc1 : c ≠ 1 := by omega
    have hrc1 : rad c ≠ 1 := fun e => hc1 ((rad_eq_one_iff (by omega)).mp e)
    have hrc2 : rad c = 2 := by omega
    rw [hrc2] at heq
    have hab1 : rad a = 1 ∧ rad b = 1 := by
      constructor <;> nlinarith
    have ha1 := (rad_eq_one_iff ha).mp hab1.1
    have hb1 := (rad_eq_one_iff hb).mp hab1.2
    omega
  · rintro ⟨rfl, rfl, rfl⟩
    simpa using rad_prime_pow Nat.prime_two one_ne_zero

/-! #### Proposition 3.8: the exponent cannot be lowered to 1 -/

theorem three_pow_two_pow_mod (k : ℕ) (hk : 1 ≤ k) : ∃ m, 3 ^ 2 ^ k = 2 ^ (k + 2) * m + 1 := by
  induction k, hk using Nat.le_induction with
  | base => exact ⟨1, by norm_num⟩
  | succ k _ ih =>
    obtain ⟨m, hm⟩ := ih
    refine ⟨2 ^ (k + 1) * m ^ 2 + m, ?_⟩
    rw [pow_succ 2 k, pow_mul, hm]
    ring

/-- Proposition 3.8 (main inequality), stated in `ℕ` without division:
for `k ≥ 1`, `(1, 3^(2^k) - 1, 3^(2^k))` is an abc triple and
`2^(k+1) · rad(abc) < 3 c`, i.e. `c > (2^(k+1)/3) · rad(abc)`. -/
theorem prop_3_8 (k : ℕ) (hk : 1 ≤ k) :
    IsAbcTriple 1 (3 ^ 2 ^ k - 1) (3 ^ 2 ^ k) ∧
      2 ^ (k + 1) * rad (1 * (3 ^ 2 ^ k - 1) * 3 ^ 2 ^ k) < 3 * 3 ^ 2 ^ k := by
  obtain ⟨m, hm⟩ := three_pow_two_pow_mod k hk
  have hb : 3 ^ 2 ^ k - 1 = 2 ^ (k + 2) * m := by omega
  have hm0 : m ≠ 0 := by
    rintro rfl
    have : 3 ^ 1 ≤ 3 ^ 2 ^ k := Nat.pow_le_pow_right (by norm_num) Nat.one_le_two_pow
    omega
  refine ⟨⟨one_pos, by rw [hb]; positivity, Nat.coprime_one_left _, by omega⟩, ?_⟩
  have hrb : rad (2 ^ (k + 2) * m) ≤ 2 * m := by
    calc rad (2 ^ (k + 2) * m) ≤ rad (2 ^ (k + 2)) * rad m := rad_mul_le (by positivity) hm0
      _ ≤ 2 * m := by
        rw [rad_prime_pow Nat.prime_two (by omega)]
        exact Nat.mul_le_mul_left _ (rad_le (Nat.one_le_iff_ne_zero.mpr hm0))
  have hrc : rad (3 ^ 2 ^ k) = 3 := rad_prime_pow Nat.prime_three (by positivity)
  have hr : rad (1 * (3 ^ 2 ^ k - 1) * 3 ^ 2 ^ k) ≤ 6 * m := by
    rw [one_mul, hb]
    calc rad (2 ^ (k + 2) * m * 3 ^ 2 ^ k)
        ≤ rad (2 ^ (k + 2) * m) * rad (3 ^ 2 ^ k) := rad_mul_le (by positivity) (by positivity)
      _ ≤ 2 * m * 3 := by rw [hrc]; exact Nat.mul_le_mul_right _ hrb
      _ = 6 * m := by ring
  calc 2 ^ (k + 1) * rad (1 * (3 ^ 2 ^ k - 1) * 3 ^ 2 ^ k) ≤ 2 ^ (k + 1) * (6 * m) :=
        Nat.mul_le_mul_left _ hr
    _ = 3 * (2 ^ (k + 2) * m) := by ring
    _ < 3 * 3 ^ 2 ^ k := by omega

/-- Proposition 3.8, consequence: abc hits (`c > rad(abc)`) exist with `c` arbitrarily large,
so there are infinitely many. -/
theorem prop_3_8_hits_unbounded (N : ℕ) :
    ∃ a b c : ℕ, IsAbcTriple a b c ∧ N < c ∧ rad (a * b * c) < c := by
  obtain ⟨h1, h2⟩ := prop_3_8 (N + 1) (by omega)
  refine ⟨_, _, _, h1, ?_, ?_⟩
  · calc N < 2 ^ (N + 1) := by
          have := Nat.lt_two_pow_self (n := N + 1); omega
      _ < 3 ^ 2 ^ (N + 1) := Nat.lt_pow_self (by norm_num)
  · have : 4 * rad (1 * (3 ^ 2 ^ (N + 1) - 1) * 3 ^ 2 ^ (N + 1)) ≤
        2 ^ (N + 1 + 1) * rad (1 * (3 ^ 2 ^ (N + 1) - 1) * 3 ^ 2 ^ (N + 1)) := by
      apply Nat.mul_le_mul_right
      calc 4 = 2 ^ 2 := by norm_num
        _ ≤ 2 ^ (N + 1 + 1) := Nat.pow_le_pow_right (by norm_num) (by omega)
    omega

/-- Proposition 3.8, final claim: the abc inequality with exponent exactly `1`
(`ε = 0` in Alpöge's `NaturalInequalityAt`) fails for every real constant `K`. -/
theorem prop_3_8_exponent_one (K : ℝ) : ¬ NaturalInequalityAt 0 K := by
  intro hK
  obtain ⟨j, hj⟩ := pow_unbounded_of_one_lt (3 * K) (by norm_num : (1 : ℝ) < 2)
  set k := j + 1 with hkdef
  obtain ⟨⟨ha, hb, hab, hc⟩, hlt⟩ := prop_3_8 k (by omega)
  have h := hK _ _ _ ha hb hab hc
  rw [add_zero, Real.rpow_one] at h
  set r := rad (1 * (3 ^ 2 ^ k - 1) * 3 ^ 2 ^ k)
  have hr : (0 : ℝ) < r := by exact_mod_cast one_le_rad _
  have hlt' : (2 : ℝ) ^ (k + 1) * r < 3 * (3 ^ 2 ^ k : ℕ) := by exact_mod_cast hlt
  have hj' : 3 * K < (2 : ℝ) ^ (k + 1) := by
    calc 3 * K < 2 ^ j := hj
      _ ≤ 2 ^ (k + 1) := pow_le_pow_right₀ (by norm_num) (by omega)
  nlinarith

/-! #### Lemma 4.3: the tower function -/

/-- Lemma 4.3 / Section 1.3: `tower(3, x) = 2^(2^(2^x))`. -/
theorem tower_three (x : ℕ) : tower 3 x = 2 ^ 2 ^ 2 ^ x := rfl

theorem tower_one (x : ℕ) : tower 1 x = 2 ^ x := rfl

theorem tower_two (x : ℕ) : tower 2 x = 2 ^ 2 ^ x := rfl

/-- Lemma 4.3: for each fixed `h`, `x ↦ tower h x` is strictly increasing. -/
theorem tower_strictMono (h : ℕ) : StrictMono (tower h) := by
  induction h with
  | zero => exact strictMono_id
  | succ h ih => exact fun x y hxy => Nat.pow_lt_pow_right (by norm_num) (ih hxy)

/-- The constant `K_n` as a real number: `K_n = 2^(2^(2^(12n+90)))`. -/
theorem K_cast (n : ℕ) : ((tower 3 (12 * n + 90) : ℕ) : ℝ) = (2 : ℝ) ^ 2 ^ 2 ^ (12 * n + 90) := by
  rw [tower_three]; push_cast; rfl

/-- Lemma 5.2 (part): `K_n < K_{n+1}`. -/
theorem K_lt_succ (n : ℕ) : tower 3 (12 * n + 90) < tower 3 (12 * (n + 1) + 90) :=
  tower_strictMono 3 (by omega)

/-- Lemma 5.2 (part): `log₂ K_{n+1} = (log₂ K_n)^4096`, stated exactly in `ℕ`:
`2^(2^(12(n+1)+90)) = (2^(2^(12n+90)))^4096`. -/
theorem lemma_5_2_exponent (n : ℕ) :
    2 ^ 2 ^ (12 * (n + 1) + 90) = (2 ^ 2 ^ (12 * n + 90)) ^ 4096 := by
  rw [← pow_mul, show 12 * (n + 1) + 90 = (12 * n + 90) + 12 by ring, pow_add]
  norm_num [mul_comm]

/-- Lemma 5.2 (part): `log₂ log₂ log₂ K_n = 12n + 90`, via Mathlib's `Nat.log`. -/
theorem lemma_5_2_triple_log (n : ℕ) :
    Nat.log 2 (Nat.log 2 (Nat.log 2 (tower 3 (12 * n + 90)))) = 12 * n + 90 := by
  simp [tower_three, Nat.log_pow]

/-! #### Section 5: what the statement implies -/

/-- Lemma 5.1 (monotonicity): for `ε ≤ ε'` and `0 ≤ K ≤ K'`, `P(ε,K) → P(ε',K')`. -/
theorem lemma_5_1 {ε ε' K K' : ℝ} (hε : ε ≤ ε') (hK0 : 0 ≤ K) (hKK : K ≤ K')
    (h : NaturalInequalityAt ε K) : NaturalInequalityAt ε' K' := by
  intro a b c ha hb hab hc
  have hr : (1 : ℝ) ≤ rad (a * b * c) := by exact_mod_cast one_le_rad _
  calc (c : ℝ) ≤ K * (rad (a * b * c) : ℝ) ^ (1 + ε) := h a b c ha hb hab hc
    _ ≤ K' * (rad (a * b * c) : ℝ) ^ (1 + ε') :=
      mul_le_mul hKK (Real.rpow_le_rpow_of_exponent_le hr (by linarith))
        (by positivity) (by linarith)

/-- `n(ε) = ⌈1/ε⌉ - 1` is the least `n` with `1/(n+1) ≤ ε` (Theorem 5.3, first claim). -/
theorem one_div_succ_le_iff {ε : ℝ} (hε : 0 < ε) (m : ℕ) :
    1 / ((m : ℝ) + 1) ≤ ε ↔ ⌈1 / ε⌉₊ - 1 ≤ m := by
  have hc : 1 ≤ ⌈1 / ε⌉₊ := Nat.one_le_iff_ne_zero.mpr (Nat.ceil_pos.mpr (by positivity)).ne'
  rw [div_le_iff₀ (by positivity), show (⌈1 / ε⌉₊ - 1 ≤ m) ↔ ⌈1 / ε⌉₊ ≤ m + 1 by omega,
    Nat.ceil_le, div_le_iff₀ hε]
  push_cast
  constructor <;> intro h <;> linarith

/-- **Theorem 5.3 (conditional).** Alpöge's `Statement` implies, for every real `ε > 0`,
`c ≤ K_ε · rad(abc)^(1+ε)` for all abc triples, with `K_ε = tower 3 (12⌈1/ε⌉ + 78)`. -/
theorem theorem_5_3 (hA : Statement) {ε : ℝ} (hε : 0 < ε) :
    NaturalInequalityAt ε (tower 3 (12 * ⌈1 / ε⌉₊ + 78) : ℕ) := by
  set n := ⌈1 / ε⌉₊ - 1 with hn
  have hc : 1 ≤ ⌈1 / ε⌉₊ := Nat.one_le_iff_ne_zero.mpr (Nat.ceil_pos.mpr (by positivity)).ne'
  have hK : 12 * ⌈1 / ε⌉₊ + 78 = 12 * n + 90 := by omega
  rw [hK]
  exact lemma_5_1 ((one_div_succ_le_iff hε n).mpr le_rfl) (by positivity) le_rfl (hA n)

/-- **Theorem 5.3, "in particular" (conditional).** `Statement` implies the Masser–Oesterlé
abc conjecture: for every `ε > 0` some constant `K_ε` works. -/
theorem masser_oesterle_of_statement (hA : Statement) :
    ∀ ε : ℝ, 0 < ε → ∃ K : ℝ, NaturalInequalityAt ε K :=
  fun _ hε => ⟨_, theorem_5_3 hA hε⟩

/-- The quality `q(a,b,c) = log c / log rad(abc)` (Definition 3.6). -/
noncomputable def quality (a b c : ℕ) : ℝ := Real.log c / Real.log (rad (a * b * c))

theorem log_rad_pos {a b c : ℕ} (h : IsAbcTriple a b c) : 0 < Real.log (rad (a * b * c)) :=
  Real.log_pos (by exact_mod_cast (lemma_3_4_3 h).2.1)

/-- Lemma 3.7 (one direction used below): for `K > 0`, `c ≤ K r^(1+ε)` implies
`q ≤ 1 + ε + log K / log r`. -/
theorem quality_le_of_ineq {a b c : ℕ} (h : IsAbcTriple a b c) {ε K : ℝ} (hK : 0 < K)
    (hineq : (c : ℝ) ≤ K * (rad (a * b * c) : ℝ) ^ (1 + ε)) :
    quality a b c ≤ 1 + ε + Real.log K / Real.log (rad (a * b * c)) := by
  have hL := log_rad_pos h
  have hr : (0 : ℝ) < rad (a * b * c) := by exact_mod_cast one_le_rad _
  have hc : (0 : ℝ) < c := by
    have h2 := (lemma_3_4_1 h).1
    have h0 : 0 < c := by omega
    exact_mod_cast h0
  have hlog : Real.log c ≤ Real.log K + (1 + ε) * Real.log (rad (a * b * c)) := by
    have := Real.log_le_log hc hineq
    rwa [Real.log_mul hK.ne' (Real.rpow_pos_of_pos hr _).ne', Real.log_rpow hr] at this
  unfold quality
  rw [div_le_iff₀ hL, add_mul, div_mul_cancel₀ _ hL.ne']
  linarith

/-- **Corollary 5.6, inequality (5) (conditional on `A_n`).** -/
theorem corollary_5_6_bound (n : ℕ)
    (hAn : NaturalInequalityAt (1 / (n + 1)) (tower 3 (12 * n + 90) : ℕ))
    {a b c : ℕ} (h : IsAbcTriple a b c) :
    quality a b c ≤ 1 + 1 / (n + 1) +
      (2 : ℝ) ^ 2 ^ (12 * n + 90) * Real.log 2 / Real.log (rad (a * b * c)) := by
  obtain ⟨ha, hb, hab, hc⟩ := h
  have := quality_le_of_ineq ⟨ha, hb, hab, hc⟩ (by rw [K_cast]; positivity)
    (hAn a b c ha hb hab hc)
  rw [K_cast, Real.log_pow] at this
  push_cast at this
  exact this

/-- **Corollary 5.6, finiteness (conditional on `Statement`).** For every `η > 0` only finitely
many abc triples have quality `> 1 + η`. -/
theorem corollary_5_6_finite (hA : Statement) {η : ℝ} (hη : 0 < η) :
    {t : ℕ × ℕ × ℕ | IsAbcTriple t.1 t.2.1 t.2.2 ∧ 1 + η < quality t.1 t.2.1 t.2.2}.Finite := by
  -- choose `n` with `1/(n+1) ≤ η/2`
  obtain ⟨n, hn⟩ := exists_nat_one_div_lt (half_pos hη)
  set ε : ℝ := 1 / ((n : ℝ) + 1) with hεdef
  have hε0 : 0 < ε := by positivity
  have hε1 : ε ≤ 1 := by
    rw [hεdef, div_le_one (by positivity)]; linarith [(n.cast_nonneg : (0 : ℝ) ≤ n)]
  set K : ℝ := ((tower 3 (12 * n + 90) : ℕ) : ℝ) with hKdef
  have hK1 : 1 ≤ K := by rw [hKdef]; exact_mod_cast Nat.one_le_two_pow
  set R : ℝ := Real.exp (2 * Real.log K / η)
  set B : ℕ := ⌈K * R ^ 2⌉₊
  apply (Set.finite_Iic (B, B, B)).subset
  rintro ⟨a, b, c⟩ ⟨⟨ha, hb, hab, hc⟩, hq⟩
  simp only at ha hb hab hc hq
  have htr : IsAbcTriple a b c := ⟨ha, hb, hab, hc⟩
  have hL := log_rad_pos htr
  set r : ℝ := (rad (a * b * c) : ℝ)
  have hr : 0 < r := Nat.cast_pos.mpr (one_le_rad _)
  have hr1 : 1 ≤ r := Nat.one_le_cast.mpr (one_le_rad _)
  have hineq := hA n a b c ha hb hab hc
  have hq' := quality_le_of_ineq htr (by linarith) hineq
  -- `log r < 2 log K / η`
  have hlogr : Real.log r < 2 * Real.log K / η := by
    have h1 : η / 2 < Real.log K / Real.log r := by linarith
    rw [lt_div_iff₀ hL] at h1
    rw [lt_div_iff₀ hη]; linarith
  have hrR : r < R := (Real.log_lt_iff_lt_exp hr).mp hlogr
  have hcB : (c : ℝ) ≤ K * R ^ 2 := by
    calc (c : ℝ) ≤ K * r ^ (1 + ε) := hineq
      _ ≤ K * r ^ (2 : ℝ) :=
          mul_le_mul_of_nonneg_left (Real.rpow_le_rpow_of_exponent_le hr1 (by linarith))
            (by linarith)
      _ = K * r ^ 2 := by rw [Real.rpow_two]
      _ ≤ K * R ^ 2 := mul_le_mul_of_nonneg_left (pow_le_pow_left₀ hr.le hrR.le 2) (by linarith)
  have hcB' : c ≤ B := Nat.cast_le.mp ((hcB.trans (Nat.le_ceil _)))
  show (a, b, c) ≤ (B, B, B)
  exact Prod.mk_le_mk.mpr ⟨by omega, Prod.mk_le_mk.mpr ⟨by omega, hcB'⟩⟩

/-! #### Section 6: the trivial range -/

/-- **Proposition 6.1.** For `ε ≥ 0` and real `K`, every abc triple with `c ≤ K` satisfies
`c ≤ K · rad(abc)^(1+ε)`. -/
theorem prop_6_1 {ε K : ℝ} (hε : 0 ≤ ε) {a b c : ℕ} (_h : IsAbcTriple a b c) (hcK : (c : ℝ) ≤ K) :
    (c : ℝ) ≤ K * (rad (a * b * c) : ℝ) ^ (1 + ε) := by
  have hr : (1 : ℝ) ≤ rad (a * b * c) := by exact_mod_cast one_le_rad _
  have hc : (0 : ℝ) ≤ c := c.cast_nonneg
  have h1 : (1 : ℝ) ≤ (rad (a * b * c) : ℝ) ^ (1 + ε) := Real.one_le_rpow hr (by linarith)
  nlinarith

/-- **Proposition 6.1, consequence.** `P(ε,K)` is equivalent to its restriction to
triples with `c > K`. -/
theorem prop_6_1_iff {ε K : ℝ} (hε : 0 ≤ ε) :
    NaturalInequalityAt ε K ↔
      ∀ a b c : ℕ, 0 < a → 0 < b → a.Coprime b → a + b = c → K < (c : ℝ) →
        (c : ℝ) ≤ K * (rad (a * b * c) : ℝ) ^ (1 + ε) := by
  constructor
  · intro h a b c ha hb hab hc _; exact h a b c ha hb hab hc
  · intro h a b c ha hb hab hc
    rcases le_or_gt (c : ℝ) K with hcK | hcK
    · exact prop_6_1 hε ⟨ha, hb, hab, hc⟩ hcK
    · exact h a b c ha hb hab hc hcK

/-- **Corollary 6.2 (unconditional).** A triple violating the `n`-th inequality has
`c > K_n = 2^(2^(2^(12n+90)))`, hence more than `2^(2^(12n+90))` binary digits. -/
theorem corollary_6_2 (n : ℕ) {a b c : ℕ} (h : IsAbcTriple a b c)
    (hviol : ¬ (c : ℝ) ≤ (tower 3 (12 * n + 90) : ℕ) * (rad (a * b * c) : ℝ) ^ (1 + 1 / ((n : ℝ) + 1))) :
    tower 3 (12 * n + 90) < c ∧ 2 ^ 2 ^ (12 * n + 90) < (Nat.digits 2 c).length := by
  have hlt : tower 3 (12 * n + 90) < c := by
    by_contra hle
    exact hviol (prop_6_1 (by positivity) h (by exact_mod_cast not_lt.mp hle))
  refine ⟨hlt, ?_⟩
  have hc0 : c ≠ 0 := by omega
  rw [Nat.length_digits 2 c (by norm_num) hc0]
  have : 2 ^ 2 ^ (12 * n + 90) ≤ Nat.log 2 c :=
    Nat.le_log_of_pow_le (by norm_num) (by rw [tower_three] at hlt; exact hlt.le)
  omega

/-- Corollary 6.2 for `n = 0`: more than `2^(2^90)` binary digits. -/
theorem corollary_6_2_zero {a b c : ℕ} (h : IsAbcTriple a b c)
    (hviol : ¬ (c : ℝ) ≤ (tower 3 90 : ℕ) * (rad (a * b * c) : ℝ) ^ (1 + 1 / ((0 : ℕ) + 1 : ℝ))) :
    2 ^ 2 ^ 90 < (Nat.digits 2 c).length := by
  have hv : ¬ (c : ℝ) ≤ (tower 3 (12 * 0 + 90) : ℕ) *
      (rad (a * b * c) : ℝ) ^ (1 + 1 / (((0 : ℕ) : ℝ) + 1)) := by
    rw [mul_zero, zero_add]; exact hviol
  have h' := (corollary_6_2 0 h hv).2
  have e : 12 * 0 + 90 = 90 := rfl
  exact e ▸ h'

end AbcCompanion

/-! ### Axiom audit -/
#print axioms AbcCompanion.lemma_3_2_1
#print axioms AbcCompanion.lemma_3_2_2
#print axioms AbcCompanion.lemma_3_2_3
#print axioms AbcCompanion.lemma_3_4_1
#print axioms AbcCompanion.lemma_3_4_2
#print axioms AbcCompanion.lemma_3_4_3
#print axioms AbcCompanion.prop_3_8
#print axioms AbcCompanion.prop_3_8_hits_unbounded
#print axioms AbcCompanion.prop_3_8_exponent_one
#print axioms AbcCompanion.tower_three
#print axioms AbcCompanion.tower_strictMono
#print axioms AbcCompanion.lemma_5_2_exponent
#print axioms AbcCompanion.lemma_5_2_triple_log
#print axioms AbcCompanion.lemma_5_1
#print axioms AbcCompanion.one_div_succ_le_iff
#print axioms AbcCompanion.theorem_5_3
#print axioms AbcCompanion.masser_oesterle_of_statement
#print axioms AbcCompanion.corollary_5_6_bound
#print axioms AbcCompanion.corollary_5_6_finite
#print axioms AbcCompanion.prop_6_1
#print axioms AbcCompanion.prop_6_1_iff
#print axioms AbcCompanion.corollary_6_2
#print axioms AbcCompanion.corollary_6_2_zero
