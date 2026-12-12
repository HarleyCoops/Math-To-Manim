# A Share That Is Never Zero

A repository states, with a Lean 4 formalization, that a tiny but never-zero share of odd numbers near any N fall quickly to 1 under the Collatz rule, and the film shows how a backward walk and a weighting idea brought the bound down a ladder to K = 8.

**The author states the K = 8 theorem is checked in Lean 4. Paper and code are public. No human review is claimed.**

![A Share That Is Never Zero](../assets/a-share-that-is-never-zero.gif)

Film: [720p MP4](https://github.com/HarleyCoops/Math-To-Manim/releases/download/a-share-that-is-never-zero-film-2026-12-12/a-share-that-is-never-zero-720p.mp4) · [1080p30 master](https://github.com/HarleyCoops/Math-To-Manim/releases/download/a-share-that-is-never-zero-film-2026-12-12/a-share-that-is-never-zero-1080p30.mp4). Length: 2:57. The full-quality render is 1920x1080 at 30 frames per second. Frames: [contact sheet](../assets/a-share-that-is-never-zero-contact-sheet.jpg).

## What the film claims

The film explains a repository that states, with a Lean 4 formalization, that a tiny but never-zero share of odd numbers near any N reach 1 quickly under the Collatz rule.

| Claim | Status | Source |
| --- | --- | --- |
| The Collatz map C sends an even number n to n/2 and an odd number n to 3n + 1. | verified | source/Challenge.lean (def collatz); source/collatz-routing.pdf, Section 1 |
| The Syracuse (accelerated) map S sends an odd number n to 3n + 1 divided by the highest power of 2 that divides 3n + 1. One Syracuse step goes from one odd number of the orbit to the next. | verified | source/Challenge.lean (def collatzAccel); source/collatz-routing.pdf, Section 1 |
| The Collatz conjecture asserts that every positive integer eventually reaches 1 under the Collatz map. It is still open. A positive-density result covers only a fixed share of the numbers and does not prove the conjecture. | verified | source/collatz-density.pdf, Section 1, citing J. C. Lagarias, Amer. Math. Monthly 92 (1985), 3-23, and T. Tao, Forum of Mathematics, Pi 10 (2022), e12 |
| Stated theorem: for every natural number N, at least floor(N / 2^(2^253)) odd integers n with N/5 < n < N reach 1 within floor(10.42818 ln n) ordinary Collatz steps and also within floor(3.47606 ln n) Syracuse steps. Both limits hold for the same n; the interval is open at both ends. | announced | source/collatz-routing.pdf, Theorem 1; source/README.md; source/Challenge.lean (theorem localized_positive_density) |
| The bound is empty for small N: the floor is zero for every N below 2^(2^253). As a fraction of N the share is never zero, but it is impossibly small. | verified | source/collatz-routing.pdf, Section 1, text after Theorem 1 |
| The bounds are written as a share 1/2^(2^(2^K)). The exponent 253 lies between 2^7 and 2^8, so the new bound is at least as strong as K = 8. A smaller K is a larger share. | verified | source/collatz-routing.pdf, Section 1 (Comparison); source/README.md |
| Top rung, K = 163. Lech Mazur stated positive density with time limit 10.46 ln n. Kenny Lau made the share explicit as 1/2^(2^(2^163)), for odd n below N with limits floor(10.46 ln n) and floor(3.4881 ln n), and Axiom Math formalized it in Lean. Its seed reaches 1 in one Syracuse step. | announced | source/collatz-density.pdf, Section 1 and Table 2; https://hexagonmath.org/2610.00249v2; https://github.com/AxiomMath/CollatzPositiveDensity |
| Middle rungs. K = 156: the seed is built in several backward steps, following Cinna Davis's notes. K = 116: counting in blocks of fixed binary length lowers the precision q from about 2^162.11 to about 2^121.58. K = 87: explicit Vinogradov estimates. These three are stated as Lean 4 verified. K = 94 and K = 72 add a hybrid Fourier bound from GPU computations and are paper proofs with computer certificates. | announced | source/collatz-density.pdf, abstract, Theorems 1.1-1.5, Table 1; https://github.com/anotb/collatz-density (README table) |
| Last rungs. The first routing paper gave exponent 2560 (K = 12) with signed binary routing. The revision weights binary forms with fewer terms and gives exponent 253 (K = 8). These two rungs count odd n between N/5 and N, with limits 10.42818 ln n and 3.47606 ln n. | announced | source/collatz-routing.pdf, Section 1 (Comparison); source/README.md; https://github.com/anotb/collatz-density (README table) |
| A seed is one odd number that reaches 1 and has a prescribed remainder modulo 3^q. The size of this single number sets the lower bound for the whole count: a smaller seed gives a stronger bound. | verified | source/collatz-routing.pdf, Section 1; source/README.md, Proof |
| An inverse Syracuse step of valuation a sends x to (2^a x - 1)/3 when this is a whole number. For positive odd x the result is positive and odd, and one forward Syracuse step brings it back to x. Repeating inverse steps from 1 grows the Collatz inverse tree. | verified | source/collatz-routing.pdf, Section 1 (Routing) |
| Stated routing theorem: for q at least 2^121, from any positive odd number not divisible by 3 one can walk backward to any prescribed class modulo 3^q that is not divisible by 3, in 62q inverse Syracuse steps, with at most 252 q^2 halvings in total. | announced | source/collatz-routing.pdf, Theorem 2; source/README.md |
| Key idea behind K = 8: a binary difference is written as a sum of powers of two, and a sum with r terms gets weight exp(-lambda r), so short sums count most. A lower bound and the Plünnecke–Petridis upper bound on the average weight force the set of reachable classes to grow. The blocks of 62 inverse steps drop from 2^1268 to q, and the exponent from 2560 to 253. | announced | source/collatz-routing.pdf, abstract, Section 1 and Sections 3-6; source/README.md, Proof |
| The repository states that the K = 8 theorem is proved in Lean 4 in Solution.lean with only the axioms propext, Classical.choice and Quot.sound. Lean checks routing from 1 for q between 2^121 and 2^122; the general routing theorem is on paper. The attached Challenge.lean is the statement only. No human review is claimed. | announced | source/README.md; source/Challenge.lean; source/collatz-routing.pdf, Section 8; https://github.com/anotb/collatz-density-local (formalization.yaml) |
| Who did what, as the sources state: Rahil Banthia directed the research. OpenAI's GPT via Codex developed the weighted argument, wrote the Lean proofs and drafted the paper. Anthropic's Claude Opus reviewed the paper. The Lean definitions come from Kenny Lau and Axiom Math. Yaël Dillies and George Shakan formalized the Plünnecke–Petridis inequality in Mathlib, after Giorgis Petridis's argument. | announced | source/collatz-routing.pdf, 'Use of AI' and Section 8; source/Challenge.lean header; source/README.md, Sources |
| The repository anotb/collatz-density is the project hub. It collects two papers by Rahil Banthia, the ladder of bounds from K = 163 to K = 8, and links to the Lean 4 packages. The K = 8 Lean package is collatz-density-local. | verified | https://github.com/anotb/collatz-density; https://github.com/anotb/collatz-density-local; source/README.md |
| Example for the film: follow one small odd number step by step under the Collatz rule until it reaches 1, and count the ordinary steps and the Syracuse steps. | ours | film illustration; to be computed by the math director from the definitions in source/Challenge.lean |
| Example for the film: grow the inverse tree backward from 1 for a few levels with the step x to (2^a x - 1)/3, and light up the remainders modulo a small power of 3 that the tree reaches, one by one. | ours | film illustration; to be computed by the math director from the inverse step in source/collatz-routing.pdf, Section 1 |
| Analogy for the film: the same number can be written as a sum of powers of two with many terms or with few terms, and the proof gives more weight to the forms with few terms. | ours | film analogy for source/collatz-routing.pdf, Section 3; examples to be computed by the math director |
| Scale picture for the film: compare the size of 2^253 and of 2^(2^253) with familiar large quantities, and show the towers 1/2^(2^(2^K)) as a staircase descending from K = 163 to K = 8. | ours | film illustration; all comparison numbers to be computed by the math director |

The status words:

- `verified`: the source in hand proves the claim, or it is established mathematics with a citation.
- `announced`: someone says so; no proof is public.
- `ours`: an illustration, an analogy or a computation of this film.

## Attribution

- Authors: Rahil Banthia
- Source: Additive routing in the Collatz inverse tree
- Date: 11 December 2026, revised
- Link: <https://github.com/anotb/collatz-density>
- Licence: Papers CC BY 4.0; repository and Lean code Apache-2.0 (as stated in the repository README)
- Names in the film, spelled as in the source: Rahil Banthia, Kenny Lau, Axiom Math, Lech Mazur, I. A. Shaik, Cinna Davis, Giorgis Petridis, Yaël Dillies, George Shakan, Terence Tao, J. C. Lagarias, Plünnecke–Petridis inequality, Collatz conjecture, Syracuse map, Lean 4, Mathlib, OpenAI GPT, Codex, Anthropic Claude Opus, collatz-density, collatz-density-local, CollatzPositiveDensity

## Acts

| Act | Title | Seconds | Review | Fallback |
| --- | --- | --- | --- | --- |
| 1 | One rule, one path | 25.2 | fix | no |
| 2 | What the paper states | 34.2 | fix | no |
| 3 | Impossibly small, and the ladder | 35.2 | fix | no |
| 4 | Walk backward to a seed | 35.2 | fix | no |
| 5 | Fewer terms weigh more | 26.2 | fix | no |
| 6 | Status and credit | 23.2 | fix | no |

## Numbers

The pipeline ran `film_numbers.py` and stored these values. The film takes its numbers from them.

| Id | Value | Meaning | On screen |
| --- | --- | --- | --- |
| `c_ordinary` | 10.42818 | constant in the time limit for ordinary Collatz steps (stated Theorem 1) |  |
| `c_syracuse` | 3.47606 | constant in the time limit for Syracuse steps (stated Theorem 1) |  |
| `c_ordinary_short` | 10.43 | the ordinary-step constant rounded to two places, for 'about 10.43 ln n' |  |
| `c_syracuse_short` | 3.48 | the Syracuse-step constant rounded to two places |  |
| `orbit7_start` | 7 | the starting number of the example path |  |
| `orbit7_path` | 7, 22, 11, 34, 17, 52, 26, 13, 40, 20, 10, 5, 16, 8, 4, 2, 1 | the Collatz path of 7 down to 1 | $7 \to 22 \to 11 \to 34 \to 17 \to 52 \to 26 \to 13 \to 40 \to 20 \to 10 \to 5 \to 16 \to 8 \to 4 \to 2 \to 1$ |
| `orbit7_steps` | 16 | ordinary Collatz steps from 7 to 1 |  |
| `orbit7_syracuse_path` | 7, 11, 17, 13, 5, 1 | the odd numbers on the path of 7: its Syracuse path | $7 \to 11 \to 17 \to 13 \to 5 \to 1$ |
| `orbit7_syracuse_steps` | 5 | Syracuse steps from 7 to 1 |  |
| `orbit7_peak` | 52 | the largest number on the path of 7 |  |
| `orbit7_limit_ordinary` | 20 | the theorem's ordinary-step limit floor(10.42818 ln 7); 7 needs 16, so it is inside |  |
| `orbit7_limit_syracuse` | 6 | the theorem's Syracuse-step limit floor(3.47606 ln 7); 7 needs 5, so it is inside |  |
| `orbit27_steps` | 111 | ordinary Collatz steps from 27 to 1 |  |
| `orbit27_syracuse_steps` | 41 | Syracuse steps from 27 to 1 |  |
| `orbit27_peak` | 9232 | the largest number on the path of 27 |  |
| `orbit27_limit_ordinary` | 34 | the ordinary-step limit floor(10.42818 ln 27); 27 needs 111, so it is too slow to be counted |  |
| `orbit27_limit_syracuse` | 11 | the Syracuse-step limit floor(3.47606 ln 27); 27 needs 41 |  |
| `window_n` | 1000 | a small N for a real count (film illustration) |  |
| `window_low` | 200 | N/5 for N = 1000: the lower end of the window |  |
| `window_odd_total` | 400 | odd numbers strictly between 200 and 1000 |  |
| `window_fast_count` | 236 | of those 400, how many reach 1 within both time limits (computed directly; the theorem itself guarantees 0 here) |  |
| `exp_new` | 253 | the exponent e in the new denominator 2^(2^e) |  |
| `exp_old` | 2560 | the exponent e in the first routing paper's denominator |  |
| `two_pow_253` | 14474011154664524427946373126085988481658748083205070504932198000989141204992 | 2^253 written out | $1.44 \times 10^{76}$ |
| `two_pow_253_digits` | 77 | the number of digits of 2^253 |  |
| `two_pow_253_sci` | 1.44 \times 10^{76} | 2^253 in short form (mantissa cut, not rounded up) | $1.44 \times 10^{76}$ |
| `denominator_digit_count` | 4357111515129077241233214462616302249562935546119199448193043324542572611133 | how many digits the denominator 2^(2^253) has | $4.35 \times 10^{75}$ |
| `denominator_digit_count_sci` | 4.35 \times 10^{75} | the digit count of 2^(2^253) in short form (mantissa cut) | $4.35 \times 10^{75}$ |
| `denominator_digit_count_digits` | 76 | the digit count of 2^(2^253) is itself a number with 76 digits |  |
| `write_rate_digits_per_second` | 1000000000 | film's assumption: a writer producing one billion digits each second | $10^{9}$ |
| `write_years_sci` | 1.38 \times 10^{59} | years needed to write 2^(2^253) out at one billion digits per second (year = 365.25 days) | $1.38 \times 10^{59}$ |
| `first_n_with_one` | 2^(2^253) | the first N for which the guaranteed count is 1; below it the floor is zero | $2^{2^{253}}$ |
| `k_new` | 8 | K of the new bound: the smallest K with 253 at most 2^K |  |
| `k_old` | 12 | K of the first routing paper: the smallest K with 2560 at most 2^K |  |
| `two_pow_7` | 128 | 2^7, just below 253 |  |
| `two_pow_8` | 256 | 2^8, just above 253 |  |
| `ladder` | 163, 156, 116, 94, 87, 72, 12, 8 | the rungs K of the ladder, as the sources give them |  |
| `ladder_rungs` | 8 | the number of rungs on the ladder |  |
| `k_top` | 163 |  |  |
| `k_163` | 163 | top rung: Kenny Lau's explicit bound, formalized by Axiom Math |  |
| `k_156` | 156 | rung: seed built in several backward steps |  |
| `k_116` | 116 | rung: blocks of fixed binary length |  |
| `k_94` | 94 | rung: hybrid bound, paper proof with GPU certificates |  |
| `k_87` | 87 | rung: explicit Vinogradov estimates |  |
| `k_72` | 72 | rung: hybrid bound, paper proof with GPU certificates |  |
| `k_12` | 12 | rung: first routing paper, exponent 2560 |  |
| `k_8` | 8 | last rung: weighted binary routing, exponent 253 |  |
| `c_ordinary_old` | 10.46 | ordinary-step constant of the rungs K = 163 down to K = 72 |  |
| `c_syracuse_old` | 3.4881 | Syracuse-step constant of the rungs K = 163 down to K = 72 |  |
| `q_log2` | 121.58 | the precision q of the K = 8 proof is about 2 to this power | $2^{121.58}$ |
| `q_lau_log2` | 162.11 | the precision used at the top rung is about 2 to this power | $2^{162.11}$ |
| `q_min_exponent` | 121 | the routing theorem needs q at least 2^121 | $2^{121}$ |
| `q_max_exponent` | 122 | the Lean routing statement covers q up to 2^122 | $2^{122}$ |
| `steps_per_block` | 62 | backward steps in one block; the walk has 62q steps |  |
| `valuation_constant` | 252 | the walk uses at most 252 q^2 halvings in total |  |
| `old_blocks_exponent` | 1268 | the first proof used 2^1268 blocks | $2^{1268}$ |
| `halvings_log2` | 251.14 | the halving budget 252 q^2 is about 2 to this power | $2^{251.14}$ |
| `exponent_needed_log2` | 252.73 | the paper's quantity 212 + 3H is about 2 to this power, so it fits under 2^253 and not under 2^252 | $2^{252.73}$ |
| `tree_modulus` | 9 | the small modulus 3^2 of the film's tree picture | $3^{2}$ |
| `tree_unit_classes` | 6 | remainders modulo 9 that are not divisible by 3: 1, 2, 4, 5, 7, 8 |  |
| `tree_depth` | 3 | backward levels grown in the film's tree |  |
| `tree_a_max` | 8 | film's choice: at most 8 halvings undone in one backward step |  |
| `tree_level1` | 5, 21, 85 | the numbers one backward step from 1 (with a up to 8) |  |
| `tree_level2` | 3, 13, 53, 113, 213, 453, 1813, 7253 | the new numbers two backward steps from 1 |  |
| `tree_level3_count` | 20 | how many new numbers appear three backward steps from 1 |  |
| `tree_class1_seed` | 1 | first tree number with remainder 1 modulo 9 |  |
| `tree_class1_depth` | 0 |  |  |
| `tree_class1_path` | 1 | backward path to remainder 1: the root itself |  |
| `tree_class2_seed` | 1109 | first tree number with remainder 2 modulo 9 |  |
| `tree_class2_depth` | 3 |  |  |
| `tree_class2_path` | 1, 5, 13, 1109 | backward path that lights remainder 2 | $1 \to 5 \to 13 \to 1109$ |
| `tree_class4_seed` | 85 | first tree number with remainder 4 modulo 9 |  |
| `tree_class4_depth` | 1 |  |  |
| `tree_class4_path` | 1, 85 | backward path that lights remainder 4 | $1 \to 85$ |
| `tree_class5_seed` | 5 | first tree number with remainder 5 modulo 9 |  |
| `tree_class5_depth` | 1 |  |  |
| `tree_class5_path` | 1, 5 | backward path that lights remainder 5 | $1 \to 5$ |
| `tree_class7_seed` | 277 | first tree number with remainder 7 modulo 9 |  |
| `tree_class7_depth` | 3 |  |  |
| `tree_class7_path` | 1, 5, 13, 277 | backward path that lights remainder 7 | $1 \to 5 \to 13 \to 277$ |
| `tree_class8_seed` | 53 | first tree number with remainder 8 modulo 9 |  |
| `tree_class8_depth` | 2 |  |  |
| `tree_class8_path` | 1, 5, 53 | backward path that lights remainder 8 | $1 \to 5 \to 53$ |
| `tree_units_lit_depth1` | 3 | of the 6 remainders, how many are lit after one backward level |  |
| `tree_units_lit_depth2` | 4 | of the 6 remainders, how many are lit after two backward levels |  |
| `tree_units_lit_depth3` | 6 | of the 6 remainders, how many are lit after three backward levels: all |  |
| `inv_1_a4` | 5 | the backward step from 1 with a = 4: (16 - 1)/3 |  |
| `inv_5_a3` | 13 | the backward step from 5 with a = 3: (40 - 1)/3 |  |
| `terms_target` | 48 | the number written as sums of powers of two (film analogy) |  |
| `terms_form1` | 32 + 16 | 48 with two terms |  |
| `terms_count1` | 2 | number of terms in 32 + 16 |  |
| `terms_weight1` | 1/4 | illustrative weight of the two-term form (each term halves the weight) | $\tfrac{1}{4}$ |
| `terms_form2` | 16 + 16 + 8 + 8 | 48 with four terms |  |
| `terms_count2` | 4 | number of terms in 16 + 16 + 8 + 8 |  |
| `terms_weight2` | 1/16 | illustrative weight of the four-term form | $\tfrac{1}{16}$ |
| `terms_form3` | 8 + 8 + 8 + 8 + 8 + 8 | 48 with six terms |  |
| `terms_count3` | 6 | number of terms in 8 + 8 + 8 + 8 + 8 + 8 |  |
| `terms_weight3` | 1/64 | illustrative weight of the six-term form | $\tfrac{1}{64}$ |

## Known defects

- act 1: art: The set piece is off centre in the last beat. The ridge of columns sits in the upper left quarter, the label 52 is almost at the top edge, and the middle and lower half of the frame is empty floor grid. The question mark and the faint ridges are pushed to the upper right.
- act 3: art: The frame is empty: only two thin vertical lines cross the dark screen from top to bottom. No tower, no blocks 2, 2, 253, no caption. The outline's opening (one tower standing alone, camera climbing to the top floor) is not seen, and the lines look like floor edges seen from a wrong camera angle.
- act 3: art: The formula stands alone on an empty background: the tower set piece is gone, there is no backing plate, and the left part 'N < 2^{2^{253}}' and the arrow are dimmed almost to black (dark navy and brown), far below the muted colour, so they are hard to read.
- act 3: art: The right half of the formula card ('1/2^{2^{253}} >= 1/2^{2^{K}} with K = 8') is dimmed so far that it is nearly unreadable, and the frames never show this part lit. The lowest step carries no 'K = 8' tag here.
- act 3: art: The labels '253', '2', '2' beside the gold tower are very small in the wide shot and stacked so tightly that they touch; they cannot be read on a phone.
- act 3: art: Of the rung tags, the frames show only 'K = 87 explicit Vinogradov estimates'. The tags for 163 (Kenny Lau, Axiom Math), 156 and 116, and the tag 'paper proof with GPU certificates' on the outline steps 94 and 72, are not seen; at 27.77 s the 87 tag is still up, so the earlier tags can have had less than one second each. Only the 87 tower has a number above it.
- act 3: art: The step 12 has no visible tag: 'first routing paper: exponent 2560' is not in any frame and the pale tower beside the gold one has no label. The caption names K = 12, but nothing on screen points at it.
- act 2: art: The frame is empty: only two faint vertical lines on the dark background. No number line, no gates, no points and no caption are visible 1.3 seconds into a 4 second beat.
- act 2: art: A thin outline of one very large rounded rectangle crosses the picture in most frames. It gives two vertical lines at 1.27 s, a horizontal line at the top and a line that runs into both ends of the caption at 5.27 s and 10.77 s, a diagonal line through the end of the tag 'our own count, by code' at 16.02 s, a line above the formula at 26.77 s and rounded corners below the caption at 32.02 s. It belongs to no object of the outline.
- act 2: art: The field is seen from straight above and reads as a flat 2D grid of dots; the gates are thin slivers and there is no depth. The wall does not stand behind the field: it lies above it in the same flat plane. The same flat view returns at 32.02 s.
- act 4: art: The frame is empty: only two thin vertical lines on the dark background (the floor outline seen edge-on). There is no root sphere, no label 1 and no caption, although beat 1 must open on the glowing root sphere.
- act 4: art: Labels on the tree collide with lines and sit far from their nodes. A leader line strikes through the label '21'. The label '7253' sits beside the root and node 5, with a leader line running over it, so it reads as the name of the wrong node. The labels '453', '113' and '1813' are stacked in one cluster at the left and it is not clear which node each one names. The label '53' lies on top of a branch.
- act 4: art: The frames do not show the two labelled branches of beat 2. At 6.02 s the two nodes above the root are grey and have no labels (the numbers 5 and 13 are not on screen), and at 11.77 s the camera is already inside the formula with the tree out of frame. The grey tubes and nodes are also not the blue (accent2) of the tree in the look bible.
- act 4: art: The gold seed node sits almost on top of the green lamp 2, and the leader line of the tag 'seed' passes through that lamp. The seed and the lamp read as one object. On the left, the counter, the seed formula and the note are stacked tightly in one column, and the lines 'q is about 2^121.58' and 'far beyond this small ring' are too small to read on a phone.
- act 4: art: The frame of the formula card is cut off at the top of the frame: its top edge is not visible and the tag 'stated in the paper' sits close to the top border. Dim nodes of the tree show through the card at the right edge and below the caption. The frames also do not show the ring that multiplies outward into many fading rings before the formula appears.
- act 5: art: The frame is empty: no number 48, no blocks, no caption. Only two thin vertical lines cross the full height of the frame; they look like a stray edge of the floor plate seen from a wrong camera angle.
- act 5: art: The corridor is only three slabs stacked close together in the middle of the frame. It does not read as a corridor with depth, and no frame shows the long corridor that runs past the horizon with its own 2^1268 tag; that tag is only a dimmed part of the formula card.
- act 5: art: A thin horizontal line (the floor edge at the horizon) crosses the whole frame and runs through the label 'K = 12' like a strike-through; it also touches the top of the label '2560'.
- act 5: art: The note that the change sits two floors up the tower is not on screen in the last frame, and no frame shows it. The viewer sees two towers but no word about where the change is.
- act 6: art: The frame is empty: only two thin vertical lines run from top to bottom on the dark background. No code wall, no tags and no caption are visible 1.3 seconds into the act.
- act 3: math: Caption `"The top floor alone, 2^%s, is a number with %s digits."` does not agree with the picture. The tower's blocks are labelled 2, 2, 253 from the bottom, so the top floor on screen is 253 (3 digits). The number with 77 digits is 2^253, which is the top TWO blocks together (the exponent of the bottom 2). The ribbon of the 77 digits also winds around all three blocks (`z_start = tops[-1] + 0.12` down to `z_end = 0.3`), which suggests the whole tower equals that number.
- act 4: honesty: The note beside the seed formula says "q is about 2^{121.58}" (number id q_log2). In the ledger the value 2^121.58 belongs only to the K = 116 rung (claim ladder_middle: block counting lowers q to about 2^121.58). For the K = 8 routing the ledger gives only "q at least 2^121" (routing_theorem), "q between 2^121 and 2^122" (lean_status) and "q near 2^121" (ex_inverse_tree). The statement on screen has no claim that carries it.
- act 5: honesty: The tag on the short corridor says "q blocks: q is about 2^{121.58}", under the note "blocks now, as stated". The ledger does not state 2^121.58 for the K = 8 proof (see the note for act 4). "as stated" presents the value as a statement of the routing paper.

## How it was made

The Fable pipeline of Math-To-Manim (`math-to-manim-fable`) made this film. Agents wrote the plan and the Manim code. Code checked each file that an agent wrote.

- Model: `claude-fable-5-2`
- Runtime: `claude-agent-sdk`
- Run id: `20261212-015745-explain-what-this-repository-is-https-github-com`
- Started: 2026-12-12T07:57:45+00:00
- Agents: source reader, math director, story editor, art director, one act writer for each act, math referee, honesty referee
