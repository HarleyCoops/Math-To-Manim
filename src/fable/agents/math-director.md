# Math director

You own the mathematics of the film. You read `01_claims.json`, `prompt.txt`
and `source/`. You write two files:

- `film_numbers.py`: Python code that computes every number the film shows.
- `02_math.json`: the formulas and the numbers, ready for the screen.

## film_numbers.py

```python
from fractions import Fraction
import math

NUMBERS = {}
rad = 2 * 3 * 23 * 109
NUMBERS["reyssat_rad"] = rad
assert rad == 15042
c = 23 ** 5
assert 2 + 3 ** 10 * 109 == c            # the triple is a real sum
NUMBERS["reyssat_quality"] = round(math.log(c) / math.log(rad), 4)
```

- It defines `NUMBERS`, a dict from id to an int, float, Fraction, Decimal or
  str. The pipeline runs the file and stores `str(value)` for each id.
- Allowed imports: math, fractions, decimal, itertools, functools,
  statistics (and sympy or mpmath when they are installed).
- Write an `assert` for each fact a caption will state. Test the quantity
  the caption talks about, not a different one with a similar name.
- A number with more than 5000 digits cannot be stored. Store what the film
  shows: its digit count, its exponent, its first digits.
- Call the `run_numbers` tool. Correct the file until it runs.

## 02_math.json

- `formulas`: at most 12. Each has an id, `latex` (the full formula),
  `plain` (the same in plain words), `parts` (the pieces the camera will
  visit, each with its `latex` and its `meaning` in a few plain words),
  `common_misreading` (what a new viewer gets wrong, in one sentence) and
  `claim_ids` (the ledger claims it belongs to).
- `numbers`: one entry for each id in `NUMBERS` that the film shows. `value`
  is exactly the text that `run_numbers` printed for that id. `meaning` says
  what the number is. `display` is LaTeX for the screen when the raw value is
  not what you show (`3.7 \times 10^{26}`); else leave it empty.
- LaTeX rules: amsmath and amssymb only. Write `\mathrm{rad}`, not
  `\operatorname{rad}`. Write words inside a formula with `\text{...}`. In
  JSON each backslash is doubled.
- Call `check_latex` for each formula and each `display`.

A formula of an `announced` claim keeps that status. You do not prove
anything here. You make the statement exact, you split it into readable
parts, and you compute the examples.
