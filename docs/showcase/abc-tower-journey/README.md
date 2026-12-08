# The abc Tower

Take positive whole numbers with $a + b = c$ and no prime in common. The abc conjecture
(Masser and Oesterlé, 1985) says that the sum $c$ cannot be much larger than the radical
$\operatorname{rad}(abc)$, the product of the different primes that divide $a$, $b$ and $c$.

On 7 December 2026 Levent Alpöge posted 41 Lean statement files. One of them states abc over ℚ
with the constant written down:

> For every natural number $n$ and all coprime positive integers with $a + b = c$:
> $c \le 2^{2^{2^{12n+90}}} \cdot \operatorname{rad}(abc)^{1+\frac{1}{n+1}}$.

This film explains that one statement, in one continuous 3D world with 18 acts.

**714.5 s, rendered at 1920 × 1080, 60 fps** (480 animations, about 90 minutes on one PC).
The MP4 files are too large for the repository, so they are assets of the GitHub release
[`abc-tower-journey-film-2026-12-08`](https://github.com/HarleyCoops/Math-To-Manim/releases/tag/abc-tower-journey-film-2026-12-08).

[Film, 720p](https://github.com/HarleyCoops/Math-To-Manim/releases/download/abc-tower-journey-film-2026-12-08/abc-tower-journey-720p.mp4) ·
[Film, 1080p60](https://github.com/HarleyCoops/Math-To-Manim/releases/download/abc-tower-journey-film-2026-12-08/abc-tower-journey-1080p60.mp4) ·
[Preview GIF](../assets/abc-tower-journey.gif) ·
[Contact sheet](../assets/abc-tower-journey-contact-sheet.jpg) ·
[Manim source](../../../examples/mythos/abc_tower_journey.py) ·
[Companion paper (PDF)](paper.pdf) · [Companion paper (LaTeX)](paper.tex) ·
[The Lean statement file](../../../papers/abc-rationals/AbcInequalityRationals.lean) ·
[Production prompt](prompt.txt)

**The result is a claim. It is not confirmed.** The Lean file ends with
`theorem statement : Statement := sorry`. It gives the statement, not a proof. The proofs are
announced and are not public. The film says so in acts 16, 17 and 18.

**Credit.** The statement and all of the mathematics are by Levent Alpöge (Anthropic) and a
colleague who is not named yet. Alpöge announced the results in a post on X
([@\_\_alpoge\_\_](https://x.com/__alpoge__)) on 7 December 2026 at 23:21 UTC, and wrote that the
work was done with heavy use of Claude. The Lean file is from the archive
<http://alpo.ge/statements_only.tar.gz> on the author's site. The production prompt attaches that
file without changes. The archive has no license file; the file belongs to its authors, and we
will remove our copy if they ask. The film only explains the statement. It was not refereed, and
this repository did not compile the 41 files.

![Contact sheet: twelve frames of the film.](../assets/abc-tower-journey-contact-sheet.jpg)

## The acts

Each act opens with a headline. These are the 18 act titles of the curriculum, in order.

| Act | Title | What it shows |
|---|---|---|
| 1 | Three Numbers, No Prime in Common | the triples $1 + 8 = 9$ and $3 + 125 = 128$; why $2 + 2 = 4$ is not allowed |
| 2 | Strip the Powers, Keep the Primes | the radical: $\operatorname{rad}(72) = 6$, $\operatorname{rad}(48000) = 30$ |
| 3 | Usually the Primes Win | $4 + 5 = 9$ against its radical 30, on a balance |
| 4 | The Rare Sums That Beat Their Primes | hits; the digit ruler ($2^{10} = 1024$); the quality $q = \log c / \log \operatorname{rad}(abc)$ |
| 5 | How Far Can the Sum Escape? | five hits as sparks; the record $2 + 3^{10} \cdot 109 = 23^5$, quality 1.63 |
| 6 | The Sum Is Tethered to Its Primes | the shape $c \le K \cdot \operatorname{rad}(abc)^{1+\varepsilon}$ |
| 7 | Forty Years of 'Some Constant' | the classical form: for each $\varepsilon$ a constant exists, and none is written down |
| 8 | The Claim, Carved in Lean | the Lean file, line by line, beside its LaTeX twin |
| 9 | Three Twos, Stacked | `tower h x`, built one block at a time; $\text{tower } 3\, x = 2^{2^{2^x}}$ |
| 10 | The Constant Has a Name | $K_n = 2^{2^{2^{12n+90}}}$ |
| 11 | Tighter Exponent, Taller Tower | $\varepsilon = 1/(n+1)$: every $\varepsilon > 0$ is covered, and the summit climbs by 12 for each step of $n$ |
| 12 | The Dive into K | the case $n = 0$: $c \le 2^{2^{2^{90}}} \cdot \operatorname{rad}(abc)^2$ |
| 13 | Storey One: A Number You Can Still Read | $2^{90} = 1237940039285380274899124224$, 28 digits |
| 14 | The Storeys Nobody Can Write | $2^{2^{90}}$ has about $3.7 \times 10^{26}$ digits; the digit count of $K_0$ has that many digits |
| 15 | Every Known Triple Lives at the Bottom | the scale $h(x) = \log_2 \log_2 \log_2 x$: $h(K_0) = 90$, the record triple at 2.17 |
| 16 | The Last Word of the File | `theorem statement : Statement := sorry` |
| 17 | Stated. Not Proved. Not Verified. | the 41 files; what is reported and what this film did not check |
| 18 | abc, with the Constant Written Down | the end card |

## The run

- **Input.** One prompt: the request as it was typed, a short list of facts about the source, the
  usual art direction, and the Lean file without changes ([`prompt.txt`](prompt.txt)).
- **Stages.** `math-to-manim-mythos run --brief-file prompt.txt --render -q h --companions paper`
  on Claude Fable 5.2. The six stages took 83, 131, 129, 412, 472 and 512 seconds (29 minutes).
  The dossier has 43 formulas. The shot list has 221 shots in 18 acts.
- **Codegen.** One Manim `ThreeDScene`, `AbcTowerJourney`, 1,695 lines. The first attempt stopped
  at the 900-second model timeout. The second reply was longer than one CLI message: the first
  message stopped at the output token limit, and the harness kept only the last message. The two
  parts were joined from the session transcript with no text changed
  ([`recover_codegen.py`](../../../papers/abc-rationals/recover_codegen.py)), and the run was
  continued from its six stage files
  ([`resume_mythos.py`](../../../papers/abc-rationals/resume_mythos.py)).
- **Checks.** The scene passed the harness static checks on the first attempt.
- **Operator corrections.** Two, recorded in the run manifest as exact text replacements:
  1. An assert compared the digit count of $2^{2^{90}}$ with $10^{80}$ atoms and stopped the
     render. The caption is about the digits of $K_0$ itself, which the dossier allows, so the
     check now tests that.
  2. The monospace fonts on the PC (Cascadia Mono, Consolas) have no glyph for ℕ, ℝ, ∈ and ∀, and
     the Lean card showed hex boxes. Those four symbols are drawn in Cambria Math, each in its own
     cell of the character grid.
- **Render.** 480 animations, 1920 × 1080, 60 fps, 714.5 seconds of film. The render was started
  three times: a Windows restart stopped the first pass, and the font correction needed a new pass.
  A low-quality preview of the late acts ran beside the last pass to find defects early.
- **Paper.** The paper companion (`--companions paper`) took 436 seconds. It passed the static
  checks and built with pdflatex on the first attempt: 16 pages, no undefined references. It
  proves the elementary facts that the film shows (the tower identity, the coverage of every
  $\varepsilon$, the digit counts) and has a section on what is not proved. The copy here
  corrects the spelling of the author's name, which the prompt gave in ASCII.
- **Review.** The operator checked frames across the film against the dossier: the 28 digits of
  $2^{90}$, the digit count $3.7 \times 10^{26}$, $\operatorname{rad} = 2 \cdot 3 \cdot 23 \cdot 109 = 15042$
  for the record triple, and $h(K_0) = 90$. No independent reviewer checked the film or the paper.
- **Known defects.** One card spells the name "Alpoge" without the ö (the prompt was typed in
  ASCII). The quality labels overlap on the 3D sparks set piece. The line numbers are cut at the
  left edge in one zoom of the Lean card.

## Files in this folder

| File | What it is |
|---|---|
| `prompt.txt` | the production prompt, with the Lean file attached |
| `01_intent.json` … `06_scene_spec.json` | the six stage artifacts, as the harness accepted them |
| `mythos_scene.py` | the scene that was rendered (the same file as `examples/mythos/abc_tower_journey.py`) |
| `paper.tex`, `paper.pdf` | the companion paper, 16 pages |
| `manifest.json` | the run manifest, with the operator corrections and a note on the stage timings |

To change the film, edit these files and run
`python scripts/operate_mythos_chain.py docs/showcase/abc-tower-journey --render -q l`.
