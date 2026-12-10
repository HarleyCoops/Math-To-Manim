# Formal companion: "The abc inequality over the rationals with an explicit tower constant"

Lean 4 / Mathlib formalization of the elementary lemmas in the Math-To-Manim companion
paper *"The abc inequality over the rationals with an explicit tower constant: a reading of an
announced Lean 4 statement"* (Math-To-Manim, Mythos pipeline, Dec 8, 2026, 16 pp., companion to
the film AbcTowerJourney).

The formal target is **Levent Alpöge's** `AbcInequalityRationals.lean` from his statements bundle
(see [`../../README.md`](../../README.md) for provenance; announcement
https://x.com/__alpoge__/status/2130080183470411888, tarball https://alpo.ge/statements_only.tar.gz).

## Attribution and licensing
* The block headed "Alpöge's definitions" at the top of [`AbcCompanion.lean`](AbcCompanion.lean)
  (`naturalRadical`, `NaturalInequalityAt`, `tower`, `AbcInequality`, `Statement`) is copied
  **verbatim** from Alpöge's file (original sha256
  `3272d992967acfe7799c9d401e6b77ae1fe6ff5dc43827cfd61ddfb9d7e8f1af`, lines 1–47). That file is
  **unlicensed** and is **not** covered by this repo's MIT license. All rights stay with the author.
  The only change is that his last declaration, `theorem statement : Statement` (whose proof is the
  unproved placeholder), is **left out**.
* Everything else in this folder (the proofs, README, STATUS) is Math-To-Manim's own work, MIT.

## What is and is not claimed
* **Nothing here proves or refutes Alpöge's `Statement`.** It is an announced, unverified claim.
* Every result marked *conditional* takes `(hA : AbcInequalityRationals.Statement)` (or one
  member `A_n`) as an **explicit hypothesis**. `Statement` is never an axiom.
* The file has no `sorry`, no `admit`, no `axiom`, and no `native_decide`. Every main theorem is
  audited with `#print axioms`. The only axioms that appear are `propext`, `Classical.choice`, and
  `Quot.sound`; see [`print-axioms.out`](print-axioms.out).

## Paper item → Lean theorem
All names are in namespace `AbcCompanion`. `rad` = Alpöge's `naturalRadical`.
An abc triple is `IsAbcTriple a b c := 0 < a ∧ 0 < b ∧ a.Coprime b ∧ a + b = c`, the four
hypotheses of Alpöge's `NaturalInequalityAt`.

