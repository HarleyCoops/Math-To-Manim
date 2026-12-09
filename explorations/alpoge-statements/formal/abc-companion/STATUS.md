# STATUS: abc companion formalization

Last updated 2026-12-08. Single file `AbcCompanion.lean`, elaborates cleanly (no errors, no warnings)
on Lean v4.37.0-rc2 + Mathlib 9f5e3ee. No `sorry`, `admit`, `axiom` or `native_decide`.

## Done
All six requested targets are proved:

* radical lemmas 3.2 and 3.4: unconditional
* Prop 3.8 (exponent cannot be 1): unconditional
* `tower 3 x = 2^2^2^x`: unconditional (`rfl`)
* Theorem 5.3 and Masser–Oesterlé: conditional on `Statement` as a hypothesis
* Corollary 5.6: bound conditional on `A_n`, finiteness conditional on `Statement`
* Section 6 trivial range (Prop 6.1, Cor 6.2): unconditional

## Checks against the paper
No mathematical errors were found in the formalized items. Notes:

1. **Prop 3.8 statement form.** The paper writes `c > (2^(k+1)/3) rad(abc)`. The Lean version
   uses the equivalent `2^(k+1)·rad(abc) < 3c` in ℕ. The proof uses submultiplicativity
   `rad(xy) ≤ rad x · rad y` (`rad_mul_le`) in place of the paper's "write b = 2^v m₁ with m₁ odd". The
   content is the same.
2. **Lemma 3.4(3) proof.** The Lean proof is shorter than the paper's: from
   `rad a · rad b · rad c = 2` two of the three radicals are 1. The paper's argument is still correct.
3. **Prop 6.1 hypothesis.** `ε ≥ 0` is the paper's hypothesis, and the formalization keeps it. The proof
   only needs `1 + ε ≥ 0`.
4. **Section 2 / 4.1 remark "We did not run Lean on the file."** Now superseded. Alpöge's
   `AbcInequalityRationals.lean` elaborates on the toolchain above, with only the expected
   `declaration uses sorry` warning. The paper's description of it is accurate: 51 lines, 29 non-blank,
   definitions at lines 15, 17, 28, 40, 46 and the theorem at line 49.
5. **Corollary 5.6.** The finiteness part needs only `A_n` for a single n with `1/(n+1) < η/2`, not
   the whole family. The Lean theorem still assumes `Statement`, as the paper does.

## Not done (out of scope for this pass; no blocker found)
* Prop 3.5 (`a = b = 2^k` shows coprimality is needed). Easy, just not requested.
* Lemma 3.7 reverse direction (`q ≤ 1+ε+log K/log r ⇒ c ≤ K r^(1+ε)`). Easy, not needed.
* Section 7 (decimal digit counts of `K_0`, bounds on log₁₀ 2, `D₁`, `D₂`). These need certified
  real-number bounds on `log 10 2`. Exact digit counts of `2^90` are fine with `norm_num`, but
  `2^(2^90)` cannot be evaluated: the Lean kernel refuses `Nat.pow` with exponents ≥ 2^32 (seen in this
  work). Any formal treatment has to go through `Nat.log`/`Real.logb` lemmas, never evaluation.
* Lemma 7.6 (triple logarithm h on reals), Section 8 numerics (Reyssat qualities with error bounds).

## Gotcha recorded
Writing `2^2^90` and `2^2^(12*0+90)` so that Lean has to identify them by unfolding makes the kernel
try to evaluate the power and fail ("kernel refused to evaluate `Nat.pow`"). `corollary_6_2_zero`
gets around this by transporting along `12*0+90 = 90` with `▸`.
