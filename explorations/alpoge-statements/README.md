# Alpöge Lean statements bundle (exploration)

> ## ⚠️ Licensing: these files are NOT under this repository's MIT license
> The 41 Lean files in [`statements/`](statements/) were written by **Levent Alpöge** ([@__alpoge__](https://x.com/__alpoge__)).
> **No license of any kind was granted** (the bundle has no LICENSE file and no SPDX/copyright headers), so all rights remain with the author.
> They are included here, unmodified apart from a comment header, **only for exploration/reference**, and are **explicitly excluded from this repo's MIT license**.
> Do not copy, redistribute, or build on them elsewhere without the author's permission. If the author objects, they will be removed.
> Everything *else* in this folder (README, INDEX, TRIAGE, notes, scripts, and the work in the subfolders below) is Math-To-Manim's own and is MIT like the rest of the repo.

## Status: UNVERIFIED targets, not theorems
- Every file is a **statement only**: it defines `Statement : Prop` and ends with `theorem statement : Statement := sorry`. There are **no proofs** in the bundle.
- The author says **some of the bundle is still garbage**. Treat each file as an unverified formalization target.
- "It elaborates in Lean" only means the statement type-checks; it says nothing about whether the formal statement is the intended mathematics, or true.

## Provenance
| | |
|---|---|
| Author | Levent Alpöge (@__alpoge__) |
| Announcement | https://x.com/__alpoge__/status/2130080183470411888 (posted 2026-12-07). Per the post, he and a colleague, using Claude heavily, obtained results including abc over number fields, effective Roth/Subspace, effective Mordell/Shafarevich, Vojta/Bombieri–Lang, effective Zilber–Pink, and a new proof of ERH/Artin/Dedekind. These are the author's claims; nothing here verifies them. |
| Tarball | https://alpo.ge/statements_only.tar.gz (https only; plain http returns 500) |
| Retrieved | 2026-12-07 |
| Tarball sha256 | `8320c39d8c43ba74d4ba5d3b2e3bb87a6340764d1c2e5d923d3f99f848636796` (69,913 bytes) |
| Files | 41 `.lean` files, 314,896 bytes, all `import Mathlib` (one, `ArtinHolomorphy.lean`, uses the `module` system with `public import`s) |

## What was changed in the files
Each file in `statements/` has a 6-line Lean block comment prepended (source, links, retrieval date, unlicensed notice, "statement only / unverified", the file's original sha256). **The body is byte-identical to the original.** The header is a plain `/- -/` comment, so elaboration is unaffected (checked, see below). `./fetch.sh` re-downloads the tarball, checks its sha256, and confirms every committed file equals the upstream file after stripping the header.

## Contents
| Path | What |
|---|---|
| `statements/` | the 41 headered Lean files (Alpöge's, unlicensed) |
| `SHA256SUMS.original` | sha256 of each *original* (pre-header) file, `sha256sum -c`-compatible against the upstream tarball contents |
| `fetch.sh` | optional re-verification against upstream |
| `ELABORATION.md`, `elaboration-results.tsv` | Lean elaboration check of all 41 headered files |
| `INDEX.md` | per-file index, family grouping, elaboration status, one-line plain-words summary |
| `TRIAGE.md` | per-file triage (known theorem / open conjecture / mis-stated or vacuous / provable now) and tractability ranking |
| `NOTES.md` | exploration notes: shared definitions, suspicious formalizations, film candidates |
| `formal/abc-companion/` | *(separate worker, may land on this branch)* formal companion work on the abc statements |
| `mason-stothers/` | *(separate worker, may land on this branch)* Mason–Stothers (function-field abc) work |

## Elaboration check (summary)
All 41 headered files elaborate with Lean `v4.37.0-rc2` against Mathlib `master` @ `9f5e3ee2890d150b4b0cd169c90365256c03287b` using the prebuilt Mathlib cache. Each reports only the expected `declaration uses sorry` warning (`PolynomialValues.lean` additionally has a harmless `dupNamespace` lint warning). Details in [ELABORATION.md](ELABORATION.md).

## Reproduce
```bash
# 1. verify provenance
./fetch.sh

# 2. elaborate (needs elan; uses prebuilt Mathlib cache, do not build Mathlib from source)
mkdir ../../alpoge-lean && cd ../../alpoge-lean   # any scratch dir outside the repo
printf 'name = "alpoge"\ndefaultTargets = []\n\n[[require]]\nname = "mathlib"\nscope = "leanprover-community"\nrev = "9f5e3ee2890d150b4b0cd169c90365256c03287b"\n' > lakefile.toml
echo 'leanprover/lean4:v4.37.0-rc2' > lean-toolchain
lake update && lake exe cache get
lake env lean /path/to/Math-To-Manim/explorations/alpoge-statements/statements/ExtendedRiemannHypothesis.lean
```

## Per-file original sha256 (pre-header)
| File | Bytes | sha256 of original |
|---|---|---|
| `AbcInequalityFields.lean` | 2266 | `6a7762e74cba930f011831e75bb0176ffcc625e4c64b9029047aaa6ad92db4c9` |
| `AbcInequalityRationals.lean` | 926 | `3272d992967acfe7799c9d401e6b77ae1fe6ff5dc43827cfd61ddfb9d7e8f1af` |
| `AbcInequalityRelative.lean` | 2624 | `1f5db0c4b60c98dcf3234e2df9cbca36893712fb734c7824cb16da05e023b185` |
| `ArtinHolomorphy.lean` | 2507 | `0f3662f92a496ac5a3160d0ab792dd4fe074c522c1ee615af0efd84c99349e84` |
| `BogomolovMiyaokaYau.lean` | 15849 | `260297afd961e25a20b88d8ee1854883ba8a14603b644ff5f20339c8d7ba1f70` |
| `BombieriLangConjecture.lean` | 9752 | `9ce019f156c1238c39ead5dfc1f3d694288314fb43ce786f49dcdb7d1b4f16be` |
| `BombieriLangHeights.lean` | 19290 | `4d776d2ffe2acb5f7814491a84ed637f51b184c8d282365ca35504c0d821d61d` |
| `BombieriLangHypersurface.lean` | 8910 | `656d1e474e1d75ad4d2750290beeb145f9e67e87819948add4e20e280a4d5e2b` |
| `ClassGroupsAndFields.lean` | 5171 | `f9639ab93cd0eabaa42d1cdc0296d9b809e9c266a888864785048431947370af` |
| `DedekindConjecture.lean` | 848 | `80db17aecf9496427e1672ecf6c01e87902702bce0fa041bde4010b33d59dfd4` |
| `EffectiveFaltings.lean` | 5371 | `ae802dc4960fcbc48abc505a0fdb9defbc25b37186034dfa04fb6fdc0ddf3d5e` |
| `EffectiveFaltingsCosets.lean` | 21168 | `51fd4eed0ad55569f90d76bbef394f6541ec0a6194cb39dc4c743f999685a3cb` |
| `EffectiveMordell.lean` | 4884 | `ce2d991133cb7bb241af7d03752acc94153e3a9bbf44dcb7d242ba00b6bf226a` |
| `EffectiveMordellSharp.lean` | 5485 | `4f9466274fd650396006e1d18a877d755c09e73ea7d721bc511311e0a1590566` |
| `EffectiveRidout.lean` | 1483 | `ce500f6345c95ab8eecc511ab8f7e1187b9ef841be0f943d21fb9b71f4e27a2d` |
| `EffectiveRoth.lean` | 951 | `c7f5da17aac794d893f722db38bf2534de79d57581eecdd2e53d6f3cf576f548` |
| `EffectiveShafarevich.lean` | 3507 | `6db94726324e3b09d3a19411c5a3735c53e7ee6b5bfbd566e4d5012b16be32dd` |
| `EffectiveSubspace.lean` | 2929 | `6d271723b79148490511871b0ed17a80e140cb0d3eb852500be2bca2546fc6a7` |
| `ErdosSzemeredi.lean` | 2022 | `2d5088decf56c641885be63a178bd882cf7690d654696a39921437ce50d12384` |
| `ExtendedRiemannHypothesis.lean` | 452 | `babfb014ca22748a77c0146d93eb6f8bcc41b66f978052f0078a31bb8d8c477f` |
| `FourTermEquation.lean` | 1347 | `d3f2dd28ba65e089b505f5f7b7d706464e4b41dcfa8828cb2b170cd33820ca2e` |
| `FueterPolyaConjecture.lean` | 10254 | `6263827cc42b657f75d30de92c543551b585b21736f2eed80823429467f42a92` |
| `FueterPolyaExplicit.lean` | 548 | `86a32ddbafe5c734f6c135d3c512ee8f8b90f5101b6bbc52ee867118e7df6849` |
| `HeightConjecture.lean` | 14124 | `0ae41a03687473843492c08245cd240257787bbc67f46e0eead8e643570f56a1` |
| `LangSilvermanConjecture.lean` | 16864 | `2a090093480305844551f3e1e4eaef0bc8774b6fcbaf63c3359d900ed2c4abf1` |
| `MordellPlaneCurves.lean` | 2276 | `c13055d5ae5ec9e3734edc6b80d12c4aab876976b381642a136bb65ffc3b9b47` |
| `PolynomialValues.lean` | 2163 | `d354dfbd3fbecd32f074da5291bb9b642f463c50a55f3ad24ce0c7504d61107a` |
| `SerreUniformityQuestion.lean` | 4877 | `3b3654d52d7d8096451c355c56aec2aa982cf050ce5f8dd8384aad0d6473f8cc` |
| `ShafarevichVarieties.lean` | 10646 | `a753bc1bb1db405210164e92c3853bb2bdc9b36cba8c22ea7befaa2a34f4ca43` |
| `SharpMordellConjecture.lean` | 38340 | `2b81a4347503fd0e9083b6356b85c414acc34b54995a08212b87ced7f29d9283` |
| `SkolemPositivity.lean` | 9236 | `f161819761171e2896a388ac30e9165dc46c8e72fcbc70c5ffc856c143c32fe7` |
| `SkolemProblem.lean` | 5713 | `5f819c7d08826e7ef3391ecaaf0547d56b1f05c4b093e170213f497bba86a19b` |
| `SzpiroConjecture.lean` | 7103 | `5b263260bd27c4c5df723b5ad31f7bdfaf741e150e8454b59d168a8b76e0c77d` |
| `SzpiroConjectureSharp.lean` | 9400 | `b70a5b2689a0cc40611d3385f46158032b4e5c8c126905b7c6dcf4f3c2863bd9` |
| `TorsionConjecture.lean` | 2824 | `0fe297372b47e1874fa39ea69fc89ba00b86e05dd263e9aecac934272276f353` |
| `UniformBombieriLang.lean` | 3785 | `67d4daeeba9253703487c9841615dcdecb04a47f4baf911fb9728593e371ede4` |
| `UniformMordellCount.lean` | 2343 | `9bc7b753e1190f9dcc3cfccf39de4b6b8d20393c76bd3db34edeb5b2646d1166` |
| `UniformMordellCountSharp.lean` | 3685 | `1db181196e4639ca695b149fec110603ae04a3df9f9116caba7b37e355166a19` |
| `VojtaConjecture.lean` | 14333 | `85338fc1fa5666d25dfffaa21159c13a87d9a3db852a3f4a45e1ea6f7d69fcfd` |
| `ZilberPinkConjecture.lean` | 16798 | `5f195ecbe9696f46b7e5f3d3a29296116d61c6ecaa4e0591ff724a464e274749` |
| `ZilberPinkHeights.lean` | 21842 | `0afd981ec05554a46e72ee968bbe6fb37c12c1820c3668d79bf3634ffbb1bf66` |