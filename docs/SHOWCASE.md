# Math-To-Manim Full Film Archive & Legacy Pipelines

> Back to the [main README](../README.md) · [Playable Gallery](index.html)

## Two Worlds, the Same Numbers

[Watch the film · 3 min 54 s](https://github.com/HarleyCoops/Math-To-Manim/releases/download/reciprocity-two-worlds-film-2026-12-29/reciprocity-two-worlds-720p.mp4) · [1080p30 master](https://github.com/HarleyCoops/Math-To-Manim/releases/download/reciprocity-two-worlds-film-2026-12-29/reciprocity-two-worlds-1080p30.mp4) · [Run record, status and known defects](showcase/reciprocity-two-worlds/)

A cubic equation and a wave carry the same number at every prime except 23. The first of three films about the anonymous Lean library `gln`, whose claims are not settled.

## The Smallest Shadow

[Watch the film · 3 min 30 s](showcase/assets/the-smallest-shadow.mp4) · [1080p60 master](https://github.com/HarleyCoops/Math-To-Manim/releases/download/the-smallest-shadow-film-2026-12-27/the-smallest-shadow-1080p60.mp4) · [Chapters and production record](showcase/the-smallest-shadow/)

Follow one ray through a regular tetrahedron. The two faces it crosses project onto the same spot, giving a way to measure the shadow from any direction.

## What the Zeros Leave Behind

[Watch the film](showcase/assets/what-the-zeros-leave-behind.mp4) · [1080p60 master](https://github.com/HarleyCoops/Math-To-Manim/releases/download/what-the-zeros-leave-behind-film-2026-12-27/what-the-zeros-leave-behind-1080p60.mp4) · [Astra production record](showcase/what-the-zeros-leave-behind/)

A sequel to [The Rank Is Hidden in the Point Counts](showcase/rank-hidden-in-point-counts/). The earlier film asks how many powers vanish. This one asks what determines the first surviving coefficient in the conductor-389 example.

## The Sixth Expert

[Watch the film · 3 min 37.2 s](showcase/assets/the-sixth-expert.mp4) · [Production notes and checked scene](showcase/the-sixth-expert/) · [Experiment](https://github.com/HarleyCoops/Substrate/tree/main/08-intellect4-pi5/pi/results/2026-12-25-router-boundaries)

An INTELLECT-4 router chooses six experts out of 256. Follow a real eighth-ranked challenger to a sixth-place tie, then check the explanation against all 4,920 decisions on the shared prefix.

## Featured: One Voice on the Cube (film of the symmetric q-stability proof that was checked in Lean 4)

[![Eight scenes from the film, 42 seconds: a cube with a vote of +1 or −1 on each corner and the noise that spreads one corner to all the others; the score S_q as a curve that changes from a cap to a bowl as q grows; a 3D surface over q and ρ for the gap between majority and a dictator, with a flat seam at q = 1; the box of the q = 9 proof cut into 37 slabs; a wall of tiles for the 276,778 leaves of the cover; the 13 Lean statements with the certificates behind them; the credit card](showcase/assets/one-voice-on-the-cube.gif)](https://github.com/HarleyCoops/Math-To-Manim/releases/download/one-voice-on-the-cube-film-2026-12-09/one-voice-on-the-cube-720p.mp4)

> **[Watch the film (720p, 3 min 54 s)](https://github.com/HarleyCoops/Math-To-Manim/releases/download/one-voice-on-the-cube-film-2026-12-09/one-voice-on-the-cube-720p.mp4)** · **[1080p30 master](https://github.com/HarleyCoops/Math-To-Manim/releases/download/one-voice-on-the-cube-film-2026-12-09/one-voice-on-the-cube-1080p30.mp4)** · [Manim source](../examples/mythos/one_voice_on_the_cube.py) · [showcase: plan, prompt and run record](showcase/one-voice-on-the-cube/) · [production prompt](../papers/symmetric-q-stability/prompt_mythos.txt) · [the Lean repository](https://github.com/google-research/symmetric-q-stability-lean)

Take the corners of a cube in $n$ dimensions, $\{-1, 1\}^n$. A function $f$ gives each corner a vote between $-1$ and $1$. The function is *balanced* if the votes add up to zero.
Now add noise. For a corner $x$, make a noisy copy: each coordinate stays the same with probability $\frac{1+\rho}{2}$ and flips with probability $\frac{1-\rho}{2}$. The noise operator $T_\rho$ replaces the vote at $x$ by the average vote over its noisy copies. For $\rho = 1$ nothing changes. For $\rho = 0$ each vote becomes the average, which is zero.

Which balanced function keeps the most of itself? The simplest candidate is a *dictator*: the vote is one coordinate, $f = \pm x_i$. Noise only makes it smaller: $T_\rho x_i = \rho\, x_i$.
The score for "keeps itself" is a family with one dial, the exponent $q$:

$$S_q(t) = \left(\frac{1+t}{2}\right)^{q} + \left(\frac{1-t}{2}\right)^{q}$$

The symmetric $q$-stability conjecture of Lei Yu says that the dictator is extremal for this score. A. Javanmard, V. Mirrokni and D. P. Woodruff prove it for every $q$ from $\frac{1}{2}$ to $9$. For every $n$, every balanced $f$ with values in $[-1, 1]$ and every $\rho$ in $[-1, 1]$:

$$\mathbb{E}\big[S_q(T_\rho f)\big] \;\ge\; S_q(|\rho|) \quad \text{for } q \in [\tfrac{1}{2}, 1], \qquad\qquad \mathbb{E}\big[S_q(T_\rho f)\big] \;\le\; S_q(|\rho|) \quad \text{for } q \in [1, 9]$$

- The right side is the score of a dictator. The inequality turns over at $q = 1$, where the score is $1$ for each function.
- For $0 < |\rho| < 1$ and $q \ne 1$, equality holds only for a dictator.
- The limit $q \to 1$ is the balanced Courtade–Kumar inequality for the binary entropy.
- One example that the film computes: majority on 3 bits at $\rho = \frac{3}{5}$ has the values $\pm 0.792$ at 2 corners and $\pm 0.408$ at 6 corners after the noise. A dictator has $\pm 0.6$ at each corner.

The proof is large, and the statement is small. The repository reports 656,221 `.lean` files, 1,781,952,636 lines and 169.7 GiB of sources, most of them numerical certificates made by machine, and 235,382,276 kernel constants in 30 separately checked parts. A person must read only two specification files, 212 and 249 lines long. The film goes from the cube to the score, opens the dial $q$ as a 3D surface, shows how the endpoint $q = 9$ is cut into 37 slabs, and ends on that short page.

**The proof is machine-checked in Lean 4, as the authors report. We did not rebuild it.** The repository says: no `sorry`, only the three standard axioms of Lean, and 30 gate runs that passed. A rebuild needs the 169.7 GiB source tree and more than 100 GiB of memory. The film says this on screen two times, and its end card reads "This film shows the statement, one computed example and the shape of the proof. It proves nothing and did not re-check the Lean code."

**Credit and citations.**

- **The theorem, the proof and the Lean formalization** are by **Adel Javanmard, Vahab Mirrokni and David P. Woodruff**: *A Proof of the Symmetric q-Stability Conjecture for Boolean Functions on [1/2, 9]*, [arXiv:2612.11578](https://arxiv.org/abs/2612.11578).
- **The Lean repository** is [google-research/symmetric-q-stability-lean](https://github.com/google-research/symmetric-q-stability-lean), version 1.0.0, dated 9 December 2026, Apache-2.0, Copyright 2026 Google LLC. We read the copy [HarleyCoops/symmetric-q-stability-lean](https://github.com/HarleyCoops/symmetric-q-stability-lean) at commit `d891d0d`. Each statement, name and number in the film comes from its `README.md`, its `REVIEW_GUIDE.md` and the file `YuQ9/Spec.lean`.
- **The conjecture** is by Lei Yu (Conjecture 1.4, *Ann. Appl. Probab.* 36 (2026), no. 6, 4842–4880, as cited in `YuQ9/Spec.lean`). **The inequality at $q \to 1$** is the balanced case of the conjecture of T. A. Courtade and G. R. Kumar (2014). The noise operator has the names of A. Bonami and W. Beckner.
- [`prompt_mythos.txt`](../papers/symmetric-q-stability/prompt_mythos.txt) contains text copied from that repository. That text is under the Apache License 2.0.
- We could not open the arXiv page when we made the film. The film uses the text of the repository only.
- This film is not made or approved by the authors or by Google. If the paper or the repository says something different from what is written here, they are correct and this section is wrong.

![Contact sheet: twelve frames of the film. The cube with the balance rule; the noise kernel on the cube; a dictator inside a sphere; a dictator beside majority after noise; the curve of S_q at q = 9; the plain average E over the corners; the surface over q and ρ; the surface with the equality case; the 37 slabs; the tile wall of the cover; the Lean statements with the certificates; the credit card](showcase/assets/one-voice-on-the-cube-contact-sheet.jpg)

<details>
<summary><b>How the film was made, the seven acts, how to run it, and the known defects</b></summary>

### How the film was made

The film is the first feature made with the Mythos chain in its act-by-act form on Claude Fable 5.2 (`math-to-manim-mythos`, [docs/MYTHOS_PIPELINE.md](MYTHOS_PIPELINE.md)). One prompt went in: the request, the facts about the source, and text copied from the repository. No person wrote or changed scene code.

| step | what | time |
|---|---|---|
| six planning stages | intent, cartographer, curriculum, math director, cinematographer, scene composer; about 300 KB of plan | 27.5 min |
| seven act coders | one agent session for each act, three at a time; each writes its act, renders a 480p draft, looks at the frames and corrects the act | 39 min |
| render and join | each act alone at 1080p30, three at a time, then one ffmpeg join | 11 min |

- Run `20261209-224905`, 9 December 2026, 78 minutes from the prompt to the film.
- Each act passed on the first attempt of its coder. There is no fallback act. The seven act coders ran on `claude-fable-5-2`. The manifest does not record the model of each planning stage; the chain starts each stage on `claude-fable-5-2` and has fallback models.
- The run used the branch of pull request #121 (`fix/mythos-quota-stop`), so that a usage limit stops the run and does not make fallback acts.

### The seven acts

| act | title | seconds |
|---|---|---|
| 1 | Which function survives noise best? | 34 |
| 2 | One function listens to a single coordinate. | 28 |
| 3 | A score for what survives, with a dial called q. | 28 |
| 4 | One family of tests. The inequality flips in the middle. | 24 |
| 5 | Inside one small letter there is a landscape. | 45 |
| 6 | The last endpoint is cut into 37 slabs. | 40 |
| 7 | What you must trust is one short page. | 37 |

### Run it yourself

```bash
# Preflight: Claude CLI login, Manim, TeX, ffmpeg
math-to-manim-mythos doctor --ping

# The same prompt, a new film (1080p, 30 fps; budget 240 s and 8 acts)
math-to-manim-mythos run --brief-file papers/symmetric-q-stability/prompt_mythos.txt --render -q h --fps 30

# Render the published scene again, without a model
manim -qh --fps 30 examples/mythos/one_voice_on_the_cube.py OneVoiceOnTheCubeJourney
```

A new run writes a new film: the plan and the acts are not the same each time.

### Known defects

The film is published as it came out of the run. A person examined frames of each act after the run and found these defects:

- When a caption changes, the new caption fades in at the same position while the old one fades out. For about half a second the two are on top of each other (for example at 0:56, 1:40 and 2:57).
- 3:29: the caption is on top of the list of Lean statements.
- 2:57: two formula cards are on top of each other during a change.
- 1:49: the formula with ≤ is almost dark while the caption speaks about it.
- 0:27: the cube is empty when ρ is near 0. The mathematics is correct, but the frame is bare.
- 2:14: the caption is on top of the bright surface.
- The film has no sound.

</details>

---

## Featured: The abc Tower (film of the abc statement that Levent Alpöge posted in Lean)

[![Twelve scenes from the film, 41 seconds: 1 + 8 = 9 beats its radical 6; five abc hits as sparks whose height is their quality; the Lean file beside its LaTeX twin; the three lines that define tower; a blue x lifted by one block marked 2^x; three blocks stacked under x; the camera inside 2^2^2^90; the 28 digits of 2^90; the tower with the digit count 3.7 × 10^26; the known triples near the floor of a log-log-log scale; the word sorry in the last line of the file; the end card "Stated in Lean. Announced, not yet public."](showcase/assets/abc-tower-journey.gif)](https://github.com/HarleyCoops/Math-To-Manim/releases/download/abc-tower-journey-film-2026-12-08/abc-tower-journey-720p.mp4)

> **[Watch the film (720p, 11 min 54 s)](https://github.com/HarleyCoops/Math-To-Manim/releases/download/abc-tower-journey-film-2026-12-08/abc-tower-journey-720p.mp4)** · **[1080p60 master](https://github.com/HarleyCoops/Math-To-Manim/releases/download/abc-tower-journey-film-2026-12-08/abc-tower-journey-1080p60.mp4)** · **[Companion paper (PDF, 16 pages)](showcase/abc-tower-journey/paper.pdf)** · **[The Lean statement file (926 bytes)](../papers/abc-rationals/AbcInequalityRationals.lean)** · **[Manim source](../examples/mythos/abc_tower_journey.py)** · **[Stage artifacts and run record](showcase/abc-tower-journey/README.md)** · **[Production prompt](../papers/abc-rationals/prompt_mythos.txt)**

Take positive whole numbers with $a + b = c$ and no prime in common. The *radical* $\mathrm{rad}(abc)$ is the product of the different primes that divide $a$, $b$ and $c$: each prime one time, with the powers thrown away.
Usually the radical is larger than the sum: $4 + 5 = 9$ has radical $2 \cdot 3 \cdot 5 = 30$. Sometimes the sum is larger: $1 + 8 = 9$ has radical $2 \cdot 3 = 6$.
The abc conjecture of Masser and Oesterlé (1985) says that the sum cannot be much larger than the radical: for each $\varepsilon > 0$ there is a constant $K_\varepsilon$ with $c \le K_\varepsilon \cdot \mathrm{rad}(abc)^{1+\varepsilon}$. For forty years the conjecture said only that a constant exists.

On 7 December 2026 Levent Alpöge posted 41 Lean statement files. One of them, 926 bytes long, states abc over ℚ **with the constant written down**. For every natural number $n$:

$$a, b \ge 1,\quad \gcd(a,b) = 1,\quad a + b = c \quad\Longrightarrow\quad c \;\le\; 2^{2^{2^{\,12n+90}}} \cdot \mathrm{rad}(abc)^{\,1+\frac{1}{n+1}}$$

The constant is a tower of three twos with $12n + 90$ on top. For $n = 0$ it is $K_0 = 2^{2^{2^{90}}}$:

- $2^{90}$ has 28 digits. It is the last storey that you can write down.
- $2^{2^{90}}$ has about $3.7 \times 10^{26}$ digits.
- $K_0$ itself: the *count* of its digits is a number with about $3.7 \times 10^{26}$ digits.
- On a scale that takes $\log_2$ three times, $K_0$ sits at height 90. The record abc triple, $2 + 3^{10} \cdot 109 = 23^5$ (quality 1.63), sits at height 2.17.

This 12-minute film goes from the first triple to that tower in one continuous 3D world with 18 acts. It reads the Lean file line by line, builds the tower one storey at a time, and ends on the last word of the file. The run also wrote a 16-page companion paper. The paper proves the elementary facts that the film shows, and it lists what is not proved.

**The result is a claim. It is not confirmed.** The Lean file ends with `theorem statement : Statement := sorry`. In Lean, `sorry` marks a proof that is not there. The file gives the statement only. The proofs are announced and are not public. The film says so in its last three acts, and its end card reads "Stated in Lean. Announced, not yet public."

**Credit and citations.**

- **The statement and all of the mathematics** are by **Levent Alpöge** (Anthropic) and a colleague who is not named yet. Alpöge announced the results in a post on X ([@\_\_alpoge\_\_](https://x.com/__alpoge__)) on 7 December 2026 at 23:21 UTC. He wrote that the work was done with heavy use of Claude and that it will be out soon.
- **The Lean file** is from the archive `statements_only.tar.gz` on the author's site: <http://alpo.ge/statements_only.tar.gz>. It holds 41 Lean 4 files that use Mathlib. We keep one of them here, [`AbcInequalityRationals.lean`](../papers/abc-rationals/AbcInequalityRationals.lean), without changes, so that you can compare it with the film. The archive has no license file. The file belongs to its authors, and we will remove it if they ask.
- **The abc conjecture** is by D. W. Masser and J. Oesterlé (1985). The record triple $2 + 3^{10} \cdot 109 = 23^5$ was found by E. Reyssat.
- **Reports that we used** for the time of the post and the description of the release: [alphaXiv summary](https://www.alphaxiv.org/abs/2612.abc-vojta-announced-results), [i10x](https://i10x.ai/news/abc-conjecture-proof-claim-claude-levent-alpoge-what-is-out). We did not read the post on X ourselves.
- The film only explains the statement. If the proofs come out and say something different from what is written here, the proofs are correct and this section is wrong.

![Contact sheet: twelve frames of the film. 1 + 8 = 9 against its radical; the five sparks on the quality ruler; the Lean file with its LaTeX twin; the definition of tower; one block under the blue x; three blocks under the blue x; the zoom into 2^2^2^90; the tower of three storeys with 90 on the summit; the digit count 3.7 × 10^26; the triple-log scale; the last line of the file with the word sorry; the end card.](showcase/assets/abc-tower-journey-contact-sheet.jpg)

<details>
<summary><b>The announcement, the 41 statement files, the Lean line by line, and how the film was made</b></summary>

### The timeline

| Time (UTC) | Time (America/Edmonton, UTC−06:00) | Event |
|---|---|---|
| 2026-12-07 18:35 | 2026-12-07 12:35 | Timestamp on every entry of the archive `statements_only.tar.gz`. This is archive metadata only. |
| 2026-12-07 23:21 | 2026-12-07 17:21 | The post on X by Levent Alpöge, as reported by the press page below. We did not read the post ourselves. |
| 2026-12-08 01:51 | 2026-12-07 19:51 | This section first written. |
| 2026-12-08 02:45 | 2026-12-07 20:45 | The Mythos run started. |
| 2026-12-08 13:05 | 2026-12-08 07:05 | The 1080p60 film complete (714.5 s). |

### The announcement

Levent Alpöge, a mathematician at Anthropic, posted a list of results in number theory. He says that he and a colleague, who is not named for now, got them with heavy use of Claude. The list, as reported:

- **abc**, over number fields, uniform, with the correct first-order exponent, and **Szpiro**
- **effective Roth**, with Ridout and the Subspace theorem
- **effective Mordell** and **Shafarevich**
- **Vojta** and **Bombieri–Lang**
- **effective Zilber–Pink** for mixed Shimura varieties
- more results that follow from these. The archive also has files on the torsion conjecture, Serre uniformity, Lang–Silverman, Skolem, Erdős–Szemerédi, Artin holomorphy, Dedekind's conjecture and ERH

Sources:

- The archive on the author's site: <http://alpo.ge/statements_only.tar.gz>
- A summary page on alphaXiv, written by alphaXiv and not by the authors: <https://www.alphaxiv.org/abs/2612.abc-vojta-announced-results>
- A press page that lists what is public and what is not: <https://i10x.ai/news/abc-conjecture-proof-claim-claude-levent-alpoge-what-is-out>

### Status: announced, not verified

- **The proofs are not public.** There is no paper and no proof code. The author says that the work will come out soon.
- **The archive holds statements only.** Each of the 41 files ends with `theorem statement : Statement := sorry`. In Lean, `sorry` marks a proof that is not there.
- The author wrote that the posted material still has rough parts.
- The verification log by Andrew Sutherland that some reports mention is about the November 2026 work on the Riemann hypothesis. It is **not** about abc.
- We did **not** compile these 41 files. We read them.

So this repository treats abc as a **claim**. The film says "announced". It does not say "proved" or "checked".

### What we think he released

Our copy of `statements_only.tar.gz` is 69,913 bytes. It unpacks to one folder with **41 Lean 4 files** that use Mathlib, 314,896 bytes in total. There is no README, no license file and no proof.

Each file has the same shape: definitions, then `def Statement : Prop := …`, then `theorem statement : Statement := sorry`.

**The notable thing is that the constants are explicit.** The usual abc conjecture says "for each ε there is some constant". These files write the constant down. Three kinds of constant appear:

| Kind | In Lean | Where |
|---|---|---|
| A tower of powers of 2 | `tower h x`: `tower 0 x = x`, `tower (h+1) x = 2 ^ tower h x` | abc over ℚ (`tower 3`), class groups and fields (`tower 5`, `tower 6`), Erdős–Szemerédi (`tower 9`) |
| The map 2^x applied several times | `(fun x => 2 ^ x)^[6] 421`, `…^[7] …` | Fueter–Pólya explicit, Skolem positivity |
| The Ackermann function | `ack 6 …` up to `ack 28 …` | torsion (`ack 6`), uniform Mordell count (`ack 11`), Faltings (`ack 17`), Zilber–Pink (`ack 26`), Shafarevich and heights (`ack 28`) |

<details>
<summary><b>All 41 files</b> (file, size, what the statement is about)</summary>

| File | Bytes | What the statement is about |
|---|---:|---|
| `AbcInequalityRationals.lean` | 926 | **abc over ℚ**: c ≤ 2^2^2^(12n+90) · rad(abc)^(1+1/(n+1)). The statement we film. |
| `AbcInequalityFields.lean` | 2,266 | abc over number fields: the height of x is at most (1+ε) · (log radical of x and x − 1, plus log of the discriminant over the degree) + C, with C written as a tower of powers of 2 |
| `AbcInequalityRelative.lean` | 2,624 | abc for an extension F/k, and forms that hold for all degrees at once |
| `SzpiroConjecture.lean` | 7,103 | Szpiro over number fields: minimal discriminant against conductor, factor 6 + ε, with a computable constant; a form over ℚ for c₄, c₆ and Δ |
| `SzpiroConjectureSharp.lean` | 9,400 | Szpiro with the constant written out; bounds for the j-invariant height, the Faltings height and the Tamagawa product |
| `EffectiveRoth.lean` | 951 | Roth with an explicit threshold: the distance from α to x/y is more than y^(−2−1/(n+1)) when log y is above the threshold |
| `EffectiveRidout.lean` | 1,483 | Ridout (Roth with p-adic factors), with an explicit threshold |
| `EffectiveSubspace.lean` | 2,929 | Subspace theorem: a solution of large height lies in a hyperplane of small height, with an explicit bound |
| `EffectiveMordell.lean` | 4,884 | Mordell with heights: points on a plane curve of genus ≥ 2 over a number field have height below an explicit bound |
| `EffectiveMordellSharp.lean` | 5,485 | Mordell and Siegel (S-integral points) with a bound of the shape δ^(2^420) · (height + field term) |
| `MordellPlaneCurves.lean` | 2,276 | the plane-curve height bound again, with the genus defined inside the function field |
| `SharpMordellConjecture.lean` | 38,340 | the largest file: sharp height inequalities for curves with 2g + n > 2, comparisons between heights, and bounds with `ack 19` |
| `UniformMordellCount.lean` | 2,343 | the number of rational points on a curve of genus ≥ 2 is at most G(genus + degree of the field) |
| `UniformMordellCountSharp.lean` | 3,685 | the same count with G(b) = `ack 11 (b + 5)`, and a second form with a model of small height |
| `EffectiveFaltings.lean` | 5,371 | points on a subvariety of an abelian variety: in a coset of an infinite subgroup inside it, or of bounded height |
| `EffectiveFaltingsCosets.lean` | 21,168 | the same, with the cosets described and listed; bounds with `ack 17` and `ack 18` |
| `EffectiveShafarevich.lean` | 3,507 | a curve of genus ≥ 2 with good reduction outside S has a plane model of degree ≤ 8g − 8 and bounded height |
| `ShafarevichVarieties.lean` | 10,646 | Shafarevich-type counts for smooth hypersurfaces and for more general projective varieties with good reduction outside S |
| `VojtaConjecture.lean` | 14,333 | Vojta's inequality with explicit constants |
| `BombieriLangConjecture.lean` | 9,752 | Bombieri–Lang and Lang–Vojta finiteness statements, with a bound that uses `ack 17` |
| `BombieriLangHeights.lean` | 19,290 | height bounds for the points in the Bombieri–Lang setting, and a search procedure in the hyperbolic case |
| `BombieriLangHypersurface.lean` | 8,910 | Bombieri–Lang in the form "the points lie on one hypersurface", with `ack 17` and `ack 19` |
| `UniformBombieriLang.lean` | 3,785 | uniform forms of Bombieri–Lang with the bound `ack 23 (σ + 1)` |
| `ZilberPinkConjecture.lean` | 16,798 | Zilber–Pink for pure and mixed Shimura varieties; the count of optimal subvarieties uses `ack 26` |
| `ZilberPinkHeights.lean` | 21,842 | models and height bounds for the same Zilber–Pink setting |
| `BogomolovMiyaokaYau.lean` | 15,849 | bounds for curves of genus ≥ 2 with a computable constant; by its name, an arithmetic Bogomolov–Miyaoka–Yau inequality |
| `HeightConjecture.lean` | 14,124 | bounds for the stable height of abelian varieties with `ack 28`, and a statement that the slope is sharp |
| `LangSilvermanConjecture.lean` | 16,864 | Lang–Silverman: a lower bound for the canonical height of non-torsion points on abelian varieties, and point counts |
| `TorsionConjecture.lean` | 2,824 | torsion points on an abelian variety of dimension ≤ g over a field of degree ≤ d: at most (`ack 6 (g+9)` · d)^`ack 6 (g+9)` |
| `SerreUniformityQuestion.lean` | 4,877 | Serre uniformity: for an elliptic curve over ℚ without CM, the mod p Galois image is all of GL₂ for p > 2^2^161; a form over number fields |
| `ArtinHolomorphy.lean` | 2,507 | Artin's conjecture: the L-series of a non-trivial irreducible Galois representation extends to an entire function |
| `DedekindConjecture.lean` | 848 | Dedekind's conjecture: ζ_K / ζ_k is entire for an extension K/k; a form for composita |
| `ExtendedRiemannHypothesis.lean` | 452 | the smallest file: for each number field F, (s − 1) · ζ_F(s) extends to an entire function, and its zeros with Re s > 0 have Re s = 1/2 |
| `SkolemProblem.lean` | 5,713 | Skolem's problem: it is decidable if an integer linear recurrence has a zero; explicit bounds and the periodic structure of the zeros |
| `SkolemPositivity.lean` | 9,236 | positivity and ultimate positivity of integer linear recurrences, in several cases |
| `ErdosSzemeredi.lean` | 2,022 | sum-product over number fields: a three-set form and an h-fold form, with `tower 9` constants |
| `ClassGroupsAndFields.lean` | 5,171 | counts of number fields by discriminant, and a bound for ℓ-torsion in class groups, with `tower 5` and `tower 6` constants |
| `FourTermEquation.lean` | 1,347 | a height bound for solutions of c₁x₁^N + c₂x₂^N + c₃x₃^N + c₄x₄^N = 0, for N ≥ 7 and N ≠ 8, when no two terms cancel |
| `FueterPolyaConjecture.lean` | 10,254 | Fueter–Pólya: a polynomial that maps ℕ × ℕ one-to-one onto ℕ is one of the two Cantor pairing polynomials; forms for ℤ and ℚ |
| `FueterPolyaExplicit.lean` | 548 | x^n + 3y^n is one-to-one on ℚ × ℚ for all odd n above 2^x applied six times to 421 |
| `PolynomialValues.lean` | 2,163 | values of polynomials in two variables: a count of values when the polynomial is bounded below, and "packing" polynomials on sectors have degree 2 |

The last column is our reading of each file. For the long files we read the final `Statement` and the definitions next to it, and we say only what we could see there.

</details>

### The one statement in the film: abc over ℚ

For a positive integer $m$, let $\mathrm{rad}(m)$ be the product of the different primes that divide $m$. The file [`AbcInequalityRationals.lean`](../papers/abc-rationals/AbcInequalityRationals.lean) says this, for every natural number $n$:

$$a, b \ge 1,\quad \gcd(a,b) = 1,\quad a + b = c \quad\Longrightarrow\quad c \;\le\; 2^{2^{2^{\,12n+90}}} \cdot \mathrm{rad}(abc)^{\,1+\frac{1}{n+1}}$$

So $\varepsilon = \frac{1}{n+1}$ and the constant is $K_n = 2^{2^{2^{12n+90}}}$. For $n = 0$:

$$c \;\le\; 2^{2^{2^{90}}} \cdot \mathrm{rad}(abc)^{2}$$

The file, without its options and namespaces:

```lean
def naturalRadical (m : ℕ) : ℕ := ∏ p ∈ m.primeFactors, p

def NaturalInequalityAt (ε K : ℝ) : Prop :=
  ∀ a b c : ℕ, 0 < a → 0 < b → a.Coprime b → a + b = c →
    (c : ℝ) ≤ K * (naturalRadical (a * b * c) : ℝ) ^ (1 + ε)

def tower : ℕ → ℕ → ℕ
  | 0, x => x
  | h + 1, x => 2 ^ tower h x

def AbcInequality : Prop :=
  ∀ n : ℕ, NaturalInequalityAt (1 / (n + 1)) (tower 3 (12 * n + 90) : ℕ)

def Statement : Prop := AbcInequality

theorem statement : Statement := sorry
```

**How to read the Lean.**

- `naturalRadical m` is $\mathrm{rad}(m)$.
- `NaturalInequalityAt ε K` is the inequality $c \le K \cdot \mathrm{rad}(abc)^{1+\varepsilon}$ for all coprime positive $a$, $b$ with $a + b = c$.
- `tower 3 x` is $2^{2^{2^{x}}}$. In Lean, `^` groups to the right.
- `AbcInequality` gives one inequality for each $n$. A larger $n$ gives a smaller $\varepsilon$ and a larger constant.
- `sorry` is where the proof would be.

An example to hold on to: $1 + 8 = 9$ has $\mathrm{rad}(1 \cdot 8 \cdot 9) = 6$, and $9 > 6$. Triples with $c > \mathrm{rad}(abc)$ exist, and there are infinitely many of them. The statement says how far above the radical $c$ can go.

### How the film was made

- **The input was one prompt**: the request as it was typed, a short list of facts about the source, the usual art direction (one 3D world, a zoom into every formula), and the Lean file without changes. It is in [`papers/abc-rationals/prompt_mythos.txt`](../papers/abc-rationals/prompt_mythos.txt).
- **The six Mythos stages** ran on Claude Fable 5.2 in 29 minutes: `math-to-manim-mythos run --brief-file prompt_mythos.txt --render -q h --companions paper`. The dossier has 43 formulas. The shot list has 221 shots in 18 acts.
- **Codegen** wrote one Manim `ThreeDScene`, `AbcTowerJourney` (1,695 lines). The first attempt stopped at the 900-second model timeout. The second reply was longer than one CLI message, and the harness kept only its last part. The two parts were joined from the session transcript, with no text changed ([`recover_codegen.py`](../papers/abc-rationals/recover_codegen.py)). The run was continued from its six stage files ([`resume_mythos.py`](../papers/abc-rationals/resume_mythos.py)).
- **The scene passed the static checks** on the first attempt. The operator then made two corrections, and the run manifest records them:
  1. An assert compared the digit count of $2^{2^{90}}$ (about $3.7 \times 10^{26}$) with $10^{80}$ atoms and stopped the render. The caption is about the digits of $K_0$ itself, which is correct, so the check was changed to that.
  2. The monospace fonts on the PC have no glyph for ℕ, ℝ, ∈ and ∀. The Lean card showed hex boxes. Those four symbols are now drawn in a math font on the same character grid.
- **The render**: 480 animations at 1920 × 1080, 60 fps. The film is 714.5 seconds long. The last pass took about 90 minutes on one PC. The render was started three times (a Windows restart, then the font correction).
- **The paper companion** passed its static checks and built with pdflatex on the first attempt (16 pages). The published copy corrects the spelling of the author's name, which the prompt gave in ASCII.
- The film has no narration. No independent reviewer checked the film or the paper.
- **Known defects**: one card spells the name "Alpoge" without the ö (the prompt was typed in ASCII); the quality labels overlap on the 3D sparks set piece; the line numbers are cut at the left edge in one zoom of the Lean card.

### Experiment on your own

The other 40 statements have no film. Take the archive from the author's site, pick a file, and make your own.

```bash
git clone https://github.com/HarleyCoops/Math-To-Manim.git
cd Math-To-Manim
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -e ".[dev,render]"

# Check the claude CLI, Manim, LaTeX and FFmpeg
math-to-manim-mythos doctor

# The run of this section, as a low-quality draft first
export M2M_TIMEOUT=3600            # Windows: set M2M_TIMEOUT=3600
math-to-manim-mythos run --brief-file papers/abc-rationals/prompt_mythos.txt --render -q l

# Your own film: put your request and the text of one Lean file in a prompt file
math-to-manim-mythos run --brief-file my_prompt.txt --render -q h --companions paper
```

What you need:

- **A Claude login** for the `claude` CLI on your machine. The default model is `claude-fable-5-2`; `--model` changes it.
- **Time for long scenes.** Set `M2M_TIMEOUT` (seconds for one model call; the default is 900) and `--render-timeout` (the default is 1800 seconds). This run needed more than both defaults.
- **A font with the Lean symbols**, if your film shows Lean source. See correction 2 above.
- To change this film and not make a new one, edit the files in [`docs/showcase/abc-tower-journey/`](showcase/abc-tower-journey/README.md) and run `python scripts/operate_mythos_chain.py <folder> --render -q l`.

</details>

---

---

## Featured: The Exact Yamabe Invariant of an Exotic Four-Sphere (`-8√2 π` — Neon 3D film, Lean 4 & live RL trajectory)

[![Twelve scenes from YamabeExoticSphereJourney: opening card Y(X) = -8√2 π ≠ +8√6 π = Y(S⁴); round cyan S⁴ wireframe above zero curvature vs sheared coral-gold exotic sphere X pinned below -35.54; octagonal Kähler–Einstein core S \ D sealed by four glowing emerald and gold torus caps; concentric Kähler–Einstein exhaustion shells K₁ ⊂ K₂ ⊂ K₃ climbing asymptotically toward -8√2 π; three coupled SU(2) bundle rings beside six nonnegative Lichnerowicz–Chern–Weil defect prism bars; three orthogonal parallel triplet arrows slashed by the 3 ≤ 2 SU(2)⁴ Schur–Hölder holonomy contradiction; twin theorem pillars deriving smooth_dimension_four_false and the b₂ = 0 Rosenberg counterexample.](assets/yamabe-exotic-four-sphere/yamabe-exotic-four-sphere.gif)](assets/yamabe-exotic-four-sphere/yamabe-exotic-four-sphere.mp4)

> **[Watch the film (720p30, 65.6 s)](assets/yamabe-exotic-four-sphere/yamabe-exotic-four-sphere.mp4)** · **[Manim `ThreeDScene` (622 lines)](assets/yamabe-exotic-four-sphere/src/yamabe_exotic_four_sphere.py)** · **[Showcase & Run Record](showcase/yamabe-exotic-four-sphere/README.md)** · **[Prime `RewardLedger`](showcase/yamabe-exotic-four-sphere/prime_reward_ledger.json)** · **[HF OpenEnv 3-Turn Trajectory](showcase/yamabe-exotic-four-sphere/hf_openenv_trajectory.jsonl)** · **[Live HF Traces Dataset](https://huggingface.co/datasets/HarleyCooper/math-to-manim-rl-traces)**

On **4–5 December 2026**, OpenAI pushed [*The exact Yamabe invariant of an exotic four-sphere*](https://github.com/openai/math/tree/main/preprints/The-exact-Yamabe-invariant-of-an-exotic-four-sphere-December-4-2026) and its accompanying Lean 4 formalization (`OAI.Yamabe.ExoticSphere` and `OAI.Geometry.SmoothPoincare`) to [`openai/math`](https://github.com/openai/math) (`14ea6ca`). Where standard round $S^4$ has Yamabe invariant $Y(S^4) = +8\sqrt{6}\,\pi \approx +61.562$, the exotic homotopy 4-sphere $X$ (homeomorphic to $S^4$ by Freedman) has exact smooth Yamabe invariant

$$Y(X) = -8\sqrt{2}\,\pi \approx -35.543, \qquad Y(X,[g]) < -8\sqrt{2}\,\pi \quad \forall\,g \ \text{(supremum unattained)}.$$

- **Exhaustion from below ($Y(X) \ge -8\sqrt{2}\,\pi$):** Blowing up $\overline{\mathcal{M}}_{0,5}$ produces a log del Pezzo orbifold $(S,D)$ with 8 boundary curves, $(K_S+D)^2 = 4$, and a complete Kähler–Einstein metric on $S \setminus D$ with $R = -4$ and $\mathrm{Vol} = 8\pi^2 \approx 78.957$. Truncating the 8 ends and sealing 4 base-circle meridians by torus fillings (`DoubleFilling`) drives $\int_{K_j}(R_g^-)^2\,dV_g \to (-4)^2 \cdot 8\pi^2 = 128\pi^2$, pushing $Y(X,[g_j]) \nearrow -8\sqrt{2}\,\pi$.
- **Monopole floor & $3 \le 2$ holonomy contradiction ($Y(X,[g]) < -8\sqrt{2}\,\pi$):** A mod-3 calibrated nonabelian monopole count of $2 \not\equiv 0 \pmod{3}$ forces a monopole $(A,\psi)$ on every smooth metric $g$; completing six nonnegative squares in the twisted Lichnerowicz + Chern–Weil defect identity gives $\frac{3}{32}\int_X (R_g^-)^2\,dV_g - 12\pi^2 \ge 0 \implies \int_X (R_g^-)^2\,dV_g \ge 128\pi^2$. Equality would force a parallel triplet spinor ($\rho = \frac{1}{3}I_3$, yielding **3** independent parallel sections), whereas $SU(2)^4$ Schur orthogonality ($\int_{SU(2)}|\chi|^4 = 2$) and Hölder cap the invariant space at $(2^4)^{1/4} = \mathbf{2}$ — a $3 \le 2$ contradiction that simultaneously disproves **4D Smooth Poincaré** (`smooth_dimension_four_false`) and **Rosenberg's Conjecture** at $b_2(X) = 0$.

**Status & Credit.** All mathematics and Lean theorems belong to OpenAI's Family 381 release in [`openai/math`](https://github.com/openai/math) (Apache 2.0). Lean 4 checks the topological construction, Chern–Weil defect algebra, Schur–Hölder contradiction, and `smooth_dimension_four_false` from stated analytical axioms; external peer review is ongoing. This film (`YamabeExoticSphereJourney`) was built end-to-end through `math-to-manim-neon` with `8/8` `verify_math` checks, `0` repairs, and evaluated across both the Prime Intellect and Hugging Face OpenEnv RL gyms below.

![12-frame contact sheet of YamabeExoticSphereJourney](assets/yamabe-exotic-four-sphere/contact-sheet.png)

---

---

## Featured: Exotic Four-Spheres (film, paper and Lean file)

[![Ten scenes from the film, 40 seconds: a round wire sphere and a second sphere with a sheared grid; the torus knot T(2,5) drawn on a torus; six columns of Khovanov homology rising over a grid; a lasagna filling inside a ball; a body with four bars and four torus caps; a loop swept into a torus with a mirror copy; the camera inside the fraction tr(G)² / det G; a box spanned by three arrows that goes flat and opens again; a surface of matches with a gold arc; four beads that pass through two gates.](showcase/assets/exotic-four-spheres.gif)](https://github.com/HarleyCoops/EXOTICFOURSPHERE/releases/download/film-2026-12-04/exotic-four-spheres-1080p60.mp4)

> **[Watch the film (1080p60, 7 min 24 s)](https://github.com/HarleyCoops/EXOTICFOURSPHERE/releases/download/film-2026-12-04/exotic-four-spheres-1080p60.mp4)** · **[720p copy](https://github.com/HarleyCoops/EXOTICFOURSPHERE/blob/main/film/exotic-four-spheres-720p.mp4)** · **[Companion paper (PDF, 9 pages)](https://github.com/HarleyCoops/EXOTICFOURSPHERE/blob/main/companion/paper.pdf)** · **[Lean file](https://github.com/HarleyCoops/EXOTICFOURSPHERE/blob/main/companion/Companion.lean)** · **[Manim source](https://github.com/HarleyCoops/EXOTICFOURSPHERE/blob/main/production/mythos_scene.py)** · **[Repository with the full record](https://github.com/HarleyCoops/EXOTICFOURSPHERE)**

The smooth four-dimensional Poincaré conjecture says that a closed smooth 4-manifold with the homotopy type of S⁴ is diffeomorphic to S⁴.
On 4 December 2026 OpenAI released a preprint that says the conjecture is **false**. It builds homotopy 4-spheres from two knots. Inside each one, a single torus gives infinitely many independent classes in an invariant made from Khovanov homology. The standard S⁴ has only one such class.
This 7-minute film shows that argument in one continuous 3D world with nine stations. The run also wrote a 9-page paper and a Lean file that prove the elementary mathematics on screen. The film was made on the same day as the preprint.

**The result is a claim. It is not confirmed.** The preprint is not refereed, and it has no Lean proof. The film says so in its first act and in its last act. The Lean file here checks elementary algebra only.

**Credit.** All of the mathematics is from [*Exotic four-spheres detected by Khovanov homology*](https://github.com/openai/math/tree/main/preprints/Exotic-four-spheres-detected-by-Khovanov-homology-December-4-2026) by OpenAI, in [openai/math](https://github.com/openai/math) (Apache 2.0). The film, the companion paper and the Lean file only explain that preprint. The film has its own repository, [HarleyCoops/EXOTICFOURSPHERE](https://github.com/HarleyCoops/EXOTICFOURSPHERE), which holds the source paper, the companions and the full run record.

![Contact sheet: twelve frames of the film. The two spheres; the knot T(2,5); the six columns of its Khovanov homology; the Euler characteristic with the cancelling pair in red; the lasagna filling; the construction with four caps; the torus pair; the zoom into tr(G)² / det G; the Vandermonde box; the four polygons with eleven slot tori; the surface of matches with a formal arc; the powers of t₀ after the two injections.](showcase/assets/exotic-four-spheres-contact-sheet.jpg)

---

## Exotic Four-Spheres: the run, how to change the film, and the RL experiment

### The run

- The input was one prompt and the 177-page preprint. The prompt is in [`production/prompt.txt`](https://github.com/HarleyCoops/EXOTICFOURSPHERE/blob/main/production/prompt.txt), without changes.
- This repository was cloned at commit `d0ab49f` and not changed. A Claude Fable 5.2 session answered the six Mythos stages and codegen through `scripts/operate_mythos_chain.py`. The harness accepted all seven replies on the first pass.
- The dossier has 33 formulas. The shot list has 118 shots in 9 acts. Codegen wrote one Manim `ThreeDScene`, `ExoticFourSpheresJourney` (1,144 lines).
- A 480p test render showed seven layout defects. The operator corrected the scene and rebuilt the stage replies before the recorded run.
- The harness rendered 327 animations (26,619 frames) at 1920 × 1080, 60 fps, in 1,188 seconds, on a cloud Linux workspace with 2 CPU cores that `scripts/bootstrap-render.sh` set up. The film is 443.65 seconds long.
- The companion stages built the paper with pdflatex (9 pages) and checked the Lean file with Lean 4.33.1 and Mathlib `0df444a` (no `sorry`, 0 warnings).
- The run has no token counts and no event trace, because an operator session answered the stages. The first versions of the files are not kept. No independent reviewer checked the film, the paper or the Lean file.

The stage-by-stage table and the timeline are in [The run](https://github.com/HarleyCoops/EXOTICFOURSPHERE#the-run).

### How to change the film

Manim renders `mythos_scene.py`. The six JSON files are the plan that the scene was written from. There are three ways to change the film, and the first two were tested on the files of this run:

1. **A small change by hand.** Change a caption, a colour or a number in the JSON file and in the scene. Then `python scripts/operate_mythos_chain.py <folder> --render -q l` validates the files again and renders a draft.
2. **Change the plan and let a model write the rest.** Change an early file, delete the later files, and run the operator script. It stops at the first file that is not there and writes the full prompt for that stage to `NEXT_PROMPT.txt`.
3. **A new run from the prompt.** `math-to-manim-mythos run --brief-file prompt.txt --render -q h --companions paper,lean`.

The table of which field holds what, and the rules that the harness applies, are in [Change the film: edit the agent files](https://github.com/HarleyCoops/EXOTICFOURSPHERE#change-the-film-edit-the-agent-files).

### The RL experiment and Studio

The run is also a data point for the experiment in this repository: can a small open model learn to write and repair Manim scenes from the records of runs?

- Updated here: both the Prime Intellect visual-improvement gym ([`environments/m2m2_visual_improvement/README.md`](../environments/m2m2_visual_improvement/README.md), [`docs/PRIME_INTELLECT_RL.md`](PRIME_INTELLECT_RL.md)) and the 100% Hugging Face OpenEnv + TRL GRPO + Trackio silo ([`environments/hf_manim_openenv/README.md`](../environments/hf_manim_openenv/README.md), [`docs/HUGGINGFACE_RL.md`](HUGGINGFACE_RL.md)), alongside Mythos trace capture (`src/mythos/trace.py`) and the motion profile (`--profile motion`).
- This Khovanov run adds seven prompt and reply pairs on a hard paper ([`production/prompts/`](https://github.com/HarleyCoops/EXOTICFOURSPHERE/tree/main/production/prompts)), a scene that renders with the harness verdict, a list of seven visual defects with their corrections, and a Lean file as a reward that needs no judge; the companion Family 381 Yamabe run above executes the full multi-turn RL trajectory end-to-end.
- Studio (`src/studio/`) complements Manim RL because a policy that writes a typed `SceneSpec` cannot execute arbitrary code, invalid fields are rejected before rendering, and Blender EEVEE + Manim render individual shots in seconds.

The full section is [The RL experiment and M2M Studio](https://github.com/HarleyCoops/EXOTICFOURSPHERE#the-rl-experiment-and-m2m-studio).

---

---

## Featured: No Room Left Standing (film and paper)

[![Ten scenes from the film, 40 seconds: the question "must every operator keep a closed room?"; a nilpotent staircase e → te → … → 0; D copies of the staircase side by side; the tool set I₁(S) as a disc of points; the estimate ‖p_A(X) − p_A(Y)‖ ≤ L‖X − Y‖ over a row of slots; an invariant room drawn as a slab with an arrow that cannot leave it; Reach paying at least half of μ on each good path; the final inequality stack inside a giant zero; Re⟨q(T)ξ, ζ⟩; the end card ¬ISP.](showcase/assets/no-room-left-standing.gif)](https://github.com/HarleyCoops/Math-To-Manim/releases/download/no-room-left-standing-film-2026-12-03/no-room-left-standing-720p.mp4)

> **[Watch the film (720p, 12 min 55 s)](https://github.com/HarleyCoops/Math-To-Manim/releases/download/no-room-left-standing-film-2026-12-03/no-room-left-standing-720p.mp4)** · **[1080p60 master](https://github.com/HarleyCoops/Math-To-Manim/releases/download/no-room-left-standing-film-2026-12-03/no-room-left-standing-1080p60.mp4)** · **[Companion paper (PDF, 18 pages)](showcase/no-room-left-standing/paper.pdf)** · **[Manim source](../examples/mythos/no_room_left_standing.py)** · **[Stage artifacts and run record](showcase/no-room-left-standing/README.md)**

Take a bounded operator T on a Hilbert space. A *closed invariant subspace* is a room that T never leaves: if a vector starts in the room, T keeps it there.
In finite dimensions every operator has such a room, because it has an eigenvector. The invariant subspace problem asks if this is also true on ℓ², the infinite-dimensional space. The question was open for decades.
In November 2026 an internal Claude research model answered **no**. It built one operator T on ℓ², with ‖T‖ ≤ 1, whose only closed invariant subspaces are {0} and ℓ².
This 13-minute film explains that construction in one continuous 3D world with 19 acts. The run also wrote an 18-page companion paper that writes out every step of the proof.

**Credit.** The theorem, the proof and the Lean formalization are from [*A counterexample to the invariant subspace problem on ℓ²*](https://github.com/anthropics/formal-math/blob/6bb031d7ecd6f25331359cd20e5d4333f389da9b/isp-hilbert-spaces/paper.pdf) by Claude (Anthropic), in [anthropics/formal-math](https://github.com/anthropics/formal-math/tree/main/isp-hilbert-spaces) (Apache 2.0). Anthropic researchers read and confirmed its argument. The film and the companion paper here only explain that result.

![Contact sheet: twelve frames of the film, from the opening question to the end card ¬ISP.](showcase/assets/no-room-left-standing-contact-sheet.png)

---

## No Room Left Standing: how it was made and the paper

### How it was made

- The input was one prompt: "Explain this new paper … make it epic", with the source paper's LaTeX attached without changes and the usual art direction (one 3D world, a zoom into every formula). The prompt is in [`docs/showcase/no-room-left-standing/prompt.txt`](showcase/no-room-left-standing/prompt.txt).
- One CLI call ran the six Mythos stages and codegen on Claude Fable 5.2: `m2m run --brief-file prompt.txt --render -q h --companions paper`. The stages took 39 minutes. The shot list has 279 shots in 19 acts.
- Codegen wrote one Manim `ThreeDScene`, `NoRoomLeftJourney` (1,788 lines). It passed the static checks on the first attempt.
- The first render stopped at the 60-minute limit, after 385 animations. A second render with no limit finished all 627 animations at 1920 × 1080, 60 fps, in about 70 minutes. The film is 774.8 seconds long. The GIF at the top of this page is 40 seconds of it.
- The paper companion did not build at first: MiKTeX had no `amsart.cls`, and the repair stage added a fallback that LaTeX cannot compile. After `amscls` was installed, the repaired `paper.tex` built with pdflatex, unchanged.
- The film has no narration. No independent reviewer checked the film or the companion paper.

### The construction, in the companion paper

![Three pages of the companion paper. Page 8: the action of S on the basis g_ij, where S moves down a column and jumps across the thread with the factor ε; the isolator lemma W± ≈ x²E±; the step theorem with Reach and Split. Page 13: the budget of the final inequality as a bar, remainder ≥ ¼μ − δ_N; why the finite levels do not contradict the theorem. Page 14: the worked numerical example, τ₁ ≤ 1/192, μ₁ = 1/8, and the size of level 2.](showcase/assets/no-room-left-standing-paper-pages.png)

A **block** is a nilpotent operator t on a space K of dimension d with a cyclic vector e. So e, te, …, t^{d−1}e is a basis, and t^d = 0. The film draws a block as a staircase.

The tower starts from nothing, $K_0 = \mathbb{C}$ and $T_0 = 0$. Each step takes $D$ orthogonal copies of the last level and ties them together with a small perturbation:

$$K_{n+1} = K_n^{D}, \qquad T_{n+1} = S = T_n \otimes 1 + \varepsilon R, \qquad \|T_{n+1} - T_n \otimes 1\| \le \tau_{n+1}$$

The multipliers of Lemma 3.1 are $u_0 = -1$, $u_{D-1} = 1$ and $|u_j| \le \tau$ for the other copies, with $\prod_j (1 - u_j z) \equiv 1 \pmod{z^d}$. These are the film's "two shouts, many whispers".

The step gives two properties. **Reach:** a polynomial tool in $I_1(S)$ carries the first copy to the last copy, with $\mathrm{Re}\langle Av, w\rangle \ge \mu$. **Split:** a tool acts on the first and last copies separately, at a cost of $24L\tau$. The costs are chosen in advance so that all later costs fit in a quarter of the gain:

$$\gamma_{n+1} = 24 L_n \tau_{n+1} \le 2^{-n-3}\min(\mu_0, \dots, \mu_n), \qquad \sum_{m>n}\gamma_m \le \tfrac14 \mu_n$$

The corrections shrink fast, so the limit exists: $T = \lim \hat T_n$ in norm, $\|T\| \le 1$.

Now suppose $T$ keeps a room $M$ with $\{0\} \ne M \ne \ell^2$. Take unit vectors $\xi \in M$ and $\zeta \perp M$. Then $\langle q(T)\xi, \zeta\rangle = 0$ for every polynomial $q$. The proof descends the tower along every path (Fibers), glues the tools into one (Splitting), and pays the last two costs (Limit). It builds one polynomial with

$$\mathrm{Re}\,\langle q(T)\xi, \zeta\rangle \;\ge\; \tfrac12\mu - \rho_N - \gamma_{N+1} - \delta_N \;\ge\; \tfrac14\mu - \delta_N \;>\; 0$$

for large $N$. That is a contradiction, so no such room exists.

The companion paper adds exact numbers for the first levels. At level 1, $\tau_1 \le 1/192$, $T_1$ is a multiple of the shift on $\mathbb{C}^3$, and $\mu_1 = 1/8$. Level 2 already has $D_2 \ge 339{,}738{,}631$ copies and dimension $d_2 \ge 1{,}019{,}215{,}893$. Each finite level still has a full chain of invariant subspaces. Only the limit has none, and the film's last acts say this.

The source proof is formalized in Lean 4 and Mathlib (`IspMinimal.exists_no_invariant_subspace`, `onL2`, `not_ISP` in the source repository). This repository did not run that Lean development again.

---

---

## Featured: The Mix That Cannot Kill a Pole (film, paper and Lean file)

[![Ten scenes from the film, 40 seconds: two copies slide right by log 2 and log 4; three weighted curves merge into the curve D; a coral spiral grows along its axis; three arrows −1, 3q and −2q² are laid head to tail and do not close; a larger ivory spiral grows around the coral one; the camera dives into 1/2 < |q| < 1; a flat annulus winds up into a three-turn ribbon; two red rods rise through the ribbon and touch only its edges; the surface |m(s)| rises from the floor of the strip; the camera pulls back until five stations stand in one row.](showcase/assets/pole-survives-the-mix.gif)](showcase/assets/pole-survives-the-mix.mp4)

> **[Watch the film (720p, 264 s)](showcase/assets/pole-survives-the-mix.mp4)** · **[Paper (PDF)](showcase/pole-survives-the-mix/paper.pdf)** · **[Lean file](showcase/pole-survives-the-mix/DelayedPoleSurvival.lean)** · **[Manim source](../examples/mythos/pole_survives_the_mix.py)** · **[Stage artifacts and run record](showcase/pole-survives-the-mix/README.md)**

Take a curve g. Make three copies. Delay two of them by log 2 and log 4. Add the copies with weights −1, 3 and −2.
The weights sum to zero, so the mix cancels things. It does not cancel a pole of the transform of g that lies inside the critical strip 0 < Re s < 1.
This 4-minute film shows why, in one continuous 3D world with five stations. The run also wrote an 11-page paper and a Lean file that prove the same statement.
**Credit.** The question and the mathematics are Lee Crossley's. All credit goes to his Lean file [`DelayedPole.lean`](https://github.com/leecrossley/prime-window-rh-criterion/blob/main/results/dirichlet-window-transfer/DelayedPole.lean) in [prime-window-rh-criterion](https://github.com/leecrossley/prime-window-rh-criterion). The film, the paper and the Lean file here only explain his result.
His result is one step of a conditional criterion. It is not a proof of the Riemann hypothesis.

![Collage of twelve frames from the film: the title; three delayed and weighted copies that merge into one curve D(u); the spiral tone of the first zeta zero and its floor shadow; the larger ivory spiral that the mix returns; the headline "A delay becomes a multiplication"; the camera inside the factor (1 − q); a gold circle that shrinks between the circles |q| = 1 and |q| = 1/2; the two kill points on those circles; the strip wound into a ribbon with two red rods; the surface |m(s)| over the strip; the residue rule on the floor; the five stations in one row with the end card.](showcase/assets/pole-survives-the-mix-contact-sheet.png)

---

## The Mix That Cannot Kill a Pole: how it was made, the paper and the Lean file

### How it was made

- The input was Lee Crossley's question, with his [`DelayedPole.lean`](https://github.com/leecrossley/prime-window-rh-criterion/blob/main/results/dirichlet-window-transfer/DelayedPole.lean) as context. The art direction was: one 3D world, and a zoom into every formula.
- A Claude Fable 5.2 session answered the six Mythos stages and codegen through `scripts/operate_mythos_chain.py`. The harness validated each reply.
- The chain wrote one Manim `ThreeDScene`, `PoleSurvivesTheMixJourney` (844 lines). The static check rejected the first version: six `\tfrac12` fragments had no braces.
- The harness rendered 187 animations at 1920 × 1080, 60 fps, in 891 seconds. The film is 264 seconds long. The GIF at the top of this page is 40 seconds of it.
- Two new companion stages wrote the paper and the Lean file ([`docs/MYTHOS_COMPANIONS.md`](MYTHOS_COMPANIONS.md)). The harness compiled the paper with pdflatex and checked the Lean file with Lean 4.33.1 and Mathlib.
- The film has no narration. No independent reviewer checked the film or the paper.

### The calculation, in the paper

![Three pages of the paper. Page 4: exponentials are eigenfunctions of the mix; the zero set of the symbol, s = 2πik/log 2 or s = 1 + 2πik/log 2; sharp bounds on vertical lines. Page 5: a graph of |m(1/2 + it)| that oscillates between 0.1213 and 4.1213, with the first three zeta zeros marked; the lemma on an analytic multiplier and a simple pole. Page 9: the worked example at the first zeta zero, with a table of q, 1 − q, 2q − 1, m and the residues.](showcase/assets/pole-survives-the-mix-paper-pages.png)

The mix, with delays that are zero before they start:

$$D(u) = -g(u) + 3\,g(u-\log 2) - 2\,g(u-\log 4)$$

A delay by $a$ multiplies the Laplace transform by $e^{-sa}$. So the mix multiplies the transform by one function, the symbol. Write $q = 2^{-s}$:

$$m(s) = -1 + 3\cdot 2^{-s} - 2\cdot 4^{-s} = -1 + 3q - 2q^2 = (1-q)(2q-1)$$

The symbol is zero only when $q = 1$ or $q = \tfrac{1}{2}$. The size of $q$ depends only on the real part of $s$:

$$|q| = 2^{-\mathrm{Re}\,s}, \qquad 0 < \mathrm{Re}\,s < 1 \;\Longrightarrow\; \tfrac{1}{2} < |q| < 1$$

So every zero of $m$ is on a wall of the strip, and no zero is inside:

$$m(s) = 0 \iff s = \frac{2\pi i k}{\log 2} \ \text{ or }\ s = 1 + \frac{2\pi i k}{\log 2}, \quad k \in \mathbb{Z}$$

The triangle inequality gives a floor and a ceiling on each vertical line $\mathrm{Re}\,s = \sigma$, with $x = 2^{-\sigma}$:

$$(1-x)(2x-1) \;\le\; |m(\sigma + it)| \;\le\; (1+x)(2x+1)$$

Near a pole, the transform is $r/(s-\rho)$ plus an analytic part. The symbol is entire, so the pole stays and only the residue changes:

$$m(s)\,\frac{r}{s-\rho} = \frac{m(\rho)\,r}{s-\rho} + r\,\frac{m(s)-m(\rho)}{s-\rho}, \qquad m(\rho)\,r \ne 0$$

The worked example of the paper, at the first zeta zero $\rho_1 = \tfrac{1}{2} + 14.134725\,i$:

| Quantity | Value |
|---|---|
| $q = 2^{-\rho_1}$ | $-0.658571 + 0.257458\,i$ |
| $\lvert q\rvert = 2^{-1/2}$, $\arg q$ | $0.707107$, $158.648^\circ$ |
| $1 - q$ | $1.658571 - 0.257458\,i$ |
| $2q - 1$ | $-2.317141 + 0.514916\,i$ |
| $m(\rho_1) = (1-q)(2q-1)$ | $-3.710574 + 1.450591\,i$ |
| $\lvert m(\rho_1)\rvert$ | $3.984040$ |
| floor and ceiling on the critical line, $3/\sqrt2 \mp 2$ | $0.121320$ and $4.121320$ |
| residue of the transform at $\rho_1$, $1/(\tfrac{1}{4} + \gamma_1^2)$ | $0.004999$ |
| size of the residue after the mix | $0.019916$ |

The pole of the first zeta zero becomes about 4 times larger. The paper also shows that the two zeros on the walls are necessary: they are what makes the weight of the mix a compact tent on (1, 4).

### The same calculation, in Lean

The file [`DelayedPoleSurvival.lean`](showcase/pole-survives-the-mix/DelayedPoleSurvival.lean) imports only Mathlib. It has no `sorry`. Its theorems use the axioms `propext`, `Classical.choice` and `Quot.sound` only.

The Lean reference is Lee Crossley's [`DelayedPole.lean`](https://github.com/leecrossley/prime-window-rh-criterion/blob/main/results/dirichlet-window-transfer/DelayedPole.lean) (CC BY 4.0). Read his file first: it is the original, and it has the application to Dirichlet families that our file does not have.
Our file restates his definitions `delay`, `compactDifference` (here `mix`) and `symbol`. It adapts his proofs of `laplace_delay`, `symbol_real` (here `symbol_pos_of_real`) and `compactDifference_poleData` (here `mix_poleData`).

The three definitions:

```lean
/-- Delay `g` by `a`, and put zero where the delayed curve has not started. -/
def delay (a : ℝ) (g : ℝ → ℝ) (u : ℝ) : ℝ := if a < u then g (u - a) else 0

/-- Three copies of `g` with delays `0`, `c`, `2c` and weights `-1`, `3`, `-2`. -/
def mix (c : ℝ) (g : ℝ → ℝ) (u : ℝ) : ℝ :=
  -delay 0 g u + 3 * delay c g u - 2 * delay (2 * c) g u

/-- The multiplier of the mix on the Laplace side. With `c = log 2` and
`q = 2^(-s)` this is `(1 - q)(2q - 1)`. -/
def symbol (c : ℝ) (s : ℂ) : ℂ := (1 - cexp (-s * c)) * (2 * cexp (-s * c) - 1)
```

The radius of q, and the strip that goes into the annulus:

```lean
/-- `|e^(-sc)| = e^(-Re(s) c)`: the radius of `q` depends only on `Re s`. -/
theorem norm_q (c : ℝ) (s : ℂ) : ‖cexp (-s * (c : ℂ))‖ = Real.exp (-s.re * c) := by
  simp [Complex.norm_exp]

/-- The strip `0 < Re s < 1` goes into the open annulus `1/2 < |q| < 1`. -/
theorem q_mem_annulus {s : ℂ} (h0 : 0 < s.re) (h1 : s.re < 1) :
    1 / 2 < ‖cexp (-s * (Real.log 2 : ℂ))‖ ∧ ‖cexp (-s * (Real.log 2 : ℂ))‖ < 1 := by
  rw [norm_q]; exact radius_bounds h0 h1
```

The floor (statement only; the proof is 12 lines), and the theorem that the symbol has no zero inside the strip:

```lean
/-- The quantitative floor: on the line `Re s = σ`, `0 < σ < 1`,
`|m(s)| ≥ (1 - 2^(-σ)) (2·2^(-σ) - 1) > 0`. -/
theorem symbol_norm_lower {s : ℂ} (h0 : 0 < s.re) (h1 : s.re < 1) :
    (1 - Real.exp (-s.re * Real.log 2)) * (2 * Real.exp (-s.re * Real.log 2) - 1)
      ≤ ‖symbol (Real.log 2) s‖

/-- **No blind spot inside the strip.** The symbol has no zero with `0 < Re s < 1`. -/
theorem symbol_ne_zero {s : ℂ} (h0 : 0 < s.re) (h1 : s.re < 1) :
    symbol (Real.log 2) s ≠ 0 :=
  norm_pos_iff.mp (lt_of_lt_of_le (floor_pos h0 h1) (symbol_norm_lower h0 h1))
```

The pole survives:

```lean
/-- **The pole survives the mix.** A simple pole of `Φ` at a point `ρ` of the
open strip, with residue `r ≠ 0`, is a simple pole of `m·Φ` with the nonzero
residue `m(ρ) r`. -/
theorem pole_survives_mix {Φ h : ℂ → ℂ} {ρ r : ℂ} (h0 : 0 < ρ.re) (h1 : ρ.re < 1)
    (hr : r ≠ 0) (hh : AnalyticAt ℂ h ρ)
    (hΦ : ∀ᶠ s in 𝓝[≠] ρ, Φ s = r / (s - ρ) + h s) :
    symbol (Real.log 2) ρ * r ≠ 0 ∧ ∃ h' : ℂ → ℂ, AnalyticAt ℂ h' ρ ∧
      ∀ᶠ s in 𝓝[≠] ρ, symbol (Real.log 2) s * Φ s =
        (symbol (Real.log 2) ρ * r) / (s - ρ) + h' s :=
  ⟨mul_ne_zero (symbol_ne_zero h0 h1) hr,
    pole_transfer (symbol_differentiable _) hh hΦ⟩
```

The file also evaluates the numbers in floating point. This is a test, not a proof. The comment on each `#eval` line is the value that Lean printed:

```lean
/-- `q = 2^(-s)` at `s = σ + i t`: radius `2^(-σ)`, angle `-t log 2`. -/
def q (σ t : Float) : Cx :=
  let r := Float.exp (-(σ * log2))
  ⟨r * Float.cos (t * log2), -(r * Float.sin (t * log2))⟩

/-- The symbol `m(s) = (1 - q)(2q - 1)` at `s = σ + i t`. -/
def symbolF (σ t : Float) : Cx :=
  let z := q σ t
  Cx.mul ⟨1 - z.re, -z.im⟩ ⟨2 * z.re - 1, 2 * z.im⟩

#eval (q 0.5 gamma1).re                     -- -0.658571
#eval (q 0.5 gamma1).im                     -- 0.257458
#eval (q 0.5 gamma1).abs                    -- 0.707107
#eval (symbolF 0.5 gamma1).re               -- -3.710574
#eval (symbolF 0.5 gamma1).im               -- 1.450591
#eval (symbolF 0.5 gamma1).abs              -- 3.984040
#eval floorF 0.5                            -- 0.121320
#eval gridMinRatio                          -- 1.000000
#eval gridMinAbs                            -- 0.003454
#eval 2 * 3.141592653589793 / log2          -- 9.064720
```

More theorems are in the file: `laplace_delay` and `laplace_mix` (a delay, and the mix, are multiplications on the Laplace side), `symbol_zero_left` and `symbol_zero_right` (both walls carry zeros), `tent_eq` (the tent weight), and `mix_poleData`, a Mathlib-only version of Crossley's `compactDifference_poleData`.
The numbers of the scene are tested in [`tests/test_pole_survives_the_mix.py`](../tests/test_pole_survives_the_mix.py).

---

---

## Featured: Chaining Theta Lifts to the Critical Line (`math-to-manim-neon`)

On **November 20, 2026**, two separate claimed proofs of the Generalized Riemann Hypothesis were announced on the same day:
- **Levent Alpöge & Claude (Anthropic):** 4-page overview + **175,000+ Lean 4 files** (~250,000 pages equivalent) bypassing the missing integer derivative in Stepanov's method by chaining roughly $\sqrt{X}$ automorphic theta lifts for a von Mangoldt sum of length $X$.
- **Alessandro Masullo (Stanford, announced by Ravi Vakil):** 12-year, **~940-page** all-human manuscript vetted by Brian Conrad.

Both claims are newly announced and await independent peer and formal-kernel verification.

### How the Gemini 4 Neon-first CLI (`src/neon/`) works

Instead of splitting reasoning across six sequential JSON-handoff stages, `math-to-manim-neon` unifies planning, numerical verification, codegen, static scene checks, Manim rendering, visual auditing, RL export, and showcase publishing into **one CLI call** powered by `google-genai >= 3.5.0`:

- **Pluggable Neon backends (`src/neon/backends.py`):** native `google-genai` **Interactions API** (`client.interactions.create` with `gemini-4-neon`, `thinking_level` in `low|medium|high|xhigh`, `thinking_summaries`, stateful `previous_interaction_id` multi-turn tool & render-repair loops, `stream=True`, `background=True` long decode, and `response_format`), **Decisions API** (`v1beta`, `gemini-decision-1` zero-output-token visual audits via `math-to-manim-neon audit`), managed **Antigravity** agent (`antigravity-preview-09-2026`), official `gemini-api` CLI, or session-driven `operator` mode.
- **First-class toolbelt (`src/neon/tools.py`) & RL bridge (`src/neon/rl_bridge.py`):**
  - `verify_math`: sandboxed real & complex NumPy/AST numerical evaluator.
  - `check_scene`: AST syntax, `ThreeDScene` camera discipline (`set_camera_orientation`/`move_camera`, rejecting `self.camera.animate`), and banned-import guard.
  - `render_scene`: secret-scrubbed Manim render + `ffprobe` + 12-frame contact sheet & highlights GIF.
  - `audit_visuals`: `gemini-decision-1` calibrated framing, legibility, focus, crowding, and math-preservation scoring.
  - `rl_bridge`: synthesizes `06_scene_spec.json` and `rl_episode.json` and exports completed runs (`math-to-manim-neon rl export`) to **both** RL experiments:
    - **Prime Intellect RL Gym (`harleycooper/math-to-manim-visual-improvement`):** [`docs/PRIME_INTELLECT_RL.md`](PRIME_INTELLECT_RL.md) · [`environments/m2m2_visual_improvement/README.md`](../environments/m2m2_visual_improvement/README.md)
    - **100% Hugging Face Silo RL (OpenEnv + Datasets + Trackio + TRL GRPO):** [`docs/HUGGINGFACE_RL.md`](HUGGINGFACE_RL.md) · [`environments/hf_manim_openenv/README.md`](../environments/hf_manim_openenv/README.md)
  - `publish_film`: writes showcase assets and production logs (`01_neon_plan.json`, `06_scene_spec.json`, `tool_calls.jsonl`, `validation.json`, `visual_audit.json`, `rl_episode.json`, `manifest.json`).
- **This film:** `RiemannThetaLiftJourney` (421 lines) passed all 5 `verify_math` checks and `check_scene` with **0 repairs** (`outcome: film_published`).

![12-frame contact sheet of Chaining Theta Lifts to the Critical Line](assets/riemann-hypothesis-2026/contact-sheet.png)

---

---

## Base 12 Computer: From a Notebook Sketch

[![Highlights from the film: twelve labelled modules on a circle, all 66 wires and the count C(12,2) = 66, a camera zoom into the 66, the graph folding onto the twelve corners of an icosahedron, the split 66 = 30 + 30 + 6 in three colours, a pulse counting 0 to B in base twelve, and the flat sketch again with 144 in base ten = 100 in base twelve.](../docs/assets/base12-computer/base12-computer-journey.gif)](../docs/assets/base12-computer/base12-computer-journey.mp4)

[Watch the complete film (104 s, 720p30)](../docs/assets/base12-computer/base12-computer-journey.mp4) Â·
[Read the generated scene](../docs/assets/base12-computer/src/base12_computer_journey.py)

A 104-second film made from one photograph of a pencil drawing.
The drawing is a page of a notebook with the title "Base 12 Computer": twelve modules on a circle, and a line from each module to every other module.

<img src="../docs/assets/base12-computer/sketch.jpg" alt="Photograph of a notebook page with the title Base 12 Computer. A pencil circle has twelve points with the labels clock, clock, counter, input, input, Decoder, Decoder, 12V amp, Display, counter, output, output. Straight lines join every point to every other point." width="520" />

**The only input was the drawing.**
No person wrote a film brief, a list of formulas or a scene description.
The request that came with the photograph was one sentence: animate it as a rotating 3D version with LaTeX formulas on screen.

How it was made:

- Claude Fable 5.2 read the photograph. It read the twelve labels in their clockwise order and saw that the lines make the complete graph on twelve points.
- `m2m_create_animation` accepts text only. The model wrote a text description of the drawing and sent it to the Mythos MCP server (`math-to-manim serve-mcp`). The server did not receive the image.
- The six Mythos stages and codegen ran on Claude Fable 5.2. The session that read the drawing answered each stage prompt through `M2M_COMMAND`, because the `claude` CLI had no login in that sandbox.
- The mathematics came from the chain, not from the page. The drawing has no formulas. The chain added the count C(12,2) = 66, the icosahedron (the regular solid with twelve corners), the split 66 = 30 edges + 30 second neighbours + 6 antipodal pairs, and the base-twelve counter.
- The chain wrote one Manim `ThreeDScene`, `Base12ComputerJourney` (316 lines). It passed validation and rendered on the first attempt, with no repair pass. The run outcome was `film_ready`.

## Every Dial Has a Loose Switch

![Highlights from the film: the n-bit cube, the polynomial 0.1 + 0.55x1 + 0.2x2x4 + 0.1x3, a quantum look as a fan over many bits, influence bars for the four bits, the decision tree whose depth stays polynomial, and the constant c = 8âˆš15/(125Ï€â´) â‰ˆ 0.002545.](../docs/assets/loose-switch/loose-switch-journey.gif)

A 10-minute film about the proof of the Aaronsonâ€“Ambainis conjecture, made by the Mythos chain in this repo.
The conjecture asked whether a quantum computer can be exponentially faster than an ordinary one on random inputs.
The proof shows it cannot: every bounded polynomial of degree d has a bit whose influence is at least cÂ·v^{5/2}/d^6, with c = 8âˆš15/(125Ï€â´) â‰ˆ 0.0025.
([announcement and Lean proof](https://github.com/physical-superintelligence/aaronson-ambainis))

How it was made:

- The input was a written film brief: the intent, the prerequisites, the exact formulas and a worked example with checked numbers, a palette, and nine scenes.
- The six Mythos stages (intent, cartographer, curriculum, math director, cinematographer, scene composer) and codegen ran on Claude Opus 5.5.
- The chain wrote one Manim `ThreeDScene`, `LooseSwitchJourney` (964 lines). One repair pass restored the paper background that the brief asked for.
- Manim rendered 586 animations into the film. The GIF above is 31 seconds of it.

Twelve frames, one every 50 seconds:

![Contact sheet of twelve frames: the headline "We will count only one thing: how many times you look", the 4-cube with 32 edges, the dial reading 0.2 at one corner, deg p â‰¤ 2T, Var(p) â‰¥ Îµ, flipping bit 2 on the cube, influence as the squared jump (0.55)Â², the pair term g(x2, x4) = 0.2x2x4, the influence bound, "The guarantee now exists, with an explicit floor", the comparison with c â‰ˆ 0.00254, and the closing line.](../docs/assets/loose-switch/contact-sheet.png)

## Fable 5.2 Learns Manim

![Title image "Fable 5.2 Learns Manim". On the right, a 3D drawing of the Hopf fibration: linked circles in coral, blue and gold wrap a coral torus, with a vertical axis through the middle. Below the title, the formula h(z1, z2) = (2 z1 conj(z2), |z1|^2 - |z2|^2), h: S^3 -> S^2.](../docs/assets/fable-5-2/hero.png)

Claude Fable 5.2 wrote this week's changes to the Mythos chain, and the images in this section.
The title image is a still from a Manim `ThreeDScene` that the model wrote: [`docs/assets/fable-5-2/src/hero.py`](../docs/assets/fable-5-2/src/hero.py).
The chain itself calls the model set in `M2M_MODEL` (default `claude-fable-5-2`).

### What changed in the chain

Two commits changed how a run reports its state.

**`a49352e`: explicit job and run lifecycles.**
A job's status now moves only through a transition table: `queued` to `running`, then `completed` or `failed`.
The run manifest records three fields under `status`:

- `run`: `running`, `completed` or `failed`.
- `stage`: the step that is running now. On a failed run, the step that failed.
- `outcome`: how a finished run ended. One of `film_ready`, `scene_ready`, `validation_failed`, `render_failed`, `render_timed_out`, `render_blocked`, `chain_failed`.

Before this commit, a crashed run looked the same on disk as a run in progress.
Now it is recorded as failed, with the step that failed.

![Diagram of the lifecycles in src/mythos/lifecycle.py. Job status: queued to running, running to completed or failed, queued to failed. Run stage: the ten step names from intent to repair. Run outcome: the seven values and what each means. Before and after: a crashed run's manifest.json, first without and then with the fields run, stage, outcome, error and failed_utc.](../docs/assets/fable-5-2/lifecycle.png)

**`9e154fd`: `serve-mcp` runs the Mythos chain and returns the Mythos job.**
`src/mythos/mcp_server.py` is now an MCP server over the Mythos service.
It has seven tools: `m2m_create_animation`, `m2m_get_job`, `m2m_list_runs`, `m2m_get_run`, `m2m_get_artifact`, `m2m_get_scene_code`, `m2m_cinematic_charter`.
An agent that polls a job gets `status`, `stage` and `outcome` in the job record.
A `completed` job can still have the outcome `render_failed`, so read `outcome` to know if a film exists.
The Grok chain has its own server: `math-to-manim-grok serve-mcp`.
No silo imports another silo (`tests/test_silo_boundaries.py`).

![Diagram of the Mythos MCP server. Left: the seven tool names, each with one line on what it does. Right: the order of calls (m2m_create_animation, then m2m_get_job until done, then m2m_get_scene_code), one real job record with status "running", stage "math-director" and outcome null, and a table of status, stage and outcome for a running job, a finished offline run and a failed run.](../docs/assets/fable-5-2/mcp.png)

The job records in both diagrams are real output.
[`capture_job_records.py`](../docs/assets/fable-5-2/src/capture_job_records.py) calls the MCP tool functions with a stub model backend that stops at the fourth stage.

### How it works now

The chain has six reasoning stages. Each stage writes one JSON file into the run directory.
Then `codegen` writes the Manim scene, `verify` checks it, and `render` runs Manim.
If a check or a render fails, `repair` asks the model to rewrite the scene file. The default limit is 3 repairs.

![Diagram of the Mythos chain. Left: the six reasoning stages and the file each writes: intent (01_intent.json), cartographer (02_knowledge_map.json), curriculum (03_curriculum.json), math-director (04_math_dossier.json), cinematographer (05_shot_list.json), scene-composer (06_scene_spec.json). Right: codegen writes mythos_scene.py, verify writes validation.json, render writes a log; a failed check or render goes to repair, which sends a new file back to verify, at most 3 rounds by default; the run ends and manifest.json records status.run and status.outcome.](../docs/assets/fable-5-2/chain.png)

Run the chain without a model, to test the setup:

```bash
math-to-manim-mythos run "Why does a top precess?" --offline
```

Run the chain with the model and render the film:

```bash
math-to-manim-mythos run "Why does a top precess?" --render -q m
```

Serve the chain to agents over MCP (needs the `mcp` extra: `pip install -e ".[mcp]"`):

```bash
math-to-manim-mythos serve-mcp
math-to-manim-mythos serve-mcp --transport streamable-http --port 8643
```

Runs are written to `runs/mythos/<timestamp>-<slug>/`. The stage table is in `src/mythos/stages.py` and the runner is in `src/mythos/harness.py`.

### Studio: from a question to an MP4

Studio is the next pipeline, in `src/studio/`. One command now takes a question and writes a film:

```bash
math-to-manim-studio run "What is altermagnetism? How can a magnet have zero net magnetization and still split electron bands by spin?"
math-to-manim-studio run "offline rehearsal" --offline   # no model: renders a fixed 4-shot spec
math-to-manim-studio runs
math-to-manim-studio status <run-id>
```

The run has three stages, recorded in `runs/studio/<run-id>/manifest.json` under `status.run`, `status.stage` and `status.outcome`:

1. **directing.** The Director agent writes `brief.json`: the answer, the equations and the beats.
2. **speccing.** The Spec Author agent writes `scenespec.json`. Code validates it and checks a budget (at most 1280x720, 30 fps, 60 s, four 3D shots). A rejected answer goes back to the agent with the list of problems, at most 3 attempts. Every attempt is recorded in `trace.jsonl`.
3. **rendering.** Each shot has its own state: `queued`, `rendering`, `measuring`, `accepted` or `failed`. Blender EEVEE renders the 3D shots. Manim renders the cards, and the caption and equation overlay for each 3D shot. Code checks the frames. ffmpeg joins the segments into `film.mp4` and makes `contact_sheet.png`.

Surfaces and curves in a SceneSpec are expressions such as `0.3 * (x**2 - y**2)`. `src/studio/spec/expr.py` evaluates them through an allow-list of arithmetic and named functions, so a spec cannot run code.

Two films made this way, with no manual step between the question and the MP4:

**Altermagnetism** (37 s, 7 shots). [Watch the film](../docs/showcase/assets/studio-altermagnetism.mp4).

![Contact sheet of the altermagnetism film, seven shots. A title card; a crystal of coral atoms with spin arrows up and blue atoms with spin arrows down, under the equation M = m_A + m_B = 0; a text card on the ordinary antiferromagnet; a top view where gold neighbour atoms lie along x around coral atoms and along y around blue atoms; two crossing bowl-shaped energy surfaces under E_up(k) = E_down(Rk); a saddle surface with two coral lobes, two blue lobes and white diagonal zero lines under E_up(k) - E_down(k) proportional to k_x^2 - k_y^2; a closing card.](../docs/assets/fable-5-2/studio-altermagnetism-contact-sheet.png)

**The unit distance conjecture is false** (39 s, 8 shots). [Watch the film](../docs/showcase/assets/studio-unit-distance.mp4). The subject is the [disproof that OpenAI announced on May 20, 2026](https://openai.com/index/model-disproves-discrete-geometry-conjecture/). The facts were given to the pipeline inside the question.

![Contact sheet of the unit distance film, eight shots. A card that defines u(n); a tilted square grid of blue points with a circle and twelve white arrows from the centre to grid points at distance one; a card with the grid lower bound and the conjecture; a card with the upper bound O(n^(4/3)); the grid again with one coral arrow under |(a+bi)-(c+di)| = 1; a schematic with many more arrows from one centre; a card on why the number fields exist; a closing card with u(n) >= n^(1+delta).](../docs/assets/fable-5-2/studio-unit-distance-contact-sheet.png)

Known limits of these two films:

- No critic reviewed them. In the altermagnetism film, spin arrows of adjacent atoms touch in shot 2, and objects enter the caption band in shots 2, 4 and 5. Layout rules were then added to the Spec Author prompt, and the second film has no such overlap.
- The sixth shot of the unit distance film is a schematic. It is not the point set from the proof.
- No agent checked the facts against sources. The films have no narration and no audio.
- A SceneSpec cannot move objects yet. Only the camera moves.

Also built and tested:

- `math-to-manim-studio doctor` checks each tool, renders a test shot in Blender and in Manim, and writes the measured seconds per frame to `runs/studio/env.lock.json`.
- `math-to-manim-studio agent-check` runs one agent through the Claude Agent SDK and checks its structured output.
- `SceneSpec` is one typed scene description. `src/studio/spec/convert.py` holds the conversions between engine conventions: colour, axes and cameras.
- `math-to-manim-studio compare src/studio/examples/lattice.json --shot lattice` renders one shot with Manim and with Blender EEVEE from the same camera.

![One SceneSpec shot rendered twice from the same camera. Left: Manim. Right: Blender EEVEE. Both show the same 18 atoms in two colours, coral with spin arrows up and blue with spin arrows down, at the same positions in the frame.](../docs/assets/fable-5-2/studio-engines.png)

The two engines shade the atoms differently. The positions agree, because both draw the same compiled shot and the camera values come from one function.

Still planned:

- three.js as the third engine, and the interactive page.
- The other agents. The Director and the Spec Author are built. Story Scout, Physics Verifier, Visual Critic and Fact Checker are not.
- A critic that looks at each shot's contact sheet, with at most 3 repair rounds for a shot.
- Objects that move, narration and audio.
- A viewer that shows a run while it runs.

The agents run on the Claude Agent SDK on the user's PC. Blender EEVEE also runs there.

![Diagram marked "Planned", drawn with dashed outlines. Nine agents each write one typed file. One SceneSpec feeds three engines: Manim, Blender and three.js. Manim and Blender shots become an MP4 film; three.js becomes an interactive web page. For each shot: build, measure, review, then shot done, with a repair path from review back to build of at most 3 rounds.](../docs/assets/fable-5-2/studio-planned.png)

## Chapters in production

1. **Local smoothing and the Kakeya conjecture**
2. **The Exponential Time Hypothesis is false**
3. **Existence of quantum chromodynamics and completions of the Standard Model**

[Production brief](../papers/three-frontiers/README.md) | [Production request](../papers/three-frontiers/prompt.txt)

The film retains these exact original titles. Static full-screen explanations alternate with 3D exploration, LaTeX, rotations and zooms. GPT-6 Astra is the author/auditor model; orchestration and Manim rendering run on the local Windows workstation, with no four-minute ceiling.

**Status:** the full Astra film is not yet rendered. Local Manim preview rendering works, but the latest local Codex startup failed with Windows access denied before its first model response.



## New Film (Argon Google Agent SDK): From Score SDEs to One-Step Consistency

[![Continuous-time Score SDEs, the Probability Flow ODE, and OpenAI Consistency Models rendered in 3D](../docs/showcase/assets/score-sde-consistency.gif)](../docs/showcase/assets/score-sde-consistency.mp4)

[Watch the complete `.mp4` (70.4 s, 720p30)](../docs/showcase/assets/score-sde-consistency.mp4) Â·
[View the contact sheet](../docs/showcase/assets/score-sde-consistency-contact-sheet.png) Â·
[Inspect the Manim source](../examples/argon/score_sde_consistency.py) Â·
[Read the 6-stage Argon ADK production record](../docs/showcase/score-sde-consistency/README.md) Â·
[Production request](../docs/prompts/score-sde-consistency.md)

A sharp bimodal data distribution $p_0(x)=\tfrac12\mathcal{N}(-\mu_0,\sigma_0^2)+\tfrac12\mathcal{N}(+\mu_0,\sigma_0^2)$ melts under the variance-exploding ItÃ´ forward SDE $\mathrm{d}x=\sqrt{2t}\,\mathrm{d}w_t$, merging its two modes at the exact bifurcation time $t^*=\sqrt{\mu_0^2-\sigma_0^2}\approx 1.969$. The score vector field $\nabla_x\log p_t(x)=\bigl(\mu_0\tanh(\mu_0 x/v(t))-x\bigr)/v(t)$ and Tweedie's MMSE denoiser $D(x,t)=x+t^2\nabla_x\log p_t(x)$ point back uphill toward the clean modes. Stripping away half the score drift removes the Brownian jitter to yield the deterministic **Probability Flow ODE** $\mathrm{d}x/\mathrm{d}t=-t\,\nabla_x\log p_t(x)$ with identical marginals $p_t(x)$, and **OpenAI Consistency Models** (Song, Dhariwal, Chen, & Sutskever, ICML 2023) learn the boundary-enforced flow map $f_\theta(x_t,t)=c_{\text{skip}}(t)\,x_t+c_{\text{out}}(t)\,F_\theta(x_t,t)=x_\varepsilon$ so every point along an ODE trajectory leaps to the clean manifold in **1 NFE**.

$$
\mathrm{d}x = -t\,\nabla_x\log p_t(x)\,\mathrm{d}t \quad\Longrightarrow\quad f_\theta(x_t,t)=f_\theta(x_{t'},t')=x_\varepsilon,\qquad c_{\text{skip}}(\varepsilon)=1,\;c_{\text{out}}(\varepsilon)=0.
$$

### How the Argon Google Agent SDK (`google-adk`) pipeline built this film

The [`argon/`](../src/argon/) package ports the six-stage Math-To-Manim reasoning chain to the **Google Agent Development Kit (`google-adk`)** and **`google-genai` SDK** (`gemini-4-argon` / `ArgonClient`):

1. **Six `LlmAgent` specialists** (`argon_intent`, `argon_cartographer`, `argon_curriculum`, `argon_math_director`, `argon_cinematographer`, `argon_composer`) each run as its own `LlmAgent` through an `InMemoryRunner`, one stage at a time.
2. **ADK FunctionTools**: `execute_math_check` verifies algebraic identities, bifurcation thresholds, and skip-connection boundary conditions in a sandboxed AST NumPy evaluator during stage 4; `verify_scene` checks AST syntax, banned imports, and `ThreeDScene` camera discipline (`set_camera_orientation` / `move_camera`) during stage 6.
3. **Strict contract validation & reproducible operator harness**: [`scripts/operate_argon_chain.py`](../scripts/operate_argon_chain.py) validates all six JSON artifacts (`01_intent.json` through `06_scene_spec.json`), runs the ADK tools, renders the 3D scene via Manim, and writes a versioned `manifest.json` under `runs/argon/`.

```bash
pip install -e ".[argon,dev,render]"
math-to-manim-argon doctor
python scripts/operate_argon_chain.py docs/showcase/score-sde-consistency --render -q m
```

---

<a href="../docs/showcase/README.md">
  <picture>
    <source media="(prefers-reduced-motion: reduce)" srcset="docs/showcase/assets/showcase-collage-poster.png" />
    <img src="../docs/showcase/assets/showcase-collage.gif" alt="Six animated examples: Morse theory, the box diagonal, Hopf fibers, parallel transport, polyhedral geometry, and minimal surfaces" width="100%" />
  </picture>
</a>

*Six real renders from the Astra Morse film and the existing showcase. [Explore the films â†’](../docs/showcase/README.md)*

### A question becomes a mathematical world you can move through.

**GPT-6 Astra builds the explanation. Jev challenges every step. Manim makes it visible.**

The primary pipeline now uses the official **Codex SDK**, your **Codex ChatGPT
login**, and `gpt-6-astra` for authors and evidence auditors. Real **TypeSafe Jev
(`jev-1.13.0`)** evaluates each checkpoint through its separate API. Astra develops the
learning brief, verifies the mathematics, directs the visual argument, writes
the scene, and reviews the actual render. Jev reviews are **advisory by default**:
their scores are retained, but do not trigger regeneration or extra investigations.
Strict gates remain available with `--review-mode gated`.

Use `--review-mode off` to skip Jev and its credential requirement while keeping
independent Astra audits. These runs are labeled `astra_only`.
`math-to-manim serve-mcp` now exposes this same Astra chain over MCP.
The [Astra bundle pathway](../docs/ASTRA_BUNDLE.md) distributes the installable
package, locked Codex runtime, completed Quasi-Riemann film and its evidence.
The [OpenAI mathematics in 3D series](../papers/README.md) starts with the Mahler
pilot, *The Shape and Its Shadow*: a completed three-minute cloud render with
independent Astra review of its source and 23 actual frames.
Its completed flagship is the Quasi-Riemann film,
*A Frontier for the Zeros*: bone backgrounds, sculptural zeta landscapes,
phase-winding closeups, and a journey into the manuscript's zero-free frontier.
The 221-second cloud movie is now available at 720p/30 fps with a completed
manifest, matching source and movie hashes, and a successful full-file decode.

### OpenAI Mathematics in 3D

An open film project inspired by the [OpenAI manuscript map](https://github.com/HarleyCoops/math).
Each episode follows one mathematical idea through space: geometry first,
readable LaTeX at the moment it matters, and camera motion that explains.

**Watch [A Frontier for the Zeros](https://github.com/HarleyCoops/Math-To-Manim/releases/download/quasi-riemann-film-2026-10-07/quasi-riemann-720p.mp4).**
The September 30 Quasi-Riemann manuscript reports that zeta and every
Dirichlet L-function have no zeros in `Re(s)>7/8`, with principal poles
allowed. The film explains how the paper's two estimates lead to a
holomorphic continuation of the reciprocal. The full Riemann hypothesis
remains open in the source.

[Explore the series and proposed episodes](../papers/README.md) Â·
[Read the source dossier](../papers/quasi-riemann/source-context.md) Â·
[Cloud film jobs](https://github.com/HarleyCoops/Math-To-Manim/actions/workflows/quasi-riemann-film.yml)

To finish an existing scene without spending additional model credits:

```bash
math-to-manim render-existing runs/astra/<run-id> --candidate runs/astra/<run-id>/attempts/<candidate>.json -q m
```

This local-only path makes **zero Astra or Jev calls**. Manim renders and joins
the animation segments, then extracts review frames. Output is marked
`not_reviewed`, not Jev-approved; previous review records remain unchanged.

[Run the chain](#installation) Â· [How jev works](#astra-and-jev) Â·
[Creation story](#the-morning-of-january-20-2025) Â· [Older films](../docs/showcase/README.md)

## OpenAI Mathematics in 3D: A Frontier for the Zeros

Primes become sculptural zeta landscapes. A loop around a sampled zero winds
once in the image plane. The camera then travels through the manuscript's
comparison estimates and reciprocal-L continuation argument, with LaTeX at
each step and the strict 7/8 frontier kept visible.

**221.03 seconds, rendered on GitHub Actions at 720p/30 fps.** Astra source
audits are retained. The saved scene was rendered with zero model calls and
retains `not_reviewed` status; Jev was off.

[![The numerical zeta landscape and the manuscript's zero-free frontier](../docs/assets/quasi-riemann-film-poster.png)](https://github.com/HarleyCoops/Math-To-Manim/releases/download/quasi-riemann-film-2026-10-07/quasi-riemann-720p.mp4)

[Watch the complete film](https://github.com/HarleyCoops/Math-To-Manim/releases/download/quasi-riemann-film-2026-10-07/quasi-riemann-720p.mp4) Â·
[Get the Astra bundle](https://github.com/HarleyCoops/Math-To-Manim/releases/tag/v2.0.0) Â·
[View the rendered frames](../docs/assets/quasi-riemann-film-contact-sheet.png) Â·
[Read the episode and scope](../papers/quasi-riemann/README.md)

The film illustrates the manuscript's reported result. The full Riemann
hypothesis remains open; this project has not independently verified the
complete proof or Lean artifacts.

## OpenAI Mathematics in 3D: The Shape and Its Shadow

A coral cube reveals its cyan polar octahedron. Eight exact tetrahedra earn the
volume product $32/3$; reciprocal stretches preserve it. The camera then follows
the manuscript's tilted analytic lens, feasible simplices and integrated-volume
argument, flying into the LaTeX terms before returning to the full inequality.

**179.8 seconds, rendered on GitHub Actions at 720p/30 fps.** Codex SDK / GPT-6
Astra authoring and evidence audits; Jev explicitly off for this pilot.

[![An isolated gold tetrahedron explains the octahedron's exact volume](../docs/showcase/assets/mahler-film.gif)](../docs/showcase/assets/mahler-film.mp4)

[Watch the complete movie](../docs/showcase/assets/mahler-film.mp4) Â·
[See the rendered frames](../docs/showcase/assets/mahler-contact-sheet.png) Â·
[Read the episode and review scope](../papers/mahler/README.md) Â·
[Inspect the scene](../papers/mahler/scene.py)

The all-dimensional theorem and reported formalization are attributed manuscript
claims. The film explains the route; it does not independently validate the proof.

## The New Film: Every Orbit Is a Great Circle

A planet's position traces an ellipse, but its velocity traces a circle. Lift
the velocity circles of every orbit with one energy onto a sphere and each one
becomes a great circle through the same two points. An orbit's eccentricity is
the sine of its circle's tilt, a head-on fall toward the star is the circle
through the north pole, and changing an orbit's shape at fixed energy is a
rotation of the sphere.

$$
\vec v=\frac{GM}{h}\,(-\sin\theta,\;e+\cos\theta),\qquad e=\sin\alpha .
$$

Earth's circle tilts 0.96Â°; Halley's comet's tilts 75.3Â°.

**166 seconds, rendered at 1080p and 60 fps.**

[![Velocity circles lift onto a glass sphere and become great circles hinged on two gold points](../docs/showcase/assets/every-orbit-great-circle.gif)](../docs/showcase/assets/every-orbit-great-circle.mp4)

[Watch the full movie](../docs/showcase/assets/every-orbit-great-circle.mp4) Â·
[View the contact sheet](../docs/showcase/assets/every-orbit-great-circle-contact-sheet.png) Â·
[Inspect the Manim source](../examples/mythos/every_orbit_great_circle.py) Â·
[Read the production record](../docs/showcase/every-orbit-great-circle/README.md) Â·
[Production request](../docs/prompts/every-orbit-great-circle.md)

### How it was made

**A Claude session was the model inside the Mythos six-agent chain.** The
Mythos harness builds a prompt for each stage: intent, knowledge map,
curriculum, math dossier, shot list and scene spec. Each prompt holds the stage
charter, the previous stage's JSON and the Cinematic Charter. The session
answered every prompt and then wrote the Manim scene. The harness's own checks
judged each answer: `validate_stage_artifact`, the versioned run manifest and
the static scene checks (AST, LaTeX fragments and charter lint).
[`scripts/operate_mythos_chain.py`](../scripts/operate_mythos_chain.py)
runs the chain this way for any operator. It writes the next stage's exact
prompt, waits for the reply, validates it and records the run.

**The session reviewed its own renders.** Four passes over contact sheets and
full-resolution crops changed the scene. The drawings got larger, the camera
gained a 3Ã— dive into Î±, and a right triangle now shows why
$R^2=d^2+p_0^2$. Three defects that only appear at 1080p were fixed: seams in
the rings, banding in the glows and faceted highlights. The six stage artifacts
are unchanged; each revision and the frame that prompted it is logged in
[`08_review.json`](../docs/showcase/every-orbit-great-circle/08_review.json).

**The lighting is computed in the scene.** Manim's built-in shading is off.
Every frame, the glass sphere's 2,592 faces get key light, a soft sheen and a
faint Fresnel term from the true camera position. The sharp highlight and the
rim glow are smooth layers that face the camera. Each great circle is split
into the arcs in front of the glass and the arcs behind it, so the near half of
the glass veils the far half. Planets move by Kepler's equation, so they speed
up near the star and slow down far from it.

**The numbers are tested.**
[`tests/test_every_orbit_great_circle.py`](../tests/test_every_orbit_great_circle.py)
checks Kepler timing, the velocity circle, equal energy across the family, the
two shared points, the lift to great circles and every angle quoted on screen.
The film was rendered with Manim in parallel animation ranges and joined
without re-encoding. FFprobe and a full FFmpeg decode verified the result. No Astra or
Jev calls were made.

## Morse Theory On A Torus

A horizontal plane rises through an upright torus. The included surface changes
from a disk to a cylinder, then a punctured torus, and finally a closed torus.
Four critical points explain when those changes happen:

$$
M_a=\{p\in T^2:h(p)\le a\},\qquad
\chi(T^2)=m_0-m_1+m_2=1-2+1=0.
$$

The film uses a genuine Morse height with isolated critical points, rather than
the degenerate height of a horizontal donut. The colored object is the surface
below the scanning plane; it is not a volume of water.

**The complete 98-second movie is rendered and stitched at 720p, 30 fps.**

[![Morse theory on a torus â€” selected moments](../docs/showcase/assets/astra-morse-torus.gif)](../docs/showcase/assets/astra-morse-torus.mp4)

[Watch the full movie](../docs/showcase/assets/astra-morse-torus.mp4) Â·
[View the contact sheet](../docs/showcase/assets/astra-morse-torus-contact-sheet.png) Â·
[Inspect the Manim source](../examples/astra/morse_torus.py) Â·
[Read the production record](../docs/showcase/astra-morse-torus/README.md) Â·
[Production request](../docs/prompts/astra-morse-torus.md)

The GIF shows selected moments. The full MP4 decoded without errors and its
resolution, frame rate, and duration were checked with FFprobe. At the user's
request, the final candidate was rendered locally with **no further model/API
calls**. Earlier Jev verdicts are preserved; the final film is **not Jev-approved**.

## Astra And Jev

The diagram below documents the optional **gated** mode. Default advisory mode
records one Jev evaluation per checkpoint and continues without repair loops.

```mermaid
flowchart TD
    Q[Your mathematics or physics question] --> B[Astra: learner and prerequisite brief]
    B --> A1[Astra: evidence audit]
    A1 --> J1{jev: scope and teaching gate}
    J1 -- revise --> B
    J1 -- pass --> M[Astra: mathematical dossier and tool checks]
    M --> A2[Astra: mathematical evidence audit]
    A2 --> J2{Jev: mathematical evidence gate}
    J2 -- revise --> M
    J2 -- pass --> S[Astra: geometry, camera and LaTeX storyboard]
    S --> A3[Astra: storyboard audit]
    A3 --> J3{jev: visual argument and notation gate}
    J3 -- revise --> S
    J3 -- pass --> C[Astra: complete Manim scene]
    C --> V[Static source checks]
    V --> P[Manim: real final-frame execution probe]
    P --> A4[Astra: source and probe audit]
    A4 --> J4{jev: code and storyboard fidelity}
    J4 -- revise --> C
    J4 -- pass --> R[Local Manim render and frame extraction]
    R --> A5[Astra: frame inspection and text observations]
    A5 --> J5{Jev: text observations of rendered frames}
    J5 -- math defect --> M
    J5 -- visual defect --> S
    J5 -- implementation defect --> C
    J5 -- pass --> F[Accepted film, evidence and run manifest]
    classDef author fill:#102c46,stroke:#41d6c3,color:#f2f7ff
    classDef judge fill:#34234c,stroke:#c69aff,color:#f2f7ff
    classDef output fill:#453617,stroke:#ffd166,color:#fff5d6
    class B,M,S,C author
    class J1,J2,J3,J4,J5 judge
    class R,F output
```

| Checkpoint | What Astra produces | What jev must check |
|---|---|---|
| Brief | Learner, prerequisites, definitions, scope and acceptance criteria | Does the proposed explanation answer the question at the right level? |
| Mathematics | Derivations, hypotheses, parametrizations, references and numerical checks | Does the text evidence support explicit domains and documented formula checks? |
| Storyboard | Timed shots, surface geometry, camera moves, color semantics and exact formulas | Do the pictures teach the argument? Can the notation be read? |
| Scene | Complete Python scene | Does the implementation preserve the checked mathematics and shot plan? |
| Render | MP4 and sampled frames | Do Astraâ€™s frame observations support readable formulas and intended geometry? |

Each gate has two parts: a fresh **Astra evidence audit**, followed by a real
**TypeSafe Jev** request. Jev receives the candidate and the audit as text and
returns typed **Score**, **Noul**, and **Choice** answers. It does not receive
images: Astra inspects the rendered frames and supplies explicit observations.

Two focused Score questions require an expected score of at least **3.2/4** and
confidence of **0.65**. Evidence sufficiency must be at least **0.8** and blocking
defect probability at most **0.2**. Astra's unresolved blockers also prevent
approval. Choice routes repairs to the earliest responsible role; uncertain
routing stays at the current stage. Repairs invalidate downstream approvals.

These are initial engineering thresholds, not calibrated correctness guarantees
or formal proofs. Jev evaluates supplied evidence; it does not independently
prove the mathematics. API failures stop the run without an Astra substitute.
See [the Jev contract](../docs/JEV.md) for the exact gates and evidence handling.

The [detailed design map](../docs/JEV_DESIGN_MAP.md) covers 16 artistic and teaching
decisions, from geometric reveals to LaTeX hierarchy and local-to-global camera
movement. Jev can also select focused investigations: check a formula, clarify a definition,
inspect source or frames, or replan camera and label layout. Our CLI executes the
choice through Astra and records concrete recommendations; Jev itself does not
run tools or write prose. Low-confidence selections do not execute.

```mermaid
flowchart LR
    D[Uncertainty or rejected gate] --> J{Jev: choose investigation}
    J --> T[CLI dispatches an allowed Astra tool task]
    T --> E[Specific findings and evidence]
    E --> R[Astra revises candidate]
    R --> G[Fresh audit and Jev gate]
```

```bash
math-to-manim recommend runs/astra/<run-id> --stage render --design --execute
```

### What Jev Decides

| Decision | TypeSafe primitive | What the chain does with it |
|---|---|---|
| Is the checkpoint supported by evidence? | Two `Score` answers plus `Noul` checks | Advance only when the readiness policy passes and Astra has no unresolved blockers |
| Where should a repair start? | `Choice` | Route to brief, mathematics, storyboard or scene; invalidate downstream approvals |
| Which investigation would help? | `Choice` over allowed actions | Dispatch a focused Astra tool session when confidence is sufficient |
| Where can the film improve? | Sixteen independent `Score` questions | Record supported strengths, concrete improvement opportunities and evidence gaps |

The artistic map examines **dramatic questions and geometric reveals**,
**definition order and reading time**, **LaTeX hierarchy and mathematical
integrity**, **symbol-to-geometry links**, **purposeful camera movement and
local-to-global views**, **depth and overlay clearance**, **surface/volume/boundary
distinctions**, **topology changes**, **color semantics**, and **an earned finale**.
Every rubric specifies its evidence, repair action and verification criterion.

Available investigations are `check_math`, `clarify_definitions`, `inspect_scene`,
`inspect_frames`, and `replan_camera`, plus `no_action`. Jev chooses among these;
our CLI executes them through Astra. For example, a camera investigation can
recommend an exact target, zoom and label position, while a definition check can
identify the first unexplained symbol and propose replacement wording. These
written recommendations come from Astra, not from Jev.

A rejected gate may receive one additional investigation and a new Jev decision
on the expanded evidence. Both decisions remain recorded. Mathematical blockers
cannot be overruled by an artistic score. Low-confidence action choices do not
execute, and advisory design scores do not silently change an approved film.
Source changes still require a new render and review.

```bash
# Inspect every decision, evidence requirement and repair mapping offline.
math-to-manim design-map
math-to-manim design-map --stage render

# Ask real Jev to evaluate the design and select a focused investigation.
math-to-manim recommend runs/astra/<run-id> --stage render --design --execute
```

Each live evaluation retains its input, raw TypeSafe response, interpreted
scores and action selection. New calls also retain **HTTP receipts**: UTC time,
endpoint, status and request-body hash, with credentials excluded. Astra tool
traces and recommendations are separate, so model roles remain inspectable.
See the [complete design and optimization map](../docs/JEV_DESIGN_MAP.md) and
[API/evidence contract](../docs/JEV.md).

## Installation

The [Astra bundle](https://github.com/HarleyCoops/Math-To-Manim/releases/tag/v2.0.0)
includes the wheel, source distribution, locked runtime manifests, finished
Quasi-Riemann film, retained scene and checksums. Follow the
[bundle guide](../docs/ASTRA_BUNDLE.md), or install its wheel directly:

```bash
python -m pip install "math-to-manim[astra] @ https://github.com/HarleyCoops/Math-To-Manim/releases/download/v2.0.0/math_to_manim-2.0.0-py3-none-any.whl"
math-to-manim setup
math-to-manim login
math-to-manim doctor --review-mode off
math-to-manim run "Explain a mathematical idea through 3D geometry" -q m --review-mode off
```

This pathway uses Codex ChatGPT login and independent Astra audits. Install
Python 3.10+, Node.js 18+ and npm, plus Manim's system dependencies, FFmpeg
and LaTeX. `setup` installs the locked SDK in a user-writable cache; runs go
under `runs/astra/` in the current working directory. Jev-off mode needs no
TypeSafe credential.

### Render system setup

The Python `render` extra installs Manim; it does not install system TeX tools
or FFmpeg. Manim's default `MathTex`/`Tex` path needs **both `latex` and
`dvisvgm` on PATH**, plus the packages used by its TeX template. Start with
the [official Manim installation guide](https://docs.manim.community/en/stable/installation/uv.html).
Installing the two binaries alone does not prove every formula or template can compile.

**macOS:** a compact system installation is
[Homebrew BasicTeX](https://formulae.brew.sh/cask/basictex). With Homebrew
already installed:

```bash
brew install cairo pkg-config ffmpeg
brew install --cask basictex
# Open a new terminal, or add the MacTeX binary link for this shell:
export PATH="/Library/TeX/texbin:$PATH"
sudo tlmgr update --self
sudo tlmgr install dvisvgm standalone preview varwidth
```

BasicTeX uses TeX Live's package manager. The [TUG tlmgr guide](https://www.tug.org/texlive/tlmgr.html)
explains updates and why system MacTeX installations use `sudo`.
`standalone`, `preview`, and `varwidth` provide the small standalone-document
support; these four additions are a starting point, not Manim's complete
default template package set. Install the additional packages listed in the
Manim guide if its default preamble reports missing files, or use full MacTeX.

For a user-owned installation without `sudo`, follow
[TinyTeX's official instructions](https://yihui.org/tinytex/#installation).
On macOS, `--no-path` avoids the installer's request to modify system PATH:

```bash
curl -sL "https://tinytex.yihui.org/install-bin-unix.sh" | sh -s -- --no-path
export PATH="$HOME/Library/TinyTeX/bin/universal-darwin:$PATH"
tlmgr install dvisvgm standalone preview varwidth
```

Use the actual binary directory beneath `~/Library/TinyTeX/bin` if your
architecture differs. Add it to your shell startup configuration for future
sessions. TinyTeX also needs the Manim template packages described above;
Manim does not automatically install missing TeX packages.

**Windows:** Manim recommends [MiKTeX](https://miktex.org/howto/install-miktex).
Choose its per-user installation, then use MiKTeX Console to install missing
template packages and `dvisvgm`. Install FFmpeg separately using the
[downloads linked by FFmpeg](https://ffmpeg.org/download.html).
Ensure the selected TeX binary directory and FFmpeg binary directory are on
your user PATH and restart PowerShell. Find the actual locations with
`Get-Command latex,dvisvgm,ffmpeg`; a common system MiKTeX location is
`C:\Program Files\MiKTeX\miktex\bin\x64`, but per-user locations differ.
TeX Live and TinyTeX are alternatives; TinyTeX normally installs beneath
`%APPDATA%\TinyTeX` (see its official installation page).

**Linux:** install TeX Live through your distribution package manager.
The [Manim guide](https://docs.manim.community/en/stable/installation/uv.html)
documents full TeX Live packages for Debian/Ubuntu and Fedora. For this
repository's smaller Debian/Ubuntu setup, the existing
[`requirements-system.txt`](../requirements/requirements-system.txt) lists Cairo/Pango build
dependencies, FFmpeg, `dvisvgm`, and the LaTeX/font packages;
[`scripts/bootstrap-render.sh`](../scripts/bootstrap-render.sh) installs that list
and creates a render venv. Review it before running it. Other distributions
need equivalent packages. TinyTeX's Linux installer supports a user-owned
`~/.TinyTeX`; put its binaries or the user-local symlinks on PATH.

Verify from the same terminal and active Python environment used for a run:

```bash
python -m manim --version
ffmpeg -version
latex --version
dvisvgm --version
math-to-manim-mythos doctor
```

Mythos doctor exits nonzero when either TeX binary is missing and explicitly
reports that MathTex/Tex cannot render. For a scene using only plain `Text`
and geometry, `math-to-manim-mythos doctor --no-latex` checks the remaining
requirements while still reporting unavailable TeX rendering. It does not
disable LaTeX inside scenes. Scene generation without `--render` needs no
render toolchain.

If a render reports a named missing executable (such as
`FileNotFoundError: ... 'latex'`), the Mythos harness records an environment
error and stops with **zero model repair calls**. The CLI exits nonzero; API
jobs are marked failed. Inspect `manifest.json` (`render_error`) and the
recorded render log, install/fix PATH, then rerender the saved scene.
Ordinary scene syntax/API errors retain the existing repair loop.

### Install from source

Install Python 3.10+, Node.js 18+, Manim's system dependencies, FFmpeg and LaTeX.
Then, in the repository:

```bash
python -m venv .venv
# Activate .venv with the command for your shell.
pip install -e ".[dev,render]"
npm ci
npx codex login
# Save TYPESAFE_API_KEY=your-key in the git-ignored .env.local file.
math-to-manim doctor
math-to-manim run "Explain a new mathematical or physical idea" -q h
```

The pinned Codex SDK and CLI are **0.156.1**. Astra uses **GPT-6 Astra**; TypeSafe SDK **0.7.2** calls **Jev 1.13.0**.
Use `--effort high`, `xhigh`, or `max`; `high` is the default. `-q h` renders
1080p at 60 fps with Manim's high quality preset. `--max-revisions 6` bounds the
repair loop. `--no-render` stops after the checked scene and produces no film.

```bash
math-to-manim resume runs/astra/<run-id>
math-to-manim runs
```

Astra authentication uses cached Codex login. TypeSafe uses `TYPESAFE_API_KEY`
from the environment or repository `.env.local`. API keys are removed from
child environments. The SDK's built-in read only permission mode applies to
Astra author and audit sessions; the trusted Python harness writes returned artifacts
and launches the local renderer. **Local rendering is not a container security
boundary.** Static checks reduce accidental misuse but do not make arbitrary
Python safe. See [the architecture](../docs/ASTRA_PIPELINE.md).

## Run Artifacts

Each `runs/astra/<run-id>/` records the original request, accepted artifacts,
all candidate attempts, independent reviews, SDK thread IDs, tool traces,
render logs, sampled frames and a completion manifest. SHA-256 hashes bind
reviews to their supplied files. Resume reuses only matching accepted stages
and always rerenders and rechecks the film before completion.

## The Morning Of January 20, 2025

I started Math To Manim on the morning of January 20, 2025, the day
[DeepSeek R1 was released](https://huggingface.co/deepseek-ai/DeepSeek-R1/commit/5a56bdbde75a16bdfbf3a8e9c852be3dfcfb8eef).
GRPO made me wonder how far **recursive self reasoning** could go: could a model
revisit its own argument, discover what it skipped, and explain it better?

The repository was created at 11:04:50 UTC; the
[earliest original commit](https://github.com/HarleyCoops/Math-To-Manim/commit/09a2f22ec02b0374d38373d28f76c5764a1e9a2e)
was authored at 04:24:50 Mountain time, twenty minutes later. That intuition
became a practical loop: discover prerequisites, teach them forward, inspect
the result, and revise. It remains a research hypothesis about learning.

Today's Astra/jev loop repairs artifacts at inference time. **It does not update
model weights.** The separate [RL experiment](../docs/PRIME_INTELLECT_RL.md) and
[visual improvement environment](../environments/m2m2_visual_improvement/README.md)
explore learning across attempts. Neither measured training gains nor recursive
self improvement is claimed here.

[Repository screenshot](../docs/assets/math-to-manim-root.png) Â·
[R1 release screenshot](../docs/assets/deepseek-r1-release.png). Both were captured
September 24, 2026, not on release morning.

## Testing

```bash
python -m pytest
python -m pytest tests/test_astra.py
python -m pytest tests/test_argon.py tests/test_score_sde_consistency.py
```

Offline tests verify gate failures, backward repair, invalidated approvals,
evidence references, credential filtering, source checks and resume behavior.
Live runs have separate manifests; a passing unit suite does not prove that a
film has been generated.

## Provider Pipelines And Films

The provider-specific implementations remain available under their explicit
commands: `math-to-manim-argon` (`m2m-argon`), `math-to-manim-mythos`,
`math-to-manim-sol`, `math-to-manim-grok`, `math-to-manim-glm`, and
`math-to-manim-mimo`. They do not orchestrate the Astra chain. The primary
`math-to-manim` and `m2m` commands run Astra.

The [motion showcase](../docs/showcase/README.md) retains the older films.
Legacy service and pipeline references remain in [the documentation](../docs/).

## License

[MIT](../LICENSE).
