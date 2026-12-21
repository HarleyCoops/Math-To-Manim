"""Valley floor: at each internal volume, the minimum of V_ref over the other nine metric fields (b = 0)."""
import json, math
import numpy as np
import ds_numbers as d
ju, jv, jt, js, jz = d.images(d.P0, 1150.); k = js > 0
d.IM = tuple(a[k] for a in (ju, jv, jt, js, jz)); d.MULT = 16
def grad(x):
    return np.array([d.Vx(x+1e-20j*e).imag for e in np.eye(10)])/(1e-20*d.DS)
def hess(x, h=1e-5):
    H = np.array([(grad(x+h*e)-grad(x-h*e))/(2*h) for e in np.eye(10)]); return (H+H.T)/2
x = np.zeros(10)
for _ in range(8): x = x-np.linalg.solve(hess(x), grad(x))
v0 = d.Vx(x); one = np.r_[np.ones(7), np.zeros(3)]
N = np.linalg.svd(one[None])[2][1:].T
def walk(ds, n):
    t = np.array([2.5, 2.5, 1, 1, 1, 1, 1, 0, 0, 0])/10; rows = []; y = x
    for i in range(1, n+1):
        z = y+ds*t
        for it in range(12):
            s = -N@np.linalg.solve(N.T@hess(z)@N, N.T@grad(z)); m = np.max(np.abs(s)); z = z+s*min(1, .1/m if m > 0 else 1)
            if m < 1e-8: break
        ev = np.linalg.eigvalsh(N.T@hess(z)@N)[0]
        if m > 1e-6 or ev <= 0: print("stop", i*ds, m, ev); break
        t = (z-y)/ds; y = z; rows.append((i*ds, d.Vx(z)/v0, m, z))
    return rows
rows = walk(-.05, 8)[::-1]+[(0., 1., 0., x)]+walk(.05, 32)
out = [[round(math.exp(r[0]), 3), float(r[1])] for r in rows]
s = np.array([r[0] for r in rows]); w = np.array([r[1] for r in rows]); i = int(np.argmax(np.where(s > .2, w, 0))); c = np.polyfit(s[i-2:i+3], w[i-2:i+3], 4)
g = np.linspace(s[i-1], s[i+1], 2001); q = np.polyval(c, g); j = int(np.argmax(q))
res = dict(volume_ratio_vs_V=out, saddle_volume_ratio=math.exp(g[j]), saddle_V=float(q[j]), max_residual=float(max(r[2] for r in rows)),
    lengths_ratio_at_saddle=(np.exp((rows[i][3]-x)[:7])).tolist())
f = d.HERE/"numbers.json"; o = json.loads(f.read_text()); o["valley_floor"] = res; f.write_text(json.dumps(o, indent=1))
print(json.dumps(res))
