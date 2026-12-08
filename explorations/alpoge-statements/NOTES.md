# NOTES — exploration notes

## What is interesting
- The bundle is a single, coherent programme: explicit (tower/Ackermann-type) constants for abc over number fields, with Roth/Ridout/Subspace, Mordell/Faltings/Shafarevich, Szpiro, Vojta/Bombieri–Lang, Zilber–Pink and several classical corollaries (Skolem, Fueter–Pólya, sum-product, class group torsion, uniformity) stated as `Statement : Prop` with `sorry`.
- Almost everything is `Prop`-level data: bounds are named explicitly (`ack k n`, `tower h x`, `jump`), so the files double as a dependency map of which explicit constant feeds which corollary (e.g. `Arithmetic.Roth.Subspace` kappa-chain in FueterPolyaConjecture).
- Heights are built on Mathlib's new `Height` API (`logHeight₁`, `logHeight`): relative heights, normalised by `finrank ℚ F` where absolute heights are meant.

## Shared custom definitions across files (copy-pasted, not imported)
- `AbcStatement.tower` (8 files define it: AbcInequalityFields, AbcInequalityRationals, ClassGroupsAndFields, ErdosSzemeredi, SkolemProblem, SzpiroConjecture, SzpiroConjectureSharp, VojtaConjecture; ZilberPinkHeights has its own `iteratedTower`/`towerBound`).
- `absoluteLogHeight x := logHeight₁ x / finrank ℚ F` (8 files); `logarithmicRadical` (AbcInequalityFields, AbcInequalityRelative).
- `SmoothCurve` structure (Scheme + smooth proper geometrically integral morphism) + `genus` via H⁰(Ω) (6 files: BogomolovMiyaokaYau, EffectiveMordell, EffectiveShafarevich, SharpMordellConjecture, UniformMordellCount, UniformMordellCountSharp).
- `AbelianVariety` (group object in Over Spec K, proper, geometrically integral) (5 files: EffectiveFaltings, EffectiveFaltingsCosets, HeightConjecture, LangSilvermanConjecture, TorsionConjecture).
- Kodaira symbols/Tate-form conductor (SzpiroConjecture, SzpiroConjectureSharp); `Place`/`Genus`/`HasLargeHeight` (MordellPlaneCurves, EffectiveMordell, EffectiveMordellSharp); `Datum`/`LieLattice` (ZilberPinkConjecture, ZilberPinkHeights); `jump` iterate (UniformMordellCount, EffectiveFaltingsCosets, SharpMordellConjecture); `Arithmetic.Roth.Subspace` namespace (opened 29 times across files as a grab-bag namespace, even for non-Roth content such as Skolem).
- Because of the copy-paste, results from one file cannot be reused in another without a refactor into a shared library; duplicates are in different namespaces, so they don't clash.

## Statements that look trivially true or false as formalized
- None found. Special note: Mathlib's `dedekindZeta` is the Dirichlet series with junk value 0 for Re s ≤ 1 (documented TODO); ERH/Dedekind/Artin statements avoid the trap by quantifying an entire extension.
- `DedekindConjecture.Compositum` is trivial when K ⊆ M (quotient = 1); `PolynomialValues.DegreeTwo` is vacuous iff no polynomial bijection ℤ²→ℕ exists (which is what NoIntPairing/NotOntoNat assert).
- Unused defs: `EffectiveMordell.HasModel`/`JointStatement`. Odd: `PolynomialValues.SectorPacking.SectorPacking` triggers a `dupNamespace` linter warning (only lint in the bundle).

## Makes good Math-To-Manim films later (no rendering done)
1. `FueterPolyaConjecture` — the Cantor pairing polynomial walking ℕ² onto ℕ along diagonals, then trying (and failing) other polynomials.
2. `PolynomialValues` — packing polynomials on sectors: lattice points of a wedge enumerated by a quadratic, why the slope must be rational.
3. `ErdosSzemeredi` — sets A+A vs A·A: arithmetic progressions explode multiplicatively, geometric progressions additively; both can't be small.
4. `AbcInequalityRationals` — a+b=c with its radical: why squarefull coincidences (2^n+1=3^m type) are rare; rad-vs-c scatter.
5. `SkolemProblem` — zeros of a linear recurrence as finite set ∪ arithmetic progressions (Skolem–Mahler–Lech), spirals of complex roots.
(Also: `ExtendedRiemannHypothesis` zero-line picture for ζ_F.)

## Next steps (suggested, not done)
- Formalize the Lean-now fragments listed in TRIAGE.md; run `#print axioms`/`#check` sanity lemmas on tiny instances (e.g. abc for small a,b,c by `decide`/`norm_num`) to catch encoding bugs.
- Ask the author which files are the "garbage" ones.
- Coordinate with `formal/abc-companion/` and `mason-stothers/` (other workers).
