"""Numbers for the film of "On the Birch and Swinnerton-Dyer Conjecture for elliptic curves over Q".

Everything here is computed from the four Weierstrass equations alone:
point counts over F_p, the prime-power sums of the paper (T_L of section 1.3.1
and the triangular sum of Corollary 16.1), L(E, s) near s = 1, and the
canonical height pairing of the known generators.

Run:  uv run --no-project --with numpy --with mpmath python bsd_numbers.py [LMAX]
Writes numbers.json next to this file.
"""
from __future__ import annotations

import json
import math
import sys
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction
from pathlib import Path

import numpy as np

# label, (a1, a2, a3, a4, a6), conductor, rank, generators
CURVES = [
    ("11a3", (0, -1, 1, 0, 0), 11, 0, []),
    ("37a1", (0, 0, 1, -1, 0), 37, 1, [(0, 0)]),
    ("389a1", (0, 1, 1, -2, 0), 389, 2, [(0, 0), (-1, 1)]),
    ("5077a1", (0, 0, 1, -7, 6), 5077, 3, [(-2, 3), (-1, 3), (0, 2)]),
]
EULER_GAMMA = 0.5772156649015329


def primes_below(n: int) -> np.ndarray:
    sieve = np.ones(n, dtype=bool)
    sieve[:2] = False
    for i in range(2, int(n**0.5) + 1):
        if sieve[i]:
            sieve[i * i :: i] = False
    return np.nonzero(sieve)[0]


def discriminant(a):
    a1, a2, a3, a4, a6 = a
    b2 = a1 * a1 + 4 * a2
    b4 = 2 * a4 + a1 * a3
    b6 = a3 * a3 + 4 * a6
    b8 = a1 * a1 * a6 + 4 * a2 * a6 - a1 * a3 * a4 + a2 * a3 * a3 - a4 * a4
    return -b2 * b2 * b8 - 8 * b4**3 - 27 * b6 * b6 + 9 * b2 * b4 * b6


def ap_bruteforce(a, p: int) -> int:
    a1, a2, a3, a4, a6 = a
    n = 1
    for x in range(p):
        for y in range(p):
            if (y * y + a1 * x * y + a3 * y - (x**3 + a2 * x * x + a4 * x + a6)) % p == 0:
                n += 1
    return p + 1 - n


def ap_table(a, pmax: int) -> dict[int, int]:
    """a_p = p + 1 - #E(F_p); on a singular reduction this is 1, -1 or 0."""
    a1, a2, a3, a4, a6 = a
    b2 = a1 * a1 + 4 * a2
    b4 = 2 * a4 + a1 * a3
    b6 = a3 * a3 + 4 * a6
    out = {}
    for p in primes_below(pmax):
        p = int(p)
        if p < 12:
            out[p] = ap_bruteforce(a, p)
            continue
        x = np.arange(p, dtype=np.int64)
        f = (((4 * x + b2) % p) * x + 2 * b4) % p
        f = (f * x + b6) % p
        chi = np.full(p, -1, dtype=np.int64)
        chi[(x[1:] * x[1:]) % p] = 1
        chi[0] = 0
        out[p] = -int(chi[f].sum())
    return out


def prime_power_terms(ap: dict[int, int], N: int, tmax: float, skip_bad: bool):
    """u = j log p and w = -A(p^j) log p / p^j for p^j < e^tmax, sorted by u."""
    us, ws = [], []
    for p, a in ap.items():
        lp = math.log(p)
        bad = N % p == 0
        if bad and skip_bad:
            continue
        prev, cur, j, q = 2, a, 1, p
        while j * lp < tmax:
            us.append(j * lp)
            ws.append(-cur * lp / q)
            if bad:
                prev, cur = cur, cur * a
            else:
                prev, cur = cur, a * cur - p * prev
            j += 1
            q *= p
    order = np.argsort(us)
    return np.array(us)[order], np.array(ws)[order]


