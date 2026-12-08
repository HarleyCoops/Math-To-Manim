# Mason–Stothers: the polynomial abc theorem, and where it breaks over ℤ

*A film-ready write-up. Math-To-Manim's own work (MIT, like the rest of this repo). It quotes, but does not
copy or depend on, Levent Alpöge's unlicensed statement files; see `../README.md` for their status.*

**Companion file:** [`MasonStothers.lean`](MasonStothers.lean) (compiles against Mathlib, no unfinished proofs,
no new axioms, ends with `#print axioms`). Everything marked **[Lean]** below is checked there.

## 0. What is fact and what is speculation

| Kind | Where |
|---|---|
| **Theorem, machine-checked** | §1–§4 (Mathlib's `Polynomial.abc`, the Wronskian lemmas, FLT for polynomials) |
| **Classical, standard, not formalised here** | §5 (no derivation on ℤ, arithmetic derivative, Buium's δ_p, Vojta's dictionary) |
| **Speculation** | §6 only. It is labelled, and tied to quotes from the companion paper, from Alpöge's Lean files, and from the post as relayed to us. Nothing in §6 is known to be what Alpöge does. |

Two honesty notes about sources.

1. Alpöge's proof is **not public** and nothing has been verified. The companion paper says so itself:
   > "The statement is *announced*; no proof is public and nothing has been verified, by us or by Lean." (abstract)

   and, in §9(4), "**We say nothing about how the announced statement might be proved**, about why 12 and 90 occur, or
   about whether the constants are optimal."
2. The brief for this write-up says Alpöge talks about needing "the right definition" to make the argument work
   over ℤ. **We could not retrieve the post** (x.com answered our fetch with HTTP 403), so we have not seen
   his exact words, and the companion paper does not contain that phrase. Treat "the right definition" as
   second-hand until someone reads the post. Nothing in §1–§5 depends on it.

## 1. The statement

Let `k` be a field, and `a, b, c ∈ k[X]` nonzero with

* `a + b + c = 0` (signs absorbed into `c`; Mathlib uses this symmetric form),
* `a, b` coprime (then all three pairs are coprime, because `c = -(a+b)`).

Write `rad(f)` for the product of the distinct monic irreducible factors of `f`, so
`deg rad(f)` is the number of distinct roots of `f` over the algebraic closure.

> **Mason–Stothers** (Stothers 1981, Mason 1984). Either
> `max(deg a, deg b, deg c) + 1 ≤ deg rad(abc)`,
> or `a' = b' = c' = 0`.

In characteristic 0, `a' = 0` means `a` is constant, so the escape clause just says "the triple is constant".
In characteristic `p` it also covers `p`-th powers (`1 + X² = (1+X)²` in `𝔽₂[X]`), and the theorem says
nothing there. **[Lean]** `mason_stothers_charZero` and the `ZMod 2` example.

**The real Mathlib name** (confirmed in the installed Mathlib, `Mathlib/NumberTheory/FLT/MasonStothers.lean`):

```lean
protected theorem Polynomial.abc {k : Type*} [Field k] [DecidableEq k]
    {a b c : k[X]} (ha : a ≠ 0) (hb : b ≠ 0) (hc : c ≠ 0)
    (hab : IsCoprime a b) (hsum : a + b + c = 0) :
    (natDegree a + 1 ≤ (radical (a * b * c)).natDegree ∧
      natDegree b + 1 ≤ (radical (a * b * c)).natDegree ∧
      natDegree c + 1 ≤ (radical (a * b * c)).natDegree) ∨
      derivative a = 0 ∧ derivative b = 0 ∧ derivative c = 0
```

(Authors Jineon Baek and Seewoo Lee, Apache 2.0, following Snyder's and Lemmermeyer's notes.)

Read it as an abc inequality: "size" is degree, "radical" is the radical, and the conclusion is

> `deg c ≤ deg rad(abc) − 1`, i.e. **exponent exactly 1, constant exactly 1, and even a margin of 1.**

Keep that sentence for §5. Over ℤ, Alpöge's announced statement has exponent `1 + 1/(n+1)` and a
tower constant `2^(2^(2^(12n+90)))`. The polynomial world has neither the `ε` nor the `K`.

## 2. A worked example the film can trace by hand

`a = X²`, `b = 1`, `c = −(X² + 1)` over ℚ. They add to zero and are coprime.

* `rad(abc) = X·(X²+1)`, degree 3. `max deg = 2`, and `2 + 1 ≤ 3` holds **with equality**.
* Wronskian `W(a,b) = a b' − a' b = X²·0 − 2X·1 = −2X`.
  `W(b,c) = b c' − b' c = −2X` and `W(c,a) = c a' − c' a = −2X`. All three are equal. **[Lean, Example 3]**
* `deg W = 1 < deg a + deg b = 2`, and `X = a / rad(a)` divides `W`. The repeated factor `X²` of `a` is what makes
  `W` divisible by `X`, which is exactly the proof below in miniature.

Two more checked examples: `1 + X = (1+X)` (sharp: `deg rad = 2 = deg c + 1`), and
`(X+1)² − X² = 2X + 1`, coprime via the Bézout identity `(1−2X)(X+1)² + (2X+3)X² = 1`
(`deg rad = 3 = 2 + 1`, sharp). **[Lean]**

## 3. Why the proof works

Put `W = a b' − a' b`, the **Wronskian** of `a` and `b`.

**Step 1. The three Wronskians agree.** `W(a,b) = a b' − a' b` is bilinear and alternating (`W(f,f) = 0`).
Substituting `c = −a − b` gives `W(b,c) = W(a,b)` and `W(c,a) = W(a,b)`. **[Lean]** `wronskian_eq_of_sum_zero`.
This is the only place `a + b + c = 0` enters, and it uses that **differentiation is additive**.

**Step 2. If `W = 0`, the derivatives vanish.** `W = 0` says `(a/b)' = 0`. In characteristic 0 that makes `a/b` a constant, and
coprimality then makes `a` and `b` constants (so `c` too). In characteristic `p` it makes `a/b` a `p`-th power, which Mathlib
packages as `a' = b' = c' = 0`. This is the escape clause.

**Step 3. If `W ≠ 0`, the degree of `W` drops.** `deg W < deg a + deg b`. Expand: `a b'` and `a' b` both have
degree `≤ deg a + deg b − 1`, because **differentiating lowers the degree by at least one**.
So `deg W ≤ deg a + deg b − 1`. **[Lean]** `natDegree_wronskian_lt_add`.

**Step 4. The derivative eats exactly one copy of each repeated prime.** If `p^e` exactly divides `a`, write
`a = p^e m`. The Leibniz rule gives `a' = e p^(e−1) p' m + p^e m'`, so `p^(e−1) | a'`. Doing this for every prime,
`a / rad(a)` divides `a'`, hence divides `W(a,b)`. The same for `b` and (using Step 1) for `c`. **[Lean]**
`divRadical_dvd_derivative`, `divRadical_dvd_wronskian_left`.

**Step 5. Glue with coprimality and count degrees.** `a/rad a`, `b/rad b`, `c/rad c` are pairwise coprime and
each divides `W`, so their product `abc / rad(abc)` divides `W`. Therefore (if `W ≠ 0`)

```
deg a + deg b + deg c − deg rad(abc)  =  deg( abc / rad(abc) )  ≤  deg W  ≤  deg a + deg b − 1,
```

which rearranges to `deg c + 1 ≤ deg rad(abc)`. The roles of `a, b, c` are symmetric, so the same holds for `a` and `b`.
**[Lean]** the proof of `Polynomial.abc` in Mathlib is this argument almost line for line.

**One-line summary for the film:** *a repeated root forces a common factor with the derivative; the Wronskian is a
derivative-built polynomial that is one degree too small to hold all those common factors unless there are many
distinct roots.*

### What the derivative `d/dX` is doing, three jobs, no more

| Job | Property used | Where |
|---|---|---|
| (D1) turn `a + b + c = 0` into an equation between *different pairs* | additive (and Leibniz, for bilinearity) | Step 1 |
| (D2) a size drop | `deg f' ≤ deg f − 1`, so `deg W < deg a + deg b` | Step 3 |
| (D3) make the radical visible | `p^e ‖ a ⇒ p^(e−1) | a'` | Step 4 |

Three more things the proof silently uses: **the base is a field** (so constants are units and cost nothing),
**degree is additive and ultrametric** (`deg(fg) = deg f + deg g`, `deg(f+g) ≤ max`), and **`X` exists** (there is a
variable to differentiate in, and it has degree 1).

### A consequence worth a scene: Fermat's Last Theorem for polynomials

In characteristic 0, run Mason–Stothers on `a^n + b^n = c^n` (`n ≥ 3`, coprime, not all constant):
`n·deg a + 1 ≤ deg rad(a^n b^n c^n) ≤ deg a + deg b + deg c`, and the same for `b` and `c`. Add the three
inequalities and `n·(Σ deg) + 3 ≤ 3·(Σ deg)`, impossible for `n ≥ 3`. Mathlib has this as
`Polynomial.flt` (char `k` not dividing `n`; positive characteristic needs an extra descent step), and more generally `Polynomial.flt_catalan`, and the unconditional
`fermatLastTheoremWith'_polynomial`. **[Lean]** `polynomial_flt_rat`, and the example `X³ + 1 ≠ c³` for every `c ∈ ℚ[X]`.

## 4. The dictionary to ℤ, and the one-line obstruction to a naive port

| `k[X]` | `ℤ` | Same? |
|---|---|---|
| nonzero `f` | positive integer `n` | yes |
| `rad(f)` | `rad(n)` | yes, literally the same definition |
| `deg f` | `log n` | additive under products in both |
| `deg(f+g) ≤ max(deg f, deg g)` | `log(m+n) ≤ log max + log 2` | **no**: ultrametric vs archimedean |
| `d/dX`, a derivation lowering `deg` | **nothing** | **no** |
| coprime `a, b` over a field of constants | coprime integers | yes |
| `a + b = c` | `a + b = c` | yes |
| constants (units) cost nothing | integers `> 1` are not units, they cost `log` | **no** |

So the proof's *statement* transfers verbatim and its *engine* (the derivation) does not. The next section
makes that precise.

## 5. Exactly where the proof breaks over ℤ

### 5.1 There is no derivation on ℤ at all

A derivation is an additive map `D : ℤ → ℤ` with `D(mn) = m D(n) + n D(m)`. Then `D(1) = D(1·1) = 2D(1)`, so
`D(1) = 0`, and additivity gives `D(n) = n·D(1) = 0` for every integer `n`. **The only derivation of ℤ is zero.**
(ℤ has no "variable"; `Spec ℤ` is not a curve over any field, and "`ℤ` over `𝔽₁`" has no tangent direction we
know how to write down.) So D1, D2, D3 all fail at once: there is no Wronskian to build.

### 5.2 The arithmetic derivative keeps Leibniz and loses additivity

The classical **arithmetic derivative** (Barbeau; Ufnarovski–Åhlander) sets `p' = 1` for primes `p`, `1' = 0`, and
`(mn)' = m'n + mn'`. Then `n' = n·Σ v_p(n)/p`. It even satisfies D3: if `p^e ‖ n` then `p^(e−1) | n'`.
But it is **not additive**:

* `(2+3)' = 5' = 1`, but `2' + 3' = 2`.
* `(1+8)' = 9' = 6`, but `1' + 8' = 0 + 12 = 12`.
* `(2+2)' = 4' = 4`, but `2' + 2' = 2`.

So `W(a,b) = W(b,c)` (job D1) fails, and with it the whole alternating-form trick. There is also no uniform size drop (D2):
`(2^k)' = k·2^(k−1)` is about half of `2^k` times `k`, while `p' = 1` for a prime collapses completely, so the size of `n'` is not controlled
by the size of `n` in a way that interacts with the radical. One of the three jobs (D3) is met; two are not.

### 5.3 Buium's `p`-derivations and Fermat quotients: additive up to a carry, and the size goes the wrong way

Buium's arithmetic analogue of a derivation is, for each prime `p`, the **Fermat quotient** operator
`δ_p(x) = (x − x^p)/p` (more generally `(φ(x) − x^p)/p` for a Frobenius lift `φ`). It satisfies

* `δ_p(xy) = x^p δ_p(y) + y^p δ_p(x) + p δ_p(x) δ_p(y)`,
* `δ_p(x + y) = δ_p(x) + δ_p(y) + C_p(x,y)` with the **carry** `C_p(x,y) = (x^p + y^p − (x+y)^p)/p`.

Example `p = 2`: `δ_2(1+1) = δ_2(2) = −1`, but `δ_2(1) + δ_2(1) = 0`; the missing `−1` is the carry `−xy`.
This is the right *p-adic* notion of derivative (it is how `p`-adic completions of arithmetic curves get jet spaces),
but for abc it has two defects:

* it is **per prime**, not one global operator; and the carry is exactly what destroys `W(a,b) = W(b,c)`;
* it **raises** archimedean size: `|δ_p(n)| ≈ n^p / p`, the opposite of `deg f' ≤ deg f − 1` (D2). Its smallness is only `p`-adic.

(A global bookkeeping of "`δ_p` for all `p` at once, compatibly" is what Borger calls a **Λ-ring structure** and
associates with descent to `𝔽₁`. Under that reading ℤ carries *some* structure, but it is the identity-Frobenius structure, not a "d/dX".)

### 5.4 Size versus degree: ultrametric against archimedean, and constants that are not units

* **Degree is a non-archimedean valuation** (the place at ∞ of `k[X]`) and `deg(f+g) ≤ max`. The integers' size `log|n|`
  is **archimedean**: only `log(m+n) ≤ log max(m,n) + log 2`. A loss of `log 2` per addition is harmless taken once, and it is
  absorbed by the constant `K`; the real damage is the next bullet and §5.1.
* **Constants are units over a field, and cost nothing; over ℤ they are the arithmetic.** In `ℚ[X]`,
  `(X^N − 1)' = N X^(N−1)` and `N` is a unit, so `X^N − 1` is squarefree and the triple `1 + (X^N − 1) = X^N` has `deg rad = N + 1 > deg c`.
  The integer twin `1 + (3^N − 1) = 3^N` with `N = 2^k` is **not** squarefree: `2^(k+2) | 3^(2^k) − 1`. The "derivative" factor
  `N = 2^k` is not a unit, it has size `log N`, and it is exactly what makes the radical small.
  This is the content of the companion paper's **Proposition 3.8** (`a = 1, b = 3^(2^k) − 1, c = 3^(2^k)` gives `c > (2^(k+1)/3)·rad(abc)`):
  over ℤ **exponent 1 with any constant is false**, while over `k[X]` it is a theorem. So the `ε` and the constant `K` in
  Alpöge's statement are not artefacts; they are forced by this mismatch, and whatever replaces D1–D3 must pay for non-unit constants somewhere.

### 5.5 What people actually tried (and what the dictionary says)

* **Nevanlinna / Vojta dictionary.** Mason–Stothers is the polynomial case of Nevanlinna's Second Main Theorem with a truncated counting function
  (the radical is exactly the truncation at multiplicity 1). Vojta's dictionary sends this to abc, with **heights** in place of degree and
  the product formula (including the archimedean place) in place of `deg = Σ orders`. The dictionary predicts the right *statement*; it does not supply the proof.
* **Arakelov geometry.** Replace the degree of a line bundle by an arithmetic degree that adds an archimedean contribution, and Riemann–Hurwitz by an
  arithmetic version (a discriminant term for the branch locus). The Riemann–Hurwitz proof of Mason (char 0) is the one that visibly has this
  analogue: the map `f = a/c : ℙ¹ → ℙ¹` has degree `d = max deg`, and Riemann–Hurwitz gives `2d − 2 ≥ Σ (e_P − 1)` over the points `P` above `0, 1, ∞`,
  i.e. `2d − 2 ≥ 3d − N` where `N` is the number of those points, so `N ≥ d + 2`; discounting a possible point at ∞ gives `d + 1 ≤ deg rad(abc)`.
  An arithmetic version has to price the ramification, and a `log|disc|` term is the natural candidate; that is the standard heuristic for why Szpiro's
  conjecture and the number-field abc statements carry a discriminant.
* **Mochizuki's inter-universal Teichmüller theory** is the best known claimed route to abc; its status is disputed (Scholze–Stix, *Why abc is still a conjecture*, 2018).
  Not discussed further here, and Alpöge's work is not described as related to it in any source we hold.
* **Unconditional explicit bounds** (Stewart–Yu 2001 and predecessors) are exponential in a power of `rad(abc)`, a different method (linear forms in logarithms)
  and a different order of magnitude from either Mason–Stothers or the announced tower-constant statement.

So: the engine of Mason–Stothers is *differentiation in a variable*. Every arithmetic substitute above keeps one or two of {Leibniz, additivity,
size drop, ultrametricity, units-for-constants} and loses the others.

## 6. Speculation: what a "right definition" would have to supply

**Everything in this section is conjecture on our part**, offered so a film can pose the question honestly. We do not know what Alpöge's
definition is, or whether the proof has this shape.

Anchors we do hold:

1. **The post, as relayed to us:** needing "the right definition" to make the argument work over ℤ. (Second-hand; not seen by us, see §0.)
2. **The repo's record of the post** (`../README.md`): Alpöge and a colleague, "using Claude heavily", announce abc over number fields and a list of effective results; "proofs announced, not public".
3. **The companion paper, abstract and §9(4):** the announced statement is `c ≤ 2^(2^(2^(12n+90))) · rad(abc)^(1+1/(n+1))`, and the paper "says nothing about how [it] might be proved".
4. **The Lean file for number fields, `AbcInequalityFields.lean`** (which we can read, and quote for commentary):

   ```lean
   noncomputable def logarithmicRadical (x : F) : ℝ :=
     (∑ᶠ (v : HeightOneSpectrum (𝓞 F)) (_ : v.valuation F x ≠ 1 ∨ v.valuation F (x - 1) ≠ 1),
       log (Ideal.absNorm v.asIdeal)) / finrank ℚ F
   ...
   absoluteLogHeight x ≤ (1 + ε) * (logarithmicRadical x + log |(discr F : ℝ)| / d) + C
   ```
   Two observations, both about the *statement*, not the proof: it is phrased for `x ≠ 0, 1` (a point of `ℙ¹ ∖ {0,1,∞}`, i.e. the function `a/c` of §5.5),
   and it has an explicit `log|disc|/d` term. That is the shape of an arithmetic Riemann–Hurwitz / Belyi-type bound, which is consistent with (but does not
   prove) the idea that the proof is organised the way Mason's Riemann–Hurwitz proof is.

Given only that, a "right definition" that fills the gap would at minimum have to supply a replacement for the three jobs of `d/dX`:

| Job | What the arithmetic stand-in would need | Fails for |
|---|---|---|
| **R1** (≈ D1) an operation on triples `(a,b,c)` with `a + b = c` that makes three "Wronskians" agree | additivity, or additivity *up to a controlled error* (a carry bounded in size) | the arithmetic derivative (§5.2); Buium's δ_p, carry uncontrolled (§5.3) |
| **R2** (≈ D2) a **size drop** in the *archimedean* size | `size(D n) ≤ size(n) − gain`, with the gain measurable at ∞ | `δ_p` raises size (§5.3); `n'` has no uniform control (§5.2) |
| **R3** (≈ D3) the radical visible | `p^e ‖ n ⇒ p^(e−1) | D n`, for all `p` simultaneously | δ_p only at its own `p`; `n'` OK |
| **R4** a place for the **archimedean** valuation to live | a metric/Arakelov structure on `Spec ℤ`, with the product formula | any purely algebraic derivation |
| **R5** an account of **non-unit constants** (Proposition 3.8) | a cost for the factor `2^k` that is paid in `ε` and `K`, not in the exponent | any construction that works "up to units" |

One might guess that the constants `12`, `90` and the tower of height 3 record what an argument pays for R1–R5, and that `ε > 0` is where
exponent 1 fails by Proposition 3.8. That is a guess with no support in any text we hold; the paper explicitly declines to explain the constants.

What would **falsify** this reading: if the post says the definition is of something not in the table (for example a notion of `radical`, not of
`derivative`), then the real obstruction Alpöge is naming may be elsewhere (e.g. the definition of "height of `x`" at the bad places `x ≠ 1`
visible in `logarithmicRadical` above). Someone should read the post.

## 7. A beat list for the film

Ten acts, big zoom at act 7 (60–70% of the way in). Verbs are the Mythos cinematographer's vocabulary.

1. **HEADLINE.** `a + b = c`. On the left, integers: `1 + 8 = 9`, `rad = 6`. On the right, polynomials: `X² + 1 = −c`.
   Question card: *how big can the sum be compared with the radical?*
2. **SHOW.** The theorem, `deg c + 1 ≤ deg rad(abc)`, on screen. Beside it Alpöge's integer statement with `ε` and the tower constant.
   The gap between them is the film. (**CAPTION:** the polynomial one has no `ε`, no `K`.)
3. **SHOW.** Worked example, tracing `X² + 1 + (−c)`: roots drawn as dots on the plane, each repeated root as a stacked dot; `deg rad` is the count of distinct dots.
4. **TERM_TOUR.** Define the Wronskian `W = a b' − a' b` term by term. **TRANSFORM** `W(a,b) → W(b,c) → W(c,a)`: the same `−2X` each time.
5. **SHOW.** Degree bookkeeping: `deg W ≤ deg a + deg b − 1`. The leading terms cancel and a bar of height 1 is lost. **PULL_BACK** to the whole inequality.
6. **BEAT.** Pause on a question card: *where does the radical come from?* (setup for the zoom).
7. **ZOOM_IN (the big zoom, ~65%).** Into **one prime power** `p^e ‖ a`. The derivative, `a' = e p^(e−1) p' m + p^e m'`, eats exactly one copy of `p`; `p^(e−1)` survives and divides `W`. Slow, tight, almost still: this is the one idea.
   **PULL_BACK** to the global picture: `abc / rad(abc) | W`, then the one-line chain of inequalities. (**RETURN** to the full theorem.)
8. **SHOW.** Fermat's Last Theorem for polynomials falls out in one line (the three-inequality sum, `n ≥ 3`). **CAPTION:** it is in Mathlib; it compiles. (Cut to the Lean file and `#print axioms`.)
9. **TRANSFORM to ℤ.** Same triple, now `1 + (3^(2^k) − 1) = 3^(2^k)` with the factor `2^(k+2)` glowing: the "constant" that is not a unit. Each of the three jobs of `d/dX` is crossed out in turn: no derivation (`D(1) = 0 ⇒ D = 0`); the arithmetic derivative is not additive (`(2+3)' = 1 ≠ 2`); the Fermat quotient adds a carry and makes numbers *bigger*.
10. **CAPTION / HEADLINE.** *Alpöge says a right definition is the missing piece.* (Mark as reported, announced, unverified.) Close on the five requirements R1–R5 as empty slots on screen, and the announced statement with `sorry`. End on the open question, not a claim.

## 8. References and reproducibility

* Mathlib: `Mathlib/NumberTheory/FLT/MasonStothers.lean` (`Polynomial.abc`), `.../FLT/Polynomial.lean` (`Polynomial.flt`, `Polynomial.flt_catalan`,
  `fermatLastTheoremWith'_polynomial`), `Mathlib/RingTheory/Polynomial/Wronskian.lean`, `.../Polynomial/Radical.lean`. Authors of the Mathlib proof: J. Baek and S. Lee (Apache 2.0).
* R. C. Mason, *Diophantine equations over function fields* (1984); W. W. Stothers, *Polynomial identities and Hauptmoduln* (1981); N. Snyder, *An alternative proof of Mason's theorem* (2000).
* A. Buium, *Arithmetic analogues of derivations*, J. Algebra 198 (1997); *Arithmetic Differential Equations* (2005). J. Borger, *Λ-rings and the field with one element* (2009).
* P. Vojta, *Diophantine Approximations and Value Distribution Theory* (1987). P. Scholze, J. Stix, *Why abc is still a conjecture* (2018).
* Companion paper: `docs/showcase/abc-tower-journey/paper.pdf` (on `main`): *The abc inequality over the rationals with an explicit tower constant* (Math-To-Manim), Prop. 3.8, §9.
* Reproduce the Lean check: Lean `v4.37.0-rc2` with Mathlib, `lake env lean MasonStothers.lean` (about 5 s on a warm cache).
