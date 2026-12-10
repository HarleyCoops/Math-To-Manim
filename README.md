# Math-To-Manim

<a href="https://www.star-history.com/?repos=HarleyCoops%2FMath-To-Manim&type=date&legend=top-left">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://api.star-history.com/chart?repos=HarleyCoops/Math-To-Manim&type=date&theme=dark&legend=top-left&sealed_token=EjITEOSI8nKcGNkepdjUHZ8WTRNOw4dKGtyggkiM_yrNBnjxIr00U2Pgt5DqaUF8Qgx4-WIhM4WdOM2ipFiXTXOJxhJU87yp_iOKrGOHkaIBES1Wrpn1f7i_TMd8chdgnaa09DKge1DJ93Hwe4MmjX0YO1PpzSsDF9ebqWr0MDDTnpRzPNbPUvweMI00" />
    <source media="(prefers-color-scheme: light)" srcset="https://api.star-history.com/chart?repos=HarleyCoops/Math-To-Manim&type=date&legend=top-left&sealed_token=EjITEOSI8nKcGNkepdjUHZ8WTRNOw4dKGtyggkiM_yrNBnjxIr00U2Pgt5DqaUF8Qgx4-WIhM4WdOM2ipFiXTXOJxhJU87yp_iOKrGOHkaIBES1Wrpn1f7i_TMd8chdgnaa09DKge1DJ93Hwe4MmjX0YO1PpzSsDF9ebqWr0MDDTnpRzPNbPUvweMI00" />
    <img alt="Star History Chart" src="https://api.star-history.com/chart?repos=HarleyCoops/Math-To-Manim&type=date&legend=top-left&sealed_token=EjITEOSI8nKcGNkepdjUHZ8WTRNOw4dKGtyggkiM_yrNBnjxIr00U2Pgt5DqaUF8Qgx4-WIhM4WdOM2ipFiXTXOJxhJU87yp_iOKrGOHkaIBES1Wrpn1f7i_TMd8chdgnaa09DKge1DJ93Hwe4MmjX0YO1PpzSsDF9ebqWr0MDDTnpRzPNbPUvweMI00" width="100%" />
  </picture>
</a>

## Featured: One Voice on the Cube (film of the symmetric q-stability proof that was checked in Lean 4)