def triangular_sum(us, ws, T: np.ndarray) -> np.ndarray:
    """S(T) = sum over u < T of w (T - u)."""
    cw = np.concatenate([[0.0], np.cumsum(ws)])
    cwu = np.concatenate([[0.0], np.cumsum(ws * us)])
    k = np.searchsorted(us, T, side="left")
    return T * cw[k] - cwu[k]


def an_table_simple(ap: dict[int, int], N: int, nmax: int) -> list[int]:
    """Multiplicative a_n by factoring each n (slow and plain; used as the reference)."""
    def a_pk(p, k):
        if k == 0:
            return 1
        if N % p == 0:
            return ap[p] ** k
        prev, cur = 1, ap[p]
        for _ in range(k - 1):
            prev, cur = cur, ap[p] * cur - p * prev
        return cur

    an = [0, 1]
    for n in range(2, nmax + 1):
        m, v, p = n, 1, 2
        while m > 1:
            if p * p > m:
                p = m
            k = 0
            while m % p == 0:
                m //= p
                k += 1
            if k:
                v *= a_pk(p, k)
            p += 1
        an.append(v)
    return an


def l_function(an: list[int], N: int, eps: int):
    import mpmath as mp

    mp.mp.dps = 20
    sq = mp.sqrt(N)
    c = 2 * mp.pi / sq

    def Lambda(s):
        tot = mp.mpf(0)
        for n in range(1, len(an)):
            if an[n] == 0:
                continue
            z = c * n
            tot += an[n] * (mp.gammainc(s, z) / z**s + eps * mp.gammainc(2 - s, z) / z ** (2 - s))
        return tot

    def L(s):
        return Lambda(s) * c**s / mp.gamma(s)

    return L


def add(a, P, Q):
    """Group law for y^2 + y = x^3 + a2 x^2 + a4 x + a6 (a1 = 0, a3 = 1). None is O."""
    _, a2, _, a4, _ = a
    if P is None:
        return Q
    if Q is None:
        return P
    x1, y1 = P
    x2, y2 = Q
    if x1 == x2:
        if y1 + y2 + 1 == 0:
            return None
        lam = (3 * x1 * x1 + 2 * a2 * x1 + a4) / (2 * y1 + 1)
    else:
        lam = (y2 - y1) / (x2 - x1)
    x3 = lam * lam - a2 - x1 - x2
    y3 = -(lam * (x3 - x1) + y1) - 1
    return (x3, y3)


def canonical_height(a, P, n: int = 8) -> float:
    """h(x(2^n P)) / 4^n with h = log max(|num|, |den|); error is O(4^-n)."""
    Q = (Fraction(P[0]), Fraction(P[1]))
    for _ in range(n):
        Q = add(a, Q, Q)
    x = Q[0]
    big = max(abs(x.numerator), abs(x.denominator))
    return math.log(big) / 4**n


