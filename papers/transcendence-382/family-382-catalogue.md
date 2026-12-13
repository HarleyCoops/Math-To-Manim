# openai/math family 382 at commit 0a7d702ba75db81ba09de7600adeefcd637588c1 (catalogue and history entries, copied unchanged)

## history.md, December 12, 2026

## December 12, 2026

**New Results Added**

We have added a total of twelve new manuscripts.

*Transcendence* ([family 382](CONTENTS.md#family-382)). This family of manuscripts builds on the theory of the [Euclidean geometry of tensors](preprints/Euclidean-geometry-in-the-asymptotic-spectrum-of-tensors-November-24-2026/paper.pdf) from our [November 24 announcement](history.md#november-24-2026), which contained results on the computational complexity of algorithms, including [matrix multiplication](preprints/The-matrix-multiplication-exponent-is-nine-fourths-November-24-2026/paper.pdf), [integer multiplication](preprints/The-logarithmic-exponent-of-integer-multiplication-on-tapes-November-24-2026/paper.pdf), and [finite Fourier transforms](preprints/The-logarithmic-exponent-of-finite-Fourier-transforms-November-24-2026/paper.pdf). Perhaps surprisingly, the Euclidean geometry of tensors developed into a theory of [arithmetic tensor geometry](preprints/Arithmetic-tensor-geometry-December-11-2026/paper.pdf) that turned out to be useful for studying transcendence.

- [Arithmetic tensor geometry](preprints/Arithmetic-tensor-geometry-December-11-2026/paper.pdf)
- [Adelic comparison for tensors and Hodge filtrations](preprints/Adelic-comparison-for-tensors-and-Hodge-filtrations-December-11-2026/paper.pdf)
- [Monodromy and algebraic relations among periods](preprints/Monodromy-and-algebraic-relations-among-periods-December-11-2026/paper.pdf)
- [Schanuel’s conjecture](preprints/Schanuels-conjecture-December-11-2026/paper.pdf)
- [The Mumford–Tate conjecture for abelian varieties](preprints/The-Mumford-Tate-conjecture-for-abelian-varieties-December-11-2026/paper.pdf)
- [Algebraic independence of odd zeta values](preprints/Algebraic-independence-of-odd-zeta-values-December-11-2026/paper.pdf)
- [The conjectures of Leopoldt and Gross–Kuz’min](preprints/The-conjectures-of-Leopoldt-and-Gross-Kuzmin-December-11-2026/paper.pdf)
- [The p-adic Schanuel conjecture](preprints/The-p-adic-Schanuel-conjecture-December-11-2026/paper.pdf)

*Diophantine problems* ([family 383](CONTENTS.md#family-383)). Three manuscripts give an explicit bound for integer triples in the abc conjecture, an effective form of Vojta’s truncated height inequality for points of bounded degree with applications to strong Bombieri–Lang, and effective results on Zilber–Pink for mixed Shimura varieties.

- [The abc conjecture](preprints/The-abc-conjecture-December-11-2026/paper.pdf)
- [Vojta’s conjecture and strong Bombieri–Lang](preprints/Vojtas-conjecture-and-strong-Bombieri-Lang-December-11-2026/paper.pdf)
- [Effective Zilber–Pink for mixed Shimura varieties](preprints/Effective-Zilber-Pink-for-mixed-Shimura-varieties-December-11-2026/paper.pdf)

*[The extended Riemann hypothesis for Dedekind zeta functions](preprints/The-extended-Riemann-hypothesis-for-Dedekind-zeta-functions-December-11-2026/paper.pdf)* ([family 384](CONTENTS.md#family-384)). For every number field, the nontrivial zeros of its Dedekind zeta function lie on the critical line. The case of the rational numbers gives the Riemann hypothesis.

N.B. on December 7, 2026, Levent Alpöge [announced](https://x.com/__alpoge__/status/2130080183470411888) that he and a colleague had used Claude to obtain results on several of the problems treated here ([family 383](CONTENTS.md#family-383) and [family 384](CONTENTS.md#family-384)) by sharing their [formal problem statements in Lean](https://alpo.ge/statements_only.tar.gz). We wanted to share our own approach, especially the remarkable connection it reveals between number theory and the [Euclidean geometry of tensors](preprints/Euclidean-geometry-in-the-asymptotic-spectrum-of-tensors-November-24-2026).

## December 4, 2026

## CONTENTS.md, family 382

<a name="family-382"></a>**382. Arithmetic tensor geometry, periods and transcendence.** Proves Schanuel’s conjecture over ℂ and its <i>p</i>-adic analogue for every prime. In particular, <i>e</i> and π are algebraically independent. The complex case also implies the four exponentials conjecture. The first-order theory of the real exponential field is decidable, answering Tarski’s question. The numbers π, ζ(3), ζ(5), … are algebraically independent, and Zagier’s dimension formula holds for multiple zeta values. The Mumford–Tate conjecture holds for abelian varieties and 1-motives over finitely generated subfields of ℂ. The conjectures of Leopoldt and Gross–Kuz’min hold for every number field and every prime. ([Lean](lean/docs/382.md))


&emsp;[Arithmetic tensor geometry](preprints/Arithmetic-tensor-geometry-December-11-2026/paper.pdf)

We study how accurately an algebraic tensor can reproduce shared indices at one embedding of a number field when it admits simple approximations at other places. Place the tensor factors at points of a plane. The cost of a shared index is half the perimeter of the convex hull of its points times the binary logarithm of the number of possible values. A wire shares an index between two points. In this case the half-perimeter is their distance. Costs add under tensor product. Let <i>Y</i> be a product of shared indices of total cost <i>w</i>. Approximate <i>Y</i><sup>⊗<i>n</i></sup> by a dyadic tensor that is a sum of subexponentially many images of wire products under linear maps acting separately at each point. Allow two errors, one tending to zero in relative Euclidean norm and one with entries divisible by 2<sup><i>q</i></sup> for an integer <i>q</i> ≥ 1. If the dyadic tensor has <i>o</i>(<i>q</i>) binary fractional places, some wire product costs at least <i>nw</i> − <i>o</i>(<i>n</i>). Thus sharing <i>n</i> bits among the vertices of a unit equilateral triangle requires at least 3<i>n</i>/2 − <i>o</i>(<i>n</i>) bits of wire capacity in some summand. We apply the bound to limit the accuracy of simultaneous approximations at archimedean places and at places above a fixed prime.


&emsp;[Adelic comparison for tensors and Hodge filtrations](preprints/Adelic-comparison-for-tensors-and-Hodge-filtrations-December-11-2026/paper.pdf)

We extend the product formula to a comparison of tensor measurements that are additive under tensor product. We place the factors of a tensor over a totally imaginary number field at points of a plane. For a nonzero matrix placed at two points a unit distance apart, the global measurement is the logarithm of its rank. For each λ &gt; 0 we construct a distribution of local measurements at each place. For a nonzero tensor the local value is at most the global value plus λ times the logarithm of the local coefficient norm. The weighted sum of the expected gaps in these bounds is at most λ times the logarithmic height of the tensor. We compare Hodge filtrations of polarized integral variations of weight zero on punctured lines. Fix two sets of embeddings and a bounded list of admissible tests. Under the hypotheses of Section H1, including a height bound, we choose one embedding from each set at each scale. The same pair works for every test in the list. For each test, the normalized squared displacements of the encoded filtration at the two embeddings have the same limit along a fixed nonprincipal ultrafilter.


&emsp;[Monodromy and algebraic relations among periods](preprints/Monodromy-and-algebraic-relations-among-periods-December-11-2026/paper.pdf)

We study polynomial relations over the algebraic numbers among periods of smooth quasi-projective varieties over number fields, including periods relative to smooth divisors. We allow systems built from their cohomology and Tate lines by sums, tensor products and subquotients with compatible Betti, de Rham and 2-adic maps. We prove that the connected 2-adic algebraic monodromy group is defined over the rationals in Betti coordinates and that every such relation holds on the entire orbit of the period matrix under this group. The dimension of the group therefore gives a lower bound for the transcendence degree of the period matrix. For an elliptic curve over a number field with no geometric complex multiplication, the two periods and two quasiperiods are algebraically independent. In families we bound the mean order of vanishing of functions by studying the arithmetic translates of a single evaluation. We compare a finite list of filtrations simultaneously using the same embeddings.


&emsp;[Schanuel’s conjecture](preprints/Schanuels-conjecture-December-11-2026/paper.pdf)

We prove Schanuel’s conjecture. If <i>m</i> complex numbers are linearly independent over the rationals, then among these numbers and their exponentials at least <i>m</i> are algebraically independent over ℚ. In particular, <i>e</i>, π, log π, <i>e</i><sup>π</sup>, π<sup><i>e</i></sup> are jointly algebraically independent. We also prove the four exponentials conjecture and its strong form. By a theorem of Macintyre and Wilkie, Schanuel’s conjecture implies that the first-order theory of the real exponential field is decidable. The proof treats <i>z</i> as an integral of <i>du</i>/<i>u</i> along a path from 1 to <i>e</i><sup><i>z</i></sup> and uses arithmetic estimates for periods.


&emsp;[The Mumford–Tate conjecture for abelian varieties](preprints/The-Mumford-Tate-conjecture-for-abelian-varieties-December-11-2026/paper.pdf)

We prove the Mumford–Tate conjecture for abelian varieties over number fields at every prime. For such an abelian variety <i>A</i>, the full period matrix of <i>H</i><sup>1</sup>(<i>A</i>) has transcendence degree over the algebraic numbers equal to the dimension of the Mumford–Tate group of <i>A</i>. By specialization and Jossen’s reduction to the abelian case we obtain the conjecture for 1-motives over finitely generated subfields of ℂ.


&emsp;[Algebraic independence of odd zeta values](preprints/Algebraic-independence-of-odd-zeta-values-December-11-2026/paper.pdf)

We prove that π, ζ(3), ζ(5), … are algebraically independent over the algebraic numbers. We also prove that the multiple zeta values indexed by words in 2 and 3, including the empty word, form a basis for the algebra of multiple zeta values over either ℚ or the algebraic numbers. In particular, its dimension in weight <i>w</i> is the coefficient of <i>t</i><sup><i>w</i></sup> in 1/(1 − <i>t</i><sup>2</sup> − <i>t</i><sup>3</sup>), as Zagier conjectured over ℚ.


&emsp;[The conjectures of Leopoldt and Gross–Kuz’min](preprints/The-conjectures-of-Leopoldt-and-Gross-Kuzmin-December-11-2026/paper.pdf)

Fix a prime <i>p</i> and normalize the <i>p</i>-adic logarithm by log<sub><i>p</i></sub> <i>p</i> = 0. Let <i>L</i><sub>1</sub>, …, <i>L</i><sub><i>s</i></sub> be <i>p</i>-adic logarithms of nonzero algebraic numbers. We prove that if the <i>L</i><sub><i>i</i></sub> are linearly independent over ℚ, then they are algebraically independent over the algebraic numbers. For an arbitrary list, the rational linear relations among the <i>L</i><sub><i>i</i></sub> generate the ideal of polynomial relations over the algebraic numbers. We deduce the regulator rank formulas conjectured by Leopoldt and Gross–Kuz’min for every number field and every prime. For totally odd Artin representations over totally real fields, we also prove Gross’s formulas for the order of vanishing and the leading term at zero of the associated <i>p</i>-adic <i>L</i>-functions. We prove the <i>p</i>-adic four exponentials conjecture on the disc of convergence of the exponential.


&emsp;[The p-adic Schanuel conjecture](preprints/The-p-adic-Schanuel-conjecture-December-11-2026/paper.pdf)

We prove the full <i>p</i>-adic Schanuel conjecture for every prime <i>p</i>. Let <i>z</i><sub>1</sub>, …, <i>z</i><sub><i>n</i></sub> lie in the open disk of convergence of the <i>p</i>-adic exponential in ℂ<sub><i>p</i></sub>. If the <i>z</i><sub><i>i</i></sub> are linearly independent over ℚ, at least <i>n</i> of the 2<i>n</i> numbers <i>z</i><sub><i>i</i></sub>, exp<sub><i>p</i></sub>(<i>z</i><sub><i>i</i></sub>) are algebraically independent over ℚ. For arbitrary <i>z</i><sub><i>i</i></sub> in the disk, the transcendence degree is the sum of two dimensions. One is the dimension of the rational span of the <i>z</i><sub><i>i</i></sub>. The other is the local dimension of the intersection of the exponential graph with the algebraic locus of the point over the algebraic numbers. On a fixed variety of dimension <i>D</i> over the algebraic numbers, only finitely many graph points have arguments spanning a rational vector space of dimension <i>D</i>.


<a name="family-383"></a>**383. Diophantine problems.** Proves the <i>abc</i> conjecture over every number field and an effective form of Vojta’s truncated height conjecture. For coprime positive integers with <i>a</i> + <i>b</i> = <i>c</i>, the least constant <i>K</i><sub>ε</sub> in <i>c</i> ≤ <i>K</i><sub>ε</sub> rad(<i>abc</i>)<sup>1+ε</sup> is computable for rational ε &gt; 0. The papers also prove Lang’s geometric conjecture and strong Bombieri–Lang over finitely generated fields of characteristic zero. On smooth projective curves of genus at least two, the number of rational points is bounded in terms of the genus and the number field alone. A third paper proves effective Zilber–Pink for complex mixed Shimura varieties. ([Lean](lean/docs/383.md))
