"""One top-k exchange in a sqrt(softplus) router. No model or network calls."""
import argparse
import json
from pathlib import Path
import os

import numpy as np


def response(z):
    return np.sqrt(np.logaddexp(0., z))


def slope(z):
    z = np.asarray(z, dtype=float)
    # The negative tail is exp(z/2) / 2 to float64 precision.
    mid = np.maximum(z, -50.)
    return np.where(z < -50., 0.5*np.exp(np.minimum(z, 0.)/2.),
                    np.exp(-np.logaddexp(0., -mid))/(2.*response(mid)))


def require(ok, message):
    if not ok:
        raise ValueError(message)


def project(weights, bias, start, end, k):
    """Rows are experts. Inputs are after normalization. No automatic renormalization."""
    W, b, h, h1 = (np.asarray(v, dtype=np.float64) for v in (weights, bias, start, end))
    require(W.ndim == 2 and b.shape == (len(W),) and h.shape == h1.shape == (W.shape[1],),
            'Expected W[E,D], bias[E], start[D], end[D]')
    require(isinstance(k, int) and 0 < k < len(W), 'Need 0 < k < expert count')
    require(all(np.isfinite(a).all() for a in (W, b, h, h1)), 'Non-finite measurement')

    def selected(scores):
        order = np.argsort(-scores, kind='stable')
        require(scores[order[k-1]] > scores[order[k]], 'Tie at cutoff: consult recorded order')
        return set(order[:k].tolist())

    v = h1 - h
    z = W @ h
    scores = response(z) + b
    last = response(W @ h1) + b
    require(np.isfinite(scores).all() and np.isfinite(last).all(), 'Non-finite scores')
    left, right = selected(scores), selected(last)
    require(len(left-right) == len(right-left) == 1, 'Need one strict exchange, not a reorder or multiple changes')
    i, = left-right
    j, = right-left
    normal = W[j]*slope(z[j]) - W[i]*slope(z[i])
    length = np.linalg.norm(normal)
    require(length > 0 and np.isfinite(length), 'Zero or undefined gap gradient')
    normal /= length
    dx = v @ normal
    transverse = v - normal * dx
    dy = np.linalg.norm(transverse)
    tol = 1e-12 * np.linalg.norm(v)
    require(np.isfinite(dy) and dy > tol and abs(dx) > tol, 'Degenerate slice: use a line, not a fictional axis')
    tangent = transverse / dy
    dy = v @ tangent
    plane = np.column_stack((z, W @ normal, W @ tangent, b))
    delta = plane[:, 1:3] @ np.array([dx, dy])
    require(np.allclose(delta, W @ v, rtol=1e-10, atol=1e-10), 'Bad displacement projection')

    def along(t):
        return response(z + t*delta) + b

    require(selected(along(1.)) == right, 'Endpoint mismatch')
    lo, hi = 0., 1.
    for _ in range(60):
        mid = (lo+hi)/2
        s = along(mid)
        if s[i] > s[j]:
            lo = mid
        else:
            hi = mid
    t = (lo+hi)/2
    s = along(t)
    tied = set(np.flatnonzero(np.isclose(s, s[i], rtol=1e-11, atol=1e-11)).tolist())
    above = set(np.flatnonzero(s > max(s[i], s[j])).tolist())
    require(tied == {i, j} and above == left & right, 'Pair tie is not an isolated top-k exchange')
    grid = [selected(along(a)) for a in np.linspace(0., 1., 101) if abs(a-t) > 1e-11]
    require(all(row in (left, right) for row in grid), 'Other winning sets on the segment: tell a different story')
    return dict(k=k, start_ids=sorted(left), end_ids=sorted(right), drop=i, enter=j,
                gap=float(scores[i]-scores[j]), gradient_norm=float(length),
                first_order=float((scores[i]-scores[j])/length), step=[float(dx), float(dy)],
                plane=plane.tolist(), tie=float(t), higher=len(above),
                interpretation='Measured inputs; computed endpoint scores; interpolated interior. One bracketed tie, not a global distance.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('npz', type=Path, help='Trusted local arrays: W, bias, start, end')
    parser.add_argument('--k', type=int, required=True)
    parser.add_argument('--out', type=Path, required=True, help='New private JSON; review before sharing')
    a = parser.parse_args()
    os.umask(0o077)
    with np.load(a.npz, allow_pickle=False) as f:
        result = project(f['W'], f['bias'], f['start'], f['end'], a.k)
    payload = json.dumps(result, indent=2, allow_nan=False)
    with a.out.open('x', encoding='utf-8') as f:
        f.write(payload + '\n')
    print('Private projected slice saved. Compare both endpoint sets with the recorded IDs.')


if __name__ == '__main__':
    main()