def one_curve(args):
    label, a, N, rank, gens, lmax = args
    eps = (-1) ** rank
    rec = {"label": label, "a_invariants": list(a), "conductor": N, "rank": rank,
           "generators": gens, "discriminant": discriminant(a), "root_number": eps}
    for P in gens:
        x, y = P
        assert y * y + a[0] * x * y + a[2] * y == x**3 + a[1] * x * x + a[3] * x + a[4], (label, P)

    ap = ap_table(a, int(math.exp(lmax)) + 1)
    small = [int(p) for p in primes_below(100)]
    rec["a_p"] = {str(p): ap[p] for p in small}
    rec["points_mod_p"] = {str(p): p + 1 - ap[p] for p in small}

    # the Birch and Swinnerton-Dyer product over good primes
    xs = [x for x in (10, 30, 100, 300, 1000, 3000, 10000, 30000, 100000, 300000) if x < math.exp(lmax)]
    logprod, i, prods = 0.0, 0, {}
    ps = sorted(ap)
    for x in xs:
        while i < len(ps) and ps[i] <= x:
            p = ps[i]
            if N % p:
                logprod += math.log((p + 1 - ap[p]) / p)
            i += 1
        prods[str(x)] = math.exp(logprod)
    rec["bsd_product"] = prods

    L = np.round(np.arange(1.0, lmax + 1e-9, 0.25), 2)
    us, ws = prime_power_terms(ap, N, lmax, skip_bad=True)
    S_good = triangular_sum(us, ws, L)
    us, ws = prime_power_terms(ap, N, lmax, skip_bad=False)
    S_all = triangular_sum(us, ws, L)
    c = math.log(2 * math.pi / math.sqrt(N)) + EULER_GAMMA
    rec["L_grid"] = L.tolist()
    rec["T_L"] = (2 * S_good / L**2).round(5).tolist()            # the paper's T_L (good primes)
    rec["S_T"] = S_all.round(5).tolist()                          # Corollary 16.1, left side
    rec["linear_coefficient"] = c                                 # log(2 pi / sqrt N) + gamma
    rec["remainder"] = (S_all - rank / 2 * L**2 - c * L).round(5).tolist()   # should stay bounded
    rec["terms"] = int(len(us))

    nmax = 600
    an = an_table_simple(ap, N, nmax)
    rec["a_n_first_30"] = an[1:31]
    Lf = l_function(an[: 21 + int(6 * math.sqrt(N))], N, eps)   # e^(-2 pi n / sqrt N) < 1e-16 past this
    import mpmath as mp
    ts = [round(-0.8 + 0.05 * k, 2) for k in range(0, 49)]       # s = 1 + t, t in [-0.8, 1.6]
    rec["L_samples_t"] = ts
    rec["L_samples"] = [float(Lf(mp.mpf(1) + mp.mpf(str(t)))) for t in ts]
    tay = mp.taylor(Lf, 1, rank + 3)
    rec["taylor_at_1"] = [float(v) for v in tay]
    rec["leading_coefficient"] = float(tay[rank])

    if gens:
        hs = [canonical_height(a, P) for P in gens]
        k = len(gens)
        G = [[0.0] * k for _ in range(k)]
        for i in range(k):
            G[i][i] = hs[i]
            for j in range(i + 1, k):
                S = add(a, tuple(map(Fraction, gens[i])), tuple(map(Fraction, gens[j])))
                G[i][j] = G[j][i] = (canonical_height(a, S) - hs[i] - hs[j]) / 2
        rec["height_pairing"] = [[round(v, 6) for v in row] for row in G]
        rec["regulator"] = float(np.linalg.det(np.array(G)))
        # small multiples of the first generator, for the chord picture
        mults, Q = [], None
        for n in range(1, 9):
            Q = add(a, Q, tuple(map(Fraction, gens[0])))
            mults.append([str(Q[0]), str(Q[1])])
        rec["multiples_of_first_generator"] = mults
    return rec


def main():
    lmax = float(sys.argv[1]) if len(sys.argv) > 1 else 13.0
    jobs = [(lab, a, N, r, g, lmax) for lab, a, N, r, g in CURVES]
    with ProcessPoolExecutor(4) as ex:
        recs = list(ex.map(one_curve, jobs))
    out = Path(__file__).with_name("numbers.json")
    out.write_text(json.dumps({"lmax": lmax, "curves": recs}, indent=1), encoding="utf-8")
    for r in recs:
        print(r["label"], "N", r["conductor"], "disc", r["discriminant"], "rank", r["rank"])
        print("  a_p", list(r["a_p"].items())[:12])
        print("  product", r["bsd_product"])
        print("  T_L", [(l, t) for l, t in zip(r["L_grid"], r["T_L"])][8::8])
        print("  remainder", r["remainder"][8::8])
        print("  taylor", r["taylor_at_1"], "leading", r["leading_coefficient"])
        print("  heights", r.get("height_pairing"), "reg", r.get("regulator"))


if __name__ == "__main__":
    main()