[![Eight scenes from the film, 42 seconds: a cube with a vote of +1 or −1 on each corner and the noise that spreads one corner to all the others; the score S_q as a curve that changes from a cap to a bowl as q grows; a 3D surface over q and ρ for the gap between majority and a dictator, with a flat seam at q = 1; the box of the q = 9 proof cut into 37 slabs; a wall of tiles for the 276,778 leaves of the cover; the 13 Lean statements with the certificates behind them; the credit card](docs/showcase/assets/one-voice-on-the-cube.gif)](https://github.com/HarleyCoops/Math-To-Manim/releases/download/one-voice-on-the-cube-film-2026-12-09/one-voice-on-the-cube-720p.mp4)

> **[Watch the film (720p, 3 min 54 s)](https://github.com/HarleyCoops/Math-To-Manim/releases/download/one-voice-on-the-cube-film-2026-12-09/one-voice-on-the-cube-720p.mp4)** · **[1080p30 master](https://github.com/HarleyCoops/Math-To-Manim/releases/download/one-voice-on-the-cube-film-2026-12-09/one-voice-on-the-cube-1080p30.mp4)** · [Manim source](examples/mythos/one_voice_on_the_cube.py) · [showcase: plan, prompt and run record](docs/showcase/one-voice-on-the-cube/) · [production prompt](papers/symmetric-q-stability/prompt_mythos.txt) · [the Lean repository](https://github.com/google-research/symmetric-q-stability-lean)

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
- [`prompt_mythos.txt`](papers/symmetric-q-stability/prompt_mythos.txt) contains text copied from that repository. That text is under the Apache License 2.0.
- We could not open the arXiv page when we made the film. The film uses the text of the repository only.
- This film is not made or approved by the authors or by Google. If the paper or the repository says something different from what is written here, they are correct and this section is wrong.

![Contact sheet: twelve frames of the film. The cube with the balance rule; the noise kernel on the cube; a dictator inside a sphere; a dictator beside majority after noise; the curve of S_q at q = 9; the plain average E over the corners; the surface over q and ρ; the surface with the equality case; the 37 slabs; the tile wall of the cover; the Lean statements with the certificates; the credit card](docs/showcase/assets/one-voice-on-the-cube-contact-sheet.jpg)

<details>
<summary><b>How the film was made, the seven acts, how to run it, and the known defects</b></summary>

### How the film was made

The film is the first feature made with the Mythos chain in its act-by-act form on Claude Fable 5.2 (`math-to-manim-mythos`, [docs/MYTHOS_PIPELINE.md](docs/MYTHOS_PIPELINE.md)). One prompt went in: the request, the facts about the source, and text copied from the repository. No person wrote or changed scene code.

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

## Featured: The abc Tower (film of the abc statement that Levent Alpöge posted in Lean)

[![Twelve scenes from the film, 41 seconds: 1 + 8 = 9 beats its radical 6; five abc hits as sparks whose height is their quality; the Lean file beside its LaTeX twin; the three lines that define tower; a blue x lifted by one block marked 2^x; three blocks stacked under x; the camera inside 2^2^2^90; the 28 digits of 2^90; the tower with the digit count 3.7 × 10^26; the known triples near the floor of a log-log-log scale; the word sorry in the last line of the file; the end card "Stated in Lean. Announced, not yet public."](docs/showcase/assets/abc-tower-journey.gif)](https://github.com/HarleyCoops/Math-To-Manim/releases/download/abc-tower-journey-film-2026-12-08/abc-tower-journey-720p.mp4)

> **[Watch the film (720p, 11 min 54 s)](https://github.com/HarleyCoops/Math-To-Manim/releases/download/abc-tower-journey-film-2026-12-08/abc-tower-journey-720p.mp4)** · **[1080p60 master](https://github.com/HarleyCoops/Math-To-Manim/releases/download/abc-tower-journey-film-2026-12-08/abc-tower-journey-1080p60.mp4)** · **[Companion paper (PDF, 16 pages)](docs/showcase/abc-tower-journey/paper.pdf)** · **[The Lean statement file (926 bytes)](papers/abc-rationals/AbcInequalityRationals.lean)** · **[Manim source](examples/mythos/abc_tower_journey.py)** · **[Stage artifacts and run record](docs/showcase/abc-tower-journey/README.md)** · **[Production prompt](papers/abc-rationals/prompt_mythos.txt)**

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
- **The Lean file** is from the archive `statements_only.tar.gz` on the author's site: <http://alpo.ge/statements_only.tar.gz>. It holds 41 Lean 4 files that use Mathlib. We keep one of them here, [`AbcInequalityRationals.lean`](papers/abc-rationals/AbcInequalityRationals.lean), without changes, so that you can compare it with the film. The archive has no license file. The file belongs to its authors, and we will remove it if they ask.
- **The abc conjecture** is by D. W. Masser and J. Oesterlé (1985). The record triple $2 + 3^{10} \cdot 109 = 23^5$ was found by E. Reyssat.
- **Reports that we used** for the time of the post and the description of the release: [alphaXiv summary](https://www.alphaxiv.org/abs/2612.abc-vojta-announced-results), [i10x](https://i10x.ai/news/abc-conjecture-proof-claim-claude-levent-alpoge-what-is-out). We did not read the post on X ourselves.
- The film only explains the statement. If the proofs come out and say something different from what is written here, the proofs are correct and this section is wrong.

![Contact sheet: twelve frames of the film. 1 + 8 = 9 against its radical; the five sparks on the quality ruler; the Lean file with its LaTeX twin; the definition of tower; one block under the blue x; three blocks under the blue x; the zoom into 2^2^2^90; the tower of three storeys with 90 on the summit; the digit count 3.7 × 10^26; the triple-log scale; the last line of the file with the word sorry; the end card.](docs/showcase/assets/abc-tower-journey-contact-sheet.jpg)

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

For a positive integer $m$, let $\mathrm{rad}(m)$ be the product of the different primes that divide $m$. The file [`AbcInequalityRationals.lean`](papers/abc-rationals/AbcInequalityRationals.lean) says this, for every natural number $n$:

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

- **The input was one prompt**: the request as it was typed, a short list of facts about the source, the usual art direction (one 3D world, a zoom into every formula), and the Lean file without changes. It is in [`papers/abc-rationals/prompt_mythos.txt`](papers/abc-rationals/prompt_mythos.txt).
- **The six Mythos stages** ran on Claude Fable 5.2 in 29 minutes: `math-to-manim-mythos run --brief-file prompt_mythos.txt --render -q h --companions paper`. The dossier has 43 formulas. The shot list has 221 shots in 18 acts.
- **Codegen** wrote one Manim `ThreeDScene`, `AbcTowerJourney` (1,695 lines). The first attempt stopped at the 900-second model timeout. The second reply was longer than one CLI message, and the harness kept only its last part. The two parts were joined from the session transcript, with no text changed ([`recover_codegen.py`](papers/abc-rationals/recover_codegen.py)). The run was continued from its six stage files ([`resume_mythos.py`](papers/abc-rationals/resume_mythos.py)).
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
- To change this film and not make a new one, edit the files in [`docs/showcase/abc-tower-journey/`](docs/showcase/abc-tower-journey/README.md) and run `python scripts/operate_mythos_chain.py <folder> --render -q l`.

</details>

---

## Featured: The Exact Yamabe Invariant of an Exotic Four-Sphere (`-8√2 π` — Neon 3D film, Lean 4 & live RL trajectory)

[![Twelve scenes from YamabeExoticSphereJourney: opening card Y(X) = -8√2 π ≠ +8√6 π = Y(S⁴); round cyan S⁴ wireframe above zero curvature vs sheared coral-gold exotic sphere X pinned below -35.54; octagonal Kähler–Einstein core S \ D sealed by four glowing emerald and gold torus caps; concentric Kähler–Einstein exhaustion shells K₁ ⊂ K₂ ⊂ K₃ climbing asymptotically toward -8√2 π; three coupled SU(2) bundle rings beside six nonnegative Lichnerowicz–Chern–Weil defect prism bars; three orthogonal parallel triplet arrows slashed by the 3 ≤ 2 SU(2)⁴ Schur–Hölder holonomy contradiction; twin theorem pillars deriving smooth_dimension_four_false and the b₂ = 0 Rosenberg counterexample.](docs/assets/yamabe-exotic-four-sphere/yamabe-exotic-four-sphere.gif)](docs/assets/yamabe-exotic-four-sphere/yamabe-exotic-four-sphere.mp4)

> **[Watch the film (720p30, 65.6 s)](docs/assets/yamabe-exotic-four-sphere/yamabe-exotic-four-sphere.mp4)** · **[Manim `ThreeDScene` (622 lines)](docs/assets/yamabe-exotic-four-sphere/src/yamabe_exotic_four_sphere.py)** · **[Showcase & Run Record](docs/showcase/yamabe-exotic-four-sphere/README.md)** · **[Prime `RewardLedger`](docs/showcase/yamabe-exotic-four-sphere/prime_reward_ledger.json)** · **[HF OpenEnv 3-Turn Trajectory](docs/showcase/yamabe-exotic-four-sphere/hf_openenv_trajectory.jsonl)** · **[Live HF Traces Dataset](https://huggingface.co/datasets/HarleyCooper/math-to-manim-rl-traces)**

On **4–5 December 2026**, OpenAI pushed [*The exact Yamabe invariant of an exotic four-sphere*](https://github.com/openai/math/tree/main/preprints/The-exact-Yamabe-invariant-of-an-exotic-four-sphere-December-4-2026) and its accompanying Lean 4 formalization (`OAI.Yamabe.ExoticSphere` and `OAI.Geometry.SmoothPoincare`) to [`openai/math`](https://github.com/openai/math) (`14ea6ca`). Where standard round $S^4$ has Yamabe invariant $Y(S^4) = +8\sqrt{6}\,\pi \approx +61.562$, the exotic homotopy 4-sphere $X$ (homeomorphic to $S^4$ by Freedman) has exact smooth Yamabe invariant

$$Y(X) = -8\sqrt{2}\,\pi \approx -35.543, \qquad Y(X,[g]) < -8\sqrt{2}\,\pi \quad \forall\,g \ \text{(supremum unattained)}.$$

- **Exhaustion from below ($Y(X) \ge -8\sqrt{2}\,\pi$):** Blowing up $\overline{\mathcal{M}}_{0,5}$ produces a log del Pezzo orbifold $(S,D)$ with 8 boundary curves, $(K_S+D)^2 = 4$, and a complete Kähler–Einstein metric on $S \setminus D$ with $R = -4$ and $\mathrm{Vol} = 8\pi^2 \approx 78.957$. Truncating the 8 ends and sealing 4 base-circle meridians by torus fillings (`DoubleFilling`) drives $\int_{K_j}(R_g^-)^2\,dV_g \to (-4)^2 \cdot 8\pi^2 = 128\pi^2$, pushing $Y(X,[g_j]) \nearrow -8\sqrt{2}\,\pi$.
- **Monopole floor & $3 \le 2$ holonomy contradiction ($Y(X,[g]) < -8\sqrt{2}\,\pi$):** A mod-3 calibrated nonabelian monopole count of $2 \not\equiv 0 \pmod{3}$ forces a monopole $(A,\psi)$ on every smooth metric $g$; completing six nonnegative squares in the twisted Lichnerowicz + Chern–Weil defect identity gives $\frac{3}{32}\int_X (R_g^-)^2\,dV_g - 12\pi^2 \ge 0 \implies \int_X (R_g^-)^2\,dV_g \ge 128\pi^2$. Equality would force a parallel triplet spinor ($\rho = \frac{1}{3}I_3$, yielding **3** independent parallel sections), whereas $SU(2)^4$ Schur orthogonality ($\int_{SU(2)}|\chi|^4 = 2$) and Hölder cap the invariant space at $(2^4)^{1/4} = \mathbf{2}$ — a $3 \le 2$ contradiction that simultaneously disproves **4D Smooth Poincaré** (`smooth_dimension_four_false`) and **Rosenberg's Conjecture** at $b_2(X) = 0$.

**Status & Credit.** All mathematics and Lean theorems belong to OpenAI's Family 381 release in [`openai/math`](https://github.com/openai/math) (Apache 2.0). Lean 4 checks the topological construction, Chern–Weil defect algebra, Schur–Hölder contradiction, and `smooth_dimension_four_false` from stated analytical axioms; external peer review is ongoing. This film (`YamabeExoticSphereJourney`) was built end-to-end through `math-to-manim-neon` with `8/8` `verify_math` checks, `0` repairs, and evaluated across both the Prime Intellect and Hugging Face OpenEnv RL gyms below.

![12-frame contact sheet of YamabeExoticSphereJourney](docs/assets/yamabe-exotic-four-sphere/contact-sheet.png)

---

## Featured: Exotic Four-Spheres (film, paper and Lean file)

[![Ten scenes from the film, 40 seconds: a round wire sphere and a second sphere with a sheared grid; the torus knot T(2,5) drawn on a torus; six columns of Khovanov homology rising over a grid; a lasagna filling inside a ball; a body with four bars and four torus caps; a loop swept into a torus with a mirror copy; the camera inside the fraction tr(G)² / det G; a box spanned by three arrows that goes flat and opens again; a surface of matches with a gold arc; four beads that pass through two gates.](docs/showcase/assets/exotic-four-spheres.gif)](https://github.com/HarleyCoops/EXOTICFOURSPHERE/releases/download/film-2026-12-04/exotic-four-spheres-1080p60.mp4)

> **[Watch the film (1080p60, 7 min 24 s)](https://github.com/HarleyCoops/EXOTICFOURSPHERE/releases/download/film-2026-12-04/exotic-four-spheres-1080p60.mp4)** · **[720p copy](https://github.com/HarleyCoops/EXOTICFOURSPHERE/blob/main/film/exotic-four-spheres-720p.mp4)** · **[Companion paper (PDF, 9 pages)](https://github.com/HarleyCoops/EXOTICFOURSPHERE/blob/main/companion/paper.pdf)** · **[Lean file](https://github.com/HarleyCoops/EXOTICFOURSPHERE/blob/main/companion/Companion.lean)** · **[Manim source](https://github.com/HarleyCoops/EXOTICFOURSPHERE/blob/main/production/mythos_scene.py)** · **[Repository with the full record](https://github.com/HarleyCoops/EXOTICFOURSPHERE)**

The smooth four-dimensional Poincaré conjecture says that a closed smooth 4-manifold with the homotopy type of S⁴ is diffeomorphic to S⁴.
On 4 December 2026 OpenAI released a preprint that says the conjecture is **false**. It builds homotopy 4-spheres from two knots. Inside each one, a single torus gives infinitely many independent classes in an invariant made from Khovanov homology. The standard S⁴ has only one such class.
This 7-minute film shows that argument in one continuous 3D world with nine stations. The run also wrote a 9-page paper and a Lean file that prove the elementary mathematics on screen. The film was made on the same day as the preprint.

**The result is a claim. It is not confirmed.** The preprint is not refereed, and it has no Lean proof. The film says so in its first act and in its last act. The Lean file here checks elementary algebra only.

**Credit.** All of the mathematics is from [*Exotic four-spheres detected by Khovanov homology*](https://github.com/openai/math/tree/main/preprints/Exotic-four-spheres-detected-by-Khovanov-homology-December-4-2026) by OpenAI, in [openai/math](https://github.com/openai/math) (Apache 2.0). The film, the companion paper and the Lean file only explain that preprint. The film has its own repository, [HarleyCoops/EXOTICFOURSPHERE](https://github.com/HarleyCoops/EXOTICFOURSPHERE), which holds the source paper, the companions and the full run record.

![Contact sheet: twelve frames of the film. The two spheres; the knot T(2,5); the six columns of its Khovanov homology; the Euler characteristic with the cancelling pair in red; the lasagna filling; the construction with four caps; the torus pair; the zoom into tr(G)² / det G; the Vandermonde box; the four polygons with eleven slot tori; the surface of matches with a formal arc; the powers of t₀ after the two injections.](docs/showcase/assets/exotic-four-spheres-contact-sheet.jpg)

---

## Featured: No Room Left Standing (film and paper)

[![Ten scenes from the film, 40 seconds: the question "must every operator keep a closed room?"; a nilpotent staircase e → te → … → 0; D copies of the staircase side by side; the tool set I₁(S) as a disc of points; the estimate ‖p_A(X) − p_A(Y)‖ ≤ L‖X − Y‖ over a row of slots; an invariant room drawn as a slab with an arrow that cannot leave it; Reach paying at least half of μ on each good path; the final inequality stack inside a giant zero; Re⟨q(T)ξ, ζ⟩; the end card ¬ISP.](docs/showcase/assets/no-room-left-standing.gif)](https://github.com/HarleyCoops/Math-To-Manim/releases/download/no-room-left-standing-film-2026-12-03/no-room-left-standing-720p.mp4)

> **[Watch the film (720p, 12 min 55 s)](https://github.com/HarleyCoops/Math-To-Manim/releases/download/no-room-left-standing-film-2026-12-03/no-room-left-standing-720p.mp4)** · **[1080p60 master](https://github.com/HarleyCoops/Math-To-Manim/releases/download/no-room-left-standing-film-2026-12-03/no-room-left-standing-1080p60.mp4)** · **[Companion paper (PDF, 18 pages)](docs/showcase/no-room-left-standing/paper.pdf)** · **[Manim source](examples/mythos/no_room_left_standing.py)** · **[Stage artifacts and run record](docs/showcase/no-room-left-standing/README.md)**

Take a bounded operator T on a Hilbert space. A *closed invariant subspace* is a room that T never leaves: if a vector starts in the room, T keeps it there.
In finite dimensions every operator has such a room, because it has an eigenvector. The invariant subspace problem asks if this is also true on ℓ², the infinite-dimensional space. The question was open for decades.
In November 2026 an internal Claude research model answered **no**. It built one operator T on ℓ², with ‖T‖ ≤ 1, whose only closed invariant subspaces are {0} and ℓ².
This 13-minute film explains that construction in one continuous 3D world with 19 acts. The run also wrote an 18-page companion paper that writes out every step of the proof.

**Credit.** The theorem, the proof and the Lean formalization are from [*A counterexample to the invariant subspace problem on ℓ²*](https://github.com/anthropics/formal-math/blob/6bb031d7ecd6f25331359cd20e5d4333f389da9b/isp-hilbert-spaces/paper.pdf) by Claude (Anthropic), in [anthropics/formal-math](https://github.com/anthropics/formal-math/tree/main/isp-hilbert-spaces) (Apache 2.0). Anthropic researchers read and confirmed its argument. The film and the companion paper here only explain that result.

![Contact sheet: twelve frames of the film, from the opening question to the end card ¬ISP.](docs/showcase/assets/no-room-left-standing-contact-sheet.png)

---

## Featured: The Mix That Cannot Kill a Pole (film, paper and Lean file)

[![Ten scenes from the film, 40 seconds: two copies slide right by log 2 and log 4; three weighted curves merge into the curve D; a coral spiral grows along its axis; three arrows −1, 3q and −2q² are laid head to tail and do not close; a larger ivory spiral grows around the coral one; the camera dives into 1/2 < |q| < 1; a flat annulus winds up into a three-turn ribbon; two red rods rise through the ribbon and touch only its edges; the surface |m(s)| rises from the floor of the strip; the camera pulls back until five stations stand in one row.](docs/showcase/assets/pole-survives-the-mix.gif)](docs/showcase/assets/pole-survives-the-mix.mp4)

> **[Watch the film (720p, 264 s)](docs/showcase/assets/pole-survives-the-mix.mp4)** · **[Paper (PDF)](docs/showcase/pole-survives-the-mix/paper.pdf)** · **[Lean file](docs/showcase/pole-survives-the-mix/DelayedPoleSurvival.lean)** · **[Manim source](examples/mythos/pole_survives_the_mix.py)** · **[Stage artifacts and run record](docs/showcase/pole-survives-the-mix/README.md)**

Take a curve g. Make three copies. Delay two of them by log 2 and log 4. Add the copies with weights −1, 3 and −2.
The weights sum to zero, so the mix cancels things. It does not cancel a pole of the transform of g that lies inside the critical strip 0 < Re s < 1.
This 4-minute film shows why, in one continuous 3D world with five stations. The run also wrote an 11-page paper and a Lean file that prove the same statement.
**Credit.** The question and the mathematics are Lee Crossley's. All credit goes to his Lean file [`DelayedPole.lean`](https://github.com/leecrossley/prime-window-rh-criterion/blob/main/results/dirichlet-window-transfer/DelayedPole.lean) in [prime-window-rh-criterion](https://github.com/leecrossley/prime-window-rh-criterion). The film, the paper and the Lean file here only explain his result.
His result is one step of a conditional criterion. It is not a proof of the Riemann hypothesis.

![Collage of twelve frames from the film: the title; three delayed and weighted copies that merge into one curve D(u); the spiral tone of the first zeta zero and its floor shadow; the larger ivory spiral that the mix returns; the headline "A delay becomes a multiplication"; the camera inside the factor (1 − q); a gold circle that shrinks between the circles |q| = 1 and |q| = 1/2; the two kill points on those circles; the strip wound into a ribbon with two red rods; the surface |m(s)| over the strip; the residue rule on the floor; the five stations in one row with the end card.](docs/showcase/assets/pole-survives-the-mix-contact-sheet.png)

---

## The wall: 20 earlier films

Math-To-Manim turns frontier mathematics into verified 3D Manim and Blender films in a single CLI call.
The three films above are the newest ones. These are 20 of the films that came before them.

[![Animated wall of 20 earlier films in a grid of 4 columns and 5 rows, each tile an 8-second loop: 01 Chaining Theta Lifts to the Critical Line; 02 Base 12 Computer; 03 From Score SDEs to One-Step Consistency; 04 Every Orbit Is a Great Circle; 05 Morse Theory on a Torus; 06 The Shape and Its Shadow; 07 The Third Side; 08 Every Dial Has a Loose Switch; 09 The Traitor Axis; 10 Exceptional-point monodromy; 11 The Valley; 12 Vortex; 13 The Associate Family; 14 Holonomy; 15 The Last Day; 16 QED in Minkowski Spacetime; 17 Hopf Fibration; 18 Lorenz Attractor; 19 Rhombicosidodecahedron; 20 Area of a Circle.](docs/showcase/assets/gif-wall.gif)](docs/SHOWCASE.md)

- **01** [Chaining Theta Lifts to the Critical Line](https://github.com/HarleyCoops/Math-To-Manim/releases/download/riemann-hypothesis-film-2026-11-20/riemann-hypothesis-2026.mp4) · **02** [Base 12 Computer](docs/assets/base12-computer/base12-computer-journey.mp4) · **03** [From Score SDEs to One-Step Consistency](docs/showcase/assets/score-sde-consistency.mp4) · **04** [Every Orbit Is a Great Circle](docs/showcase/assets/every-orbit-great-circle.mp4)
- **05** [Morse Theory on a Torus](docs/showcase/assets/astra-morse-torus.mp4) · **06** [The Shape and Its Shadow](docs/showcase/assets/mahler-film.mp4) · **07** [The Third Side](docs/showcase/assets/the-third-side.mp4) · **08** [Every Dial Has a Loose Switch](docs/assets/loose-switch/loose-switch-journey.gif)
- **09** [The Traitor Axis](docs/showcase/assets/traitor-axis.gif) · **10** [Exceptional-point monodromy](docs/showcase/assets/exceptional-point-monodromy.gif) · **11** [The Valley](docs/showcase/assets/the-valley.gif) · **12** [Vortex](docs/showcase/assets/vortex-leapfrog.gif)
- **13** [The Associate Family](docs/showcase/assets/associate-family-riso.gif) · **14** [Holonomy](docs/showcase/assets/blueprint-holonomy.gif) · **15** [The Last Day](docs/showcase/assets/the-last-day.gif) · **16** [QED in Minkowski Spacetime](docs/showcase/assets/qed-minkowski-epic-3d.gif)
- **17** [Hopf Fibration](docs/showcase/assets/hopf-fibration.gif) · **18** [Lorenz Attractor](docs/showcase/assets/lorenz-attractor.gif) · **19** [Rhombicosidodecahedron](docs/showcase/assets/rhombicosidodecahedron.gif) · **20** [Area of a Circle](docs/showcase/assets/circle-area-3d-unwrapped.gif)

The numbers are the tile numbers. A link opens the full MP4, or the full GIF when the repo has no MP4.
Also in the archive: [Altermagnetism](docs/showcase/assets/studio-altermagnetism.mp4), [Unit Distance Disproof](docs/showcase/assets/studio-unit-distance.mp4) and [A Frontier for the Zeros](https://github.com/HarleyCoops/Math-To-Manim/releases/download/quasi-riemann-film-2026-10-07/quasi-riemann-720p.mp4).

The newer films come from separate model silos under `src/`: Claude Fable 5.2 and Claude Opus 5.5 (`mythos`, `studio`), Gemini 4 Neon (`neon`), Gemini 4 Argon (`argon`), and GPT-6 Astra with Jev (`astra`).
See **[docs/SHOWCASE.md](docs/SHOWCASE.md)** for the complete archive of films, Studio Blender+Manim comparisons, Mythos MCP docs, and installation guides.
To rebuild the wall from the GIFs in the repo, run `python scripts/build_gif_wall.py`.

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/HarleyCoops/Math-To-Manim/blob/main/notebooks/math_to_manim_neon_colab.ipynb)
[![Playable Gallery](https://img.shields.io/badge/Playable%20Gallery-GitHub%20Pages-38bdf8?logo=github)](https://harleycoops.github.io/Math-To-Manim/)
[![HF OpenEnv Space](https://img.shields.io/badge/HF%20OpenEnv-math--to--manim--openenv-34d399?logo=huggingface)](https://huggingface.co/spaces/HarleyCooper/math-to-manim-openenv)
[![HF RL Traces](https://img.shields.io/badge/HF%20Datasets-math--to--manim--rl--traces-eab308?logo=huggingface)](https://huggingface.co/datasets/HarleyCooper/math-to-manim-rl-traces)
[![License: MIT](https://img.shields.io/badge/License-MIT-34d399.svg)](LICENSE)

---

## Pipelines, M2M Studio (Blender + Manim), and Visual RL Gyms

![Math-To-Manim End-to-End Architecture: Gemini 4 Neon single-call pipeline, M2M Studio Blender EEVEE + Manim dual-engine renderer, and Prime Intellect + Hugging Face OpenEnv RL silos.](docs/showcase/assets/pipeline-overview.png)

```mermaid
flowchart LR
    P["Paper / Theorem / Question"] --> NEON["Gemini 4 Neon (src/neon/)\nInteractions API + verify_math + check_scene"]
    P --> PRIME_GEN["Prime Silo (src/prime/)\napi.pinference.ai + Prime Sandboxes"]
    P --> STUDIO["M2M Studio (src/studio/)\nDirector -> SceneSpec -> Safe Expr AST"]
    P --> ASTRA["Astra + TypeSafe Jev (src/astra/)\nGPT-6 Astra + jev-1.13.0"]

    NEON --> MANIM["Manim 3D Render + Episode Export\n06_scene_spec.json + rl_episode.json"]
    PRIME_GEN --> MANIM
    STUDIO --> DUAL["Dual-Engine Render (convert.py)\nBlender EEVEE 3D + Manim LaTeX HUD"]
    ASTRA --> FILM["Verified Film + Run Manifest"]
    DUAL --> FILM
    MANIM --> FILM

    MANIM --> PRIME["Prime Model Factory (prime >= 0.32.0)\nVisualImprovementEnv + Sandboxes + train deploy"]
    PRIME --> PRIME_GEN
    MANIM --> HF["100% Hugging Face RL Silo\nOpenEnv Space + TRL GRPO + Trackio"]
```

### 1. Gemini 4 Neon Single-Call Pipeline (`src/neon/` · `math-to-manim-neon`)

`math-to-manim-neon` replaces six sequential JSON-handoff stages with **one stateful Gemini 4 Interactions API loop** (`google-genai >= 3.5.0`) backed by sandboxed math verification (`verify_math`), static 3D camera checks (`check_scene`), secret-scrubbed Manim rendering, zero-output-token **Decisions API** visual audits (`gemini-decision-1`), and dual RL export (`rl_episode.json`):

```bash
# Check Gemini 4 SDK, Interactions/Decisions APIs, Manim, FFmpeg, Tesseract, Prime & HF auth
math-to-manim-neon doctor

# Plan, verify_math, check_scene, render 1080p60, run Decisions visual audit, export RL & publish
math-to-manim-neon run "Explain the exact Yamabe invariant Y(X) = -8*sqrt(2)*pi" \
  --render -q h --thinking-level high --audit --export-rl both --publish --slug yamabe-exotic-four-sphere

# Export existing Neon runs into Prime Intellect and Hugging Face RL datasets
math-to-manim-neon rl export --target both --output runs/neon_rl_exports \
  --hf-repo-id HarleyCooper/math-to-manim-neon-rl --push-hf
```

### 2. M2M Studio: Dual-Engine Blender EEVEE + Manim (`src/studio/` · `math-to-manim-studio`)

Studio compiles natural-language mathematical questions into a typed `SceneSpec` where **Blender EEVEE** renders physically lit 3D geometry and **Manim** renders crisp title cards and LaTeX HUD equation overlays from the **exact same unified camera** (`src/studio/spec/convert.py`). All surface and curve formulas (`0.3 * (x**2 - y**2)`) are evaluated through an AST arithmetic/function allowlist (`src/studio/spec/expr.py`), so a `SceneSpec` **cannot execute arbitrary Python code**.

| Stage | Artifact | What runs |
|---|---|---|
| `1. directing` | `brief.json` | Director agent extracts the core answer, exact equations, and pedagogical beats. |
| `2. speccing` | `scenespec.json` + `trace.jsonl` | Spec Author writes typed 3D & card shots within budget (`<= 1280x720`, `30 fps`, `60 s`); validator loops up to 3 attempts. |
| `3. rendering` | `film.mp4` + `contact_sheet.png` | Blender EEVEE renders 3D shots, Manim renders cards & LaTeX overlays, frame metrics verify layout, and FFmpeg joins segments. |

```bash
# Verify Blender EEVEE, Manim, FFmpeg, and benchmark seconds-per-frame into runs/studio/env.lock.json
math-to-manim-studio doctor

# Render a complete dual-engine Blender + Manim film from one question (or --offline with zero model calls)
math-to-manim-studio run "What is altermagnetism? How can zero net magnetization still split spin bands?"
math-to-manim-studio run "offline rehearsal" --offline

# Render a single SceneSpec shot side-by-side in Manim and Blender EEVEE from the identical camera
math-to-manim-studio compare src/studio/examples/lattice.json --shot lattice
```

![One SceneSpec shot rendered twice from the identical camera — Left: Manim; Right: Blender EEVEE.](docs/assets/fable-5-2/studio-engines.png)

![Seven-shot Studio contact sheet for Altermagnetism (37 s): Blender EEVEE crystal lattices and d-wave spin-splitting saddle surfaces paired with Manim LaTeX overlays.](docs/assets/fable-5-2/studio-altermagnetism-contact-sheet.png)

Watch the full Studio films: **[Altermagnetism (37 s)](docs/showcase/assets/studio-altermagnetism.mp4)** · **[Unit Distance Disproof (39 s)](docs/showcase/assets/studio-unit-distance.mp4)**.

### 3. Render-Grounded Visual RL Gyms: Prime Intellect & 100% Hugging Face Silo

Can an open coding policy learn to diagnose and repair visual crowding, margin clipping, weak camera focus, and temporal text collisions **without reward-hacking by deleting the math**? Math-To-Manim ships **two independent, secret-scrubbed RL environments** evaluated live on the Yamabe exotic four-sphere task (`yamabe_exotic_invariant.compound_crowding`):

![Live Visual RL Trajectory on the Exact Yamabe Invariant of an Exotic Four-Sphere: real Manim degraded vs repaired renders, Prime Intellect Tesseract OCR RewardLedger bars, and 3-turn Hugging Face OpenEnv convergence curve.](docs/showcase/assets/yamabe-rl-trajectory.png)

| Turn / Policy Arm | Action Scope | Prime Intellect (`Verifiers` + Manim + OCR) | 100% Hugging Face Silo (`OpenEnv` + `Trackio`) | What Happened |
|---|---|---|---|---|
| **Reference Turn 1 · Exploit** | `code_only` (comments only) | **`0.0000`** (`eligible=False`, `('loss','loss')`) | **`0.0000`** (`eligible=False`) | Stuffed keywords into `# comments` on a blank frame; blocked by Tesseract OCR & AST mobject gates. |
| **Reference Turn 2 · Partial** | `code_only` | **`0.5204`** (`eligible=True`, `('tie','tie')`) | **`0.5437`** (`F=0.50, L=0.62, C=0.50`) | Added `FadeOut(title)` and trimmed decoys, leaving `SceneSpec` title & zoom unpatched. |
| **Reference Turn 3 · Repair** | `spec_and_code` | **`0.6765`** (`eligible=True`, `('win','win')`) | **`0.9513`** (`F=0.97, L=0.95, C=0.93`) | Patched `scene_spec` + Manim code; OCR readable fraction jumped **`0.25 -> 0.85`** with **`0.000`** clipping. |
| **Live `Qwen/Qwen3-Coder-Next`** | 2-turn `spec_and_code` | **`0.0000` $\to$ `0.6784`** (`('win','win')`) | **`0.0000` $\to$ `0.9513`** (self-repaired) | Turn 1 hit our trace-hardened `\approx` control-char LaTeX guard; Turn 2 fixed raw strings & won real Manim + OCR! |
| **Live `Qwen/Qwen4-35B-A3B`** | 2-turn `spec_and_code` | **`0.6799`** (`eligible=True`, `('win','win')`) | **`0.0000` $\to$ `0.9513`** (converged) | Dec 3, 2026 MoE model self-repaired on Turn 2 and achieved highest real Manim + OCR `RewardLedger` score ([`qwen_live_traces.jsonl`](docs/showcase/yamabe-exotic-four-sphere/qwen_live_traces.jsonl)). |

#### Run Silo A — Prime Intellect Model Factory (`src/prime/` · [`docs/PRIME_INTELLECT_RL.md`](docs/PRIME_INTELLECT_RL.md) · [`environments/m2m2_visual_improvement/README.md`](environments/m2m2_visual_improvement/README.md))

Runs a closed-loop **Model Factory** (`prime >= 0.32.0`) flywheel: `math-to-manim-prime` (`src/prime/`) generates films via **Prime Inference** (`https://api.pinference.ai/api/v1`) and ephemeral **Prime Sandboxes** microVMs (`prime-sandboxes`), exports native **Prime Traces** (`prime traces upload`), trains policies on `VisualImprovementEnv` (`verifiers` v1 Hub component with `TesseractOcrEngine` + `typesafe-ai/jev` text-telemetry `/v1/evaluations`), and deploys RL checkpoints straight back to Prime Inference (`prime train deploy`):

```bash
# 1. Authenticate Prime CLI (>= 0.32.0) and run the Prime generation silo
prime login
math-to-manim-prime doctor
math-to-manim-prime run "Explain Hopf linked tori" --backend offline --render -q l
math-to-manim-prime run "Explain Y(X) = -8*sqrt(2)*pi" --model deepseek/deepseek-v4-pro --render --runtime sandbox --eval

# 2. Model Factory closed loop: preflight -> push v1 Hub env -> hosted sandbox eval -> RL train -> deploy checkpoint
python scripts/prime_factory_pipeline.py preflight --run-id prime-factory --allow-dirty
python scripts/prime_factory_pipeline.py push-env --run-id prime-factory --allow-dirty
python scripts/prime_factory_pipeline.py eval-hosted --run-id prime-factory --allow-dirty
python scripts/prime_factory_pipeline.py train --config configs/prime_factory/m2m2-factory-rl-smoke.toml --run-id prime-factory --allow-dirty
python scripts/prime_factory_pipeline.py deploy-checkpoint --train-run-id <RUN_ID> --step 5 --run-id prime-factory --allow-dirty
```

#### Run Silo B — 100% Hugging Face Silo ([`docs/HUGGINGFACE_RL.md`](docs/HUGGINGFACE_RL.md) · [`environments/hf_manim_openenv/README.md`](environments/hf_manim_openenv/README.md))

Keeps datasets, live multi-turn `OpenEnv` rollouts (`/ws`, `/reset`, `/step`), `TRL` `GRPOTrainer` jobs, and `Trackio` telemetry **entirely inside Hugging Face**:
- **OpenEnv Docker Space:** [`HarleyCooper/math-to-manim-openenv`](https://huggingface.co/spaces/HarleyCooper/math-to-manim-openenv)
- **Neon RL Tasks Dataset:** [`HarleyCooper/math-to-manim-neon-rl`](https://huggingface.co/datasets/HarleyCooper/math-to-manim-neon-rl)
- **Live Rollout Traces Dataset:** [`HarleyCooper/math-to-manim-rl-traces`](https://huggingface.co/datasets/HarleyCooper/math-to-manim-rl-traces)

```bash
# Local 3-turn OpenEnv smoke + reproduce the full Yamabe Prime & HF RL trajectory
python scripts/hf_visual_experiment.py smoke --run-id hf-local-smoke --allow-dirty
python scripts/run_yamabe_rl_trajectory.py --push-hf

# Push dataset & Docker Space, then launch cloud GPU GRPO training on Hugging Face Jobs
python scripts/hf_visual_experiment.py push-dataset --run-id hf-live --allow-dirty
python scripts/hf_visual_experiment.py push-space --run-id hf-live --allow-dirty
python scripts/hf_visual_experiment.py train --mode hf-jobs --config configs/hf_rl/m2m2-hf-grpo-smoke.yaml --run-id hf-live --allow-dirty
```

---

### 4. The Mythos chain on Claude Fable 5.2, act by act (`src/mythos/` · `math-to-manim-mythos`)

One prompt in, one 3D film out. Six reasoning stages write the plan. Then each act of the film has its own coder: an agent session that writes the act, renders a draft, looks at the frames and corrects the act. The acts render in parallel and ffmpeg joins them. Full description: **[docs/MYTHOS_PIPELINE.md](docs/MYTHOS_PIPELINE.md)**.

```
intent → cartographer → curriculum → math-director → cinematographer → scene-composer
       → act coders (Read, Write, Edit, render_draft, extract_frames) → assemble → verify
       → render each act → join → [paper] → [lean]
```

```bash
# Preflight: Claude CLI login, Manim, TeX, ffmpeg
math-to-manim-mythos doctor --ping

# Prompt in, film out (1080p, 30 fps; budget: 240 s and 8 acts unless you change it)
math-to-manim-mythos run --brief-file prompt.txt --render -q h --fps 30

# Continue a run that stopped: finished stages, acts and rendered acts are reused
math-to-manim-mythos run --resume <run id> --render -q h --fps 30
```

- **Model:** `claude-fable-5-2` for each stage and each act coder; fallbacks `claude-opus-5-5`, `claude-sonnet-5-5`.
- **Stages:** each stage gets the prompt, all earlier artifacts and the film budget. Stage calls have no tools.
- **Tool calling:** the act coders have five tools and work in their act folder only. The harness checks each act again itself (contract, LaTeX, a fresh draft, duration, non-empty frames).
- **Repair:** one act at a time. An act that no coder can finish becomes a marked fallback act, so the film is always complete.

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

- Updated here: both the Prime Intellect visual-improvement gym ([`environments/m2m2_visual_improvement/README.md`](environments/m2m2_visual_improvement/README.md), [`docs/PRIME_INTELLECT_RL.md`](docs/PRIME_INTELLECT_RL.md)) and the 100% Hugging Face OpenEnv + TRL GRPO + Trackio silo ([`environments/hf_manim_openenv/README.md`](environments/hf_manim_openenv/README.md), [`docs/HUGGINGFACE_RL.md`](docs/HUGGINGFACE_RL.md)), alongside Mythos trace capture (`src/mythos/trace.py`) and the motion profile (`--profile motion`).
- This Khovanov run adds seven prompt and reply pairs on a hard paper ([`production/prompts/`](https://github.com/HarleyCoops/EXOTICFOURSPHERE/tree/main/production/prompts)), a scene that renders with the harness verdict, a list of seven visual defects with their corrections, and a Lean file as a reward that needs no judge; the companion Family 381 Yamabe run above executes the full multi-turn RL trajectory end-to-end.
- Studio (`src/studio/`) complements Manim RL because a policy that writes a typed `SceneSpec` cannot execute arbitrary code, invalid fields are rejected before rendering, and Blender EEVEE + Manim render individual shots in seconds.

The full section is [The RL experiment and M2M Studio](https://github.com/HarleyCoops/EXOTICFOURSPHERE#the-rl-experiment-and-m2m-studio).

---

## No Room Left Standing: how it was made and the paper

### How it was made

- The input was one prompt: "Explain this new paper … make it epic", with the source paper's LaTeX attached without changes and the usual art direction (one 3D world, a zoom into every formula). The prompt is in [`docs/showcase/no-room-left-standing/prompt.txt`](docs/showcase/no-room-left-standing/prompt.txt).
- One CLI call ran the six Mythos stages and codegen on Claude Fable 5.2: `m2m run --brief-file prompt.txt --render -q h --companions paper`. The stages took 39 minutes. The shot list has 279 shots in 19 acts.
- Codegen wrote one Manim `ThreeDScene`, `NoRoomLeftJourney` (1,788 lines). It passed the static checks on the first attempt.
- The first render stopped at the 60-minute limit, after 385 animations. A second render with no limit finished all 627 animations at 1920 × 1080, 60 fps, in about 70 minutes. The film is 774.8 seconds long. The GIF at the top of this page is 40 seconds of it.
- The paper companion did not build at first: MiKTeX had no `amsart.cls`, and the repair stage added a fallback that LaTeX cannot compile. After `amscls` was installed, the repaired `paper.tex` built with pdflatex, unchanged.
- The film has no narration. No independent reviewer checked the film or the companion paper.

### The construction, in the companion paper

![Three pages of the companion paper. Page 8: the action of S on the basis g_ij, where S moves down a column and jumps across the thread with the factor ε; the isolator lemma W± ≈ x²E±; the step theorem with Reach and Split. Page 13: the budget of the final inequality as a bar, remainder ≥ ¼μ − δ_N; why the finite levels do not contradict the theorem. Page 14: the worked numerical example, τ₁ ≤ 1/192, μ₁ = 1/8, and the size of level 2.](docs/showcase/assets/no-room-left-standing-paper-pages.png)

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

## The Mix That Cannot Kill a Pole: how it was made, the paper and the Lean file

### How it was made

- The input was Lee Crossley's question, with his [`DelayedPole.lean`](https://github.com/leecrossley/prime-window-rh-criterion/blob/main/results/dirichlet-window-transfer/DelayedPole.lean) as context. The art direction was: one 3D world, and a zoom into every formula.
- A Claude Fable 5.2 session answered the six Mythos stages and codegen through `scripts/operate_mythos_chain.py`. The harness validated each reply.
- The chain wrote one Manim `ThreeDScene`, `PoleSurvivesTheMixJourney` (844 lines). The static check rejected the first version: six `\tfrac12` fragments had no braces.
- The harness rendered 187 animations at 1920 × 1080, 60 fps, in 891 seconds. The film is 264 seconds long. The GIF at the top of this page is 40 seconds of it.
- Two new companion stages wrote the paper and the Lean file ([`docs/MYTHOS_COMPANIONS.md`](docs/MYTHOS_COMPANIONS.md)). The harness compiled the paper with pdflatex and checked the Lean file with Lean 4.33.1 and Mathlib.
- The film has no narration. No independent reviewer checked the film or the paper.

### The calculation, in the paper

![Three pages of the paper. Page 4: exponentials are eigenfunctions of the mix; the zero set of the symbol, s = 2πik/log 2 or s = 1 + 2πik/log 2; sharp bounds on vertical lines. Page 5: a graph of |m(1/2 + it)| that oscillates between 0.1213 and 4.1213, with the first three zeta zeros marked; the lemma on an analytic multiplier and a simple pole. Page 9: the worked example at the first zeta zero, with a table of q, 1 − q, 2q − 1, m and the residues.](docs/showcase/assets/pole-survives-the-mix-paper-pages.png)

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

The file [`DelayedPoleSurvival.lean`](docs/showcase/pole-survives-the-mix/DelayedPoleSurvival.lean) imports only Mathlib. It has no `sorry`. Its theorems use the axioms `propext`, `Classical.choice` and `Quot.sound` only.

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
The numbers of the scene are tested in [`tests/test_pole_survives_the_mix.py`](tests/test_pole_survives_the_mix.py).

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
    - **Prime Intellect RL Gym (`harleycooper/math-to-manim-visual-improvement`):** [`docs/PRIME_INTELLECT_RL.md`](docs/PRIME_INTELLECT_RL.md) · [`environments/m2m2_visual_improvement/README.md`](environments/m2m2_visual_improvement/README.md)
    - **100% Hugging Face Silo RL (OpenEnv + Datasets + Trackio + TRL GRPO):** [`docs/HUGGINGFACE_RL.md`](docs/HUGGINGFACE_RL.md) · [`environments/hf_manim_openenv/README.md`](environments/hf_manim_openenv/README.md)
  - `publish_film`: writes showcase assets and production logs (`01_neon_plan.json`, `06_scene_spec.json`, `tool_calls.jsonl`, `validation.json`, `visual_audit.json`, `rl_episode.json`, `manifest.json`).
- **This film:** `RiemannThetaLiftJourney` (421 lines) passed all 5 `verify_math` checks and `check_scene` with **0 repairs** (`outcome: film_published`).

![12-frame contact sheet of Chaining Theta Lifts to the Critical Line](docs/assets/riemann-hypothesis-2026/contact-sheet.png)

---

## Featured: Base 12 Computer — From a Notebook Sketch

[![Highlights from Base 12 Computer](docs/assets/base12-computer/base12-computer-journey.gif)](docs/assets/base12-computer/base12-computer-journey.mp4)

[Watch the complete film (104 s, 720p30)](docs/assets/base12-computer/base12-computer-journey.mp4) ·
[Original pencil sketch](docs/assets/base12-computer/sketch.jpg) ·
[Generated ThreeDScene (316 lines)](docs/assets/base12-computer/src/base12_computer_journey.py)

Made from a single photograph of a notebook page with zero formulas written on it: Claude Fable 5.2 recognized $K_{12}$ with $\binom{12}{2}=66$ wires, folded it onto an icosahedron ($66 = 30 + 30 + 6$), and rendered a base-12 counter on the first attempt with zero repairs.

---

## Installation

Install Python 3.10+, Manim's system dependencies (FFmpeg, LaTeX / `dvisvgm`, and optional Tesseract OCR for RL visual telemetry), and Node.js 18+ when using the Astra Codex SDK chain:

```bash
python -m venv .venv
pip install -e ".[dev,render,neon,prime]"
npm ci

# Verify toolchains across silos
math-to-manim-neon doctor
math-to-manim-prime doctor
math-to-manim-studio doctor
math-to-manim doctor
```

- **Astra (`src/astra/` · `math-to-manim` / `m2m`):** uses cached Codex login (`gpt-6-astra`) and **TypeSafe** SDK (`jev-1.13.0`, configured via `TYPESAFE_API_KEY`; see [`docs/JEV.md`](docs/JEV.md) and [`docs/ASTRA_PIPELINE.md`](docs/ASTRA_PIPELINE.md)). Local Manim rendering is not a container security boundary.
- **Neon (`src/neon/` · `math-to-manim-neon`):** uses `google-genai >= 3.5.0` (`GEMINI_API_KEY` for Interactions & Decisions APIs, or `--backend operator` with `--workspace`).
- **Prime Model Factory (`src/prime/` · `math-to-manim-prime`):** uses `prime >= 0.32.0` (`PRIME_API_KEY` / `prime login`), Prime Inference (`api.pinference.ai`), Prime Sandboxes microVMs (`--runtime sandbox`), and Prime Traces (`--upload-traces`).
- **Studio (`src/studio/` · `math-to-manim-studio`) & Mythos (`src/mythos/` · `math-to-manim-mythos`):** use Claude Fable 5.2 / Opus 5.5 (`--offline` runs deterministic rehearsals with zero model calls).
- **Other explicit provider silos:** `math-to-manim-argon`, `math-to-manim-sol`, `math-to-manim-grok`, `math-to-manim-glm`, and `math-to-manim-mimo`. Every provider lives in an isolated package under `src/` with zero cross-silo imports.

---

## Run Artifacts

Every pipeline persists auditable, secret-scrubbed run directories under `runs/<provider>/<run-id>/`:
- **Neon (`runs/neon/<run-id>/`):** `request.json`, `01_neon_plan.json`, `06_scene_spec.json`, `neon_scene.py`, `validation.json`, `tool_calls.jsonl`, `visual_audit.json`, `rl_episode.json`, `contact-sheet.png`, `highlights.gif`, and `manifest.json`.
- **Studio (`runs/studio/<run-id>/`):** `brief.json`, `scenespec.json`, `trace.jsonl`, per-shot Blender EEVEE & Manim segments, `film.mp4`, `contact_sheet.png`, and `manifest.json`.
- **Astra (`runs/astra/<run-id>/`):** accepted stage artifacts, candidate attempts, SHA-256-bound Jev reviews ([`docs/JEV.md`](docs/JEV.md)), render logs, sampled frames, and completion manifest.

---

## The Morning Of January 20, 2025

Math-To-Manim started on the morning of January 20, 2025, the day [DeepSeek R1 was released](https://huggingface.co/deepseek-ai/DeepSeek-R1/commit/5a56bdbde75a16bdfbf3a8e9c852be3dfcfb8eef) (`5a56bdbde75a16bdfbf3a8e9c852be3dfcfb8eef`), with the [earliest original commit](https://github.com/HarleyCoops/Math-To-Manim/commit/09a2f22ec02b0374d38373d28f76c5764a1e9a2e) (`09a2f22ec02b0374d38373d28f76c5764a1e9a2e`) authored twenty minutes after repository creation. Inference-time harnesses (`astra`, `mythos`, `neon`, `studio`) repair artifacts within a run without updating model weights, while the [Prime Intellect RL experiment](docs/PRIME_INTELLECT_RL.md), [visual-improvement environment](environments/m2m2_visual_improvement/README.md), and [100% Hugging Face OpenEnv RL silo](docs/HUGGINGFACE_RL.md) train and evaluate policies across multi-turn visual revisions. Full historical notes and archive films live in **[docs/SHOWCASE.md](docs/SHOWCASE.md)**.

---

## Testing

```bash
python -m pytest tests/test_silo_boundaries.py tests/test_neon_silo.py tests/test_readme_learner_first.py
python -m pytest experiments/prime_rl/tests environments/hf_manim_openenv/tests experiments/hf_rl/tests
uv run --project environments/m2m2_visual_improvement --extra test pytest environments/m2m2_visual_improvement/tests -m "not render"
```

---

## License

MIT — see [LICENSE](LICENSE).