| Paper | Lean | Status |
|---|---|---|
| Lemma 3.2(1): `1 ≤ rad m ≤ m`, `rad m = 1 ↔ m = 1` (m ≥ 1) | `lemma_3_2_1` (also `one_le_rad`, `rad_le`, `rad_eq_one_iff`, `rad_dvd`) | proved, unconditional |
| Lemma 3.2(2): `rad(mm') = rad m · rad m'` for coprime m, m' | `lemma_3_2_2` | proved, unconditional |
| Lemma 3.2(3): `m = 2^v m₁`, v ≥ 1, m₁ odd ⇒ `rad m ≤ 2m₁` | `lemma_3_2_3` | proved, unconditional |
| Lemma 3.4(1): c ≥ 2, a, b, c pairwise coprime | `lemma_3_4_1` | proved, unconditional |
| Lemma 3.4(2): `rad(abc) = rad a · rad b · rad c` | `lemma_3_4_2` | proved, unconditional |
| Lemma 3.4(3): `2 ∣ rad(abc)`, `rad(abc) ≥ 2`, `= 2` iff (1,1,2) | `lemma_3_4_3` (`two_dvd_rad`) | proved, unconditional |
| Prop 3.8: `(1, 3^(2^k)−1, 3^(2^k))` is a triple with `c > (2^(k+1)/3)·rad(abc)`, k ≥ 1 | `prop_3_8` (stated as `2^(k+1)·rad(abc) < 3c` in ℕ); helper `three_pow_two_pow_mod` (`2^(k+2) ∣ 3^(2^k) − 1`) | proved, unconditional |
| Prop 3.8: infinitely many hits | `prop_3_8_hits_unbounded` (for every N there is a hit with c > N) | proved, unconditional |
| Prop 3.8: no K works with exponent 1 | `prop_3_8_exponent_one : ¬ NaturalInequalityAt 0 K` for all real K | proved, unconditional |
| Lemma 4.3: `tower(3,x) = 2^2^2^x` (also h = 1, 2) | `tower_three`, `tower_one`, `tower_two` (by `rfl`) | proved, unconditional |
| Lemma 4.3: `x ↦ tower h x` strictly increasing | `tower_strictMono` | proved, unconditional |
| Lemma 5.1 (monotonicity in ε and K) | `lemma_5_1` | proved, unconditional |
| Lemma 5.2: `log₂log₂log₂ K_n = 12n+90`, `log₂ K_{n+1} = (log₂ K_n)^4096`, `K_n < K_{n+1}` | `lemma_5_2_triple_log` (with `Nat.log 2`), `lemma_5_2_exponent`, `K_lt_succ` | proved, unconditional |
| Thm 5.3: `n(ε) = ⌈1/ε⌉ − 1` is the least n with `1/(n+1) ≤ ε` | `one_div_succ_le_iff` | proved, unconditional |
| **Thm 5.3**: `Statement` ⇒ for all real ε > 0, `P(ε, tower 3 (12⌈1/ε⌉+78))` | `theorem_5_3` | **proved, conditional on `Statement`** |
| Thm 5.3: `Statement` ⇒ Masser–Oesterlé (∀ ε > 0, ∃ K) | `masser_oesterle_of_statement` | **proved, conditional on `Statement`** |
| Lemma 3.7 (⇒ direction): `c ≤ K r^(1+ε)` ⇒ `q ≤ 1 + ε + log K / log r` | `quality_le_of_ineq` (`quality` = Def 3.6) | proved, unconditional |
| **Cor 5.6** (5): `A_n` ⇒ `q ≤ 1 + 1/(n+1) + 2^(2^(12n+90))·log 2 / log rad(abc)` | `corollary_5_6_bound` | **proved, conditional on `A_n`** |
| **Cor 5.6**: `Statement` ⇒ for η > 0 only finitely many triples have q > 1 + η | `corollary_5_6_finite` (`Set.Finite` of a set of triples in ℕ³) | **proved, conditional on `Statement`** |
| **Prop 6.1**: ε ≥ 0, c ≤ K ⇒ `c ≤ K·rad(abc)^(1+ε)` | `prop_6_1` | proved, unconditional |
| Prop 6.1: `P(ε,K)` ⇔ its restriction to c > K | `prop_6_1_iff` | proved, unconditional |
| **Cor 6.2**: a triple violating `A_n` has `c > K_n` and more than `2^(2^(12n+90))` binary digits | `corollary_6_2` (digits = `(Nat.digits 2 c).length`) | proved, unconditional |
| Cor 6.2, n = 0: more than `2^(2^90)` binary digits | `corollary_6_2_zero` | proved, unconditional |
| Prop 3.5, Lemma 3.7 (⇐), §7 digit counts, Lemma 7.6, §8 numerics | not formalized | not done (out of scope, see STATUS.md) |

## Build
Tested with **Lean `leanprover/lean4:v4.37.0-rc2`** and **Mathlib `master` @
`9f5e3ee2890d150b4b0cd169c90365256c03287b`** (prebuilt cache; do not build Mathlib from source).
Takes about 10 s once Mathlib's `.olean`s are present.

```bash
mkdir alpoge-lean && cd alpoge-lean          # any scratch dir outside the repo
printf 'name = "alpoge"\ndefaultTargets = []\n\n[[require]]\nname = "mathlib"\nscope = "leanprover-community"\nrev = "9f5e3ee2890d150b4b0cd169c90365256c03287b"\n' > lakefile.toml
echo 'leanprover/lean4:v4.37.0-rc2' > lean-toolchain
lake update && lake exe cache get
lake env lean /path/to/Math-To-Manim/explorations/alpoge-statements/formal/abc-companion/AbcCompanion.lean
```
Expected output: exactly the 23 `#print axioms` lines in `print-axioms.out`, with no errors or warnings.
