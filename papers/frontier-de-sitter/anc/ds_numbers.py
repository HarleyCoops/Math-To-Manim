"""Numbers for the de Sitter film, from the formulas of arXiv:2612.30255, l_11 = 1.
Written from the formulas, not from the authors' code. ds_valley.py adds the valley floor to numbers.json."""
import json, math
from pathlib import Path
import numpy as np
from scipy.optimize import root, brentq
HERE = Path(__file__).resolve().parent
q = (2*math.pi)**3; n1 = n2 = 2/3; geff = 79966.0
kap2 = (2*math.pi)**8/2
CAS = 256*kap2*math.gamma(5.5)/(2*math.pi**5.5)
P0 = np.array([1.68236e6, 8276.37, 185.307, 122.617, 1243.52, 93.2368, 196.492])
S0 = np.array([8.83e-8, 9.95e-6, -6.04e-4])
half = np.arange(-9.5, 10, 1.0)
Ju, Jv, Jt, Js, Jz = [a.ravel() for a in np.meshgrid(np.arange(.5, 9), np.arange(.5, 13), np.arange(-13.5, 14), np.arange(-15.5, 16), np.arange(.5, 9), indexing="ij")]
MULT = 8   # signs of u, v, z
def images(L, cut=1400.):
    U, V, F, W, Z = L[2:]
    r2 = (U*Ju)**2+(V*Jv)**2+(F*(Jt-5/6*Js))**2+(W*Js)**2+(Z*Jz)**2
    k = r2 < cut**2
    return Ju[k], Jv[k], Jt[k], Js[k], Jz[k]
IM = images(P0)
def D(L, dw):
    U, V, F, W, Z = L[2:]; ju, jv, jt, js, jz = IM
    r2 = (U*ju)**2+(V*jv)**2+(F*(jt-5/6*js)+dw*W*js)**2+(W*js)**2+(Z*jz)**2
    return CAS*MULT*np.sum(r2**-5.5)
def terms(L, s=(0, 0, 0), b=0., g=geff):
    X, Y, U, V, F, W, Z = L; dx, dy, dw = s
    a = 4*F/(X*Y); l = 8*q/(U*V*F*Z)
    return dict(curvature=a*a/4, tension=-a*l/2, om5_flux=l*l/4,
        shear=l*l*(dx*dx+dy*dy+dw*dw)/4,
        V1=(q*n1/(X*V*W*Z)-l*dw*dx)**2/4, V2=(q*n2/(Y*U*W*Z)+l*dw*dy)**2/4,
        V3=(q*(g+16*b*b)/(X*Y*F*Z)-l*dx*dy)**2/4,
        wall=2*q/Z*(1/(3*(X*U)**2)+16*b*b/(X*Y)**2), casimir=-D(L, dw))
def V(L, s=(0, 0, 0), b=0., g=geff):
    t = terms(L, s, b, g)
    X, Y, U, Vv, F, W, Z = L; sq = (4*F/(X*Y)-8*q/(U*Vv*F*Z))**2/4
    e = sq+t["shear"]+t["V1"]+t["V2"]+t["V3"]+t["wall"]+t["casimir"]
    return e*np.prod(P0)/np.prod(L)
def Vx(x, g=geff): return V(P0*np.exp(x[:7]), S0+x[7:]*1e-3, 0., g)
DS = 2.58348e-17
def grad(x, g=geff):
    out = np.zeros(10)
    for i in range(10):
        h = 1e-5
        e = np.zeros(10); e[i] = h
        out[i] = (8*(Vx(x+e, g)-Vx(x-e, g))-(Vx(x+2*e, g)-Vx(x-2*e, g)))/(12*h)
    return out/DS
def hess(x, g=geff):
    H = np.zeros((10, 10)); h = 1e-4
    for i in range(10):
        e = np.zeros(10); e[i] = h
        H[:, i] = (grad(x+e, g)-grad(x-e, g))/(2*h)
    return (H+H.T)/2
def fit(x, g=geff, n=12):
    for _ in range(n):
        st = np.linalg.solve(hess(x, g), -grad(x, g)); x = x+st
        if np.max(np.abs(st)) < 1e-9: break
    return x
def main():
    out = {}
    x = fit(np.zeros(10)); L = P0*np.exp(x[:7]); s = S0+x[7:]*1e-3; v = Vx(x)
    M4sq = np.prod(L)/(16*kap2)
    # V0 = V_ref/M4^2 at sigma=0 is the inner energy itself
    inner = v*np.prod(L)/np.prod(P0)
    out["minimum"] = dict(lengths=L.tolist(), shears=s.tolist(), V_over_M4_4=inner/M4sq, M4_l11=math.sqrt(M4sq), H_over_M4=math.sqrt(inner/M4sq/3))
    X, Y, U, Vv, F, W, Z = L
    a = 4*F/(X*Y); l = 8*q/(U*Vv*F*Z)
    out["a_over_ellB"] = a/l; out["square_fraction_left"] = (a-l)**2/a**2
    t = terms(L, s); C = -t["casimir"]
    out["budget_in_units_of_abs_casimir"] = {k: w/C for k, w in t.items()}
    out["budget_in_units_of_abs_casimir"]["square_remainder"] = (a-l)**2/4/C
    out["budget_in_units_of_abs_casimir"]["net"] = inner/C
    out["net_over_curvature"] = inner/t["curvature"]
    out["shortest_winding"] = float(min(math.sqrt((U*u)**2+(Vv*w)**2+(F*(tt-5/6*ss)+s[2]*W*ss)**2+(W*ss)**2+(Z*z)**2) for u, w, tt, ss, z in zip(*IM)))
    # second balance: rho scaling with the shears held at the minimum; energy in units of Vmin
    T = terms(L, s); A = ((a-l)**2/4+T["shear"]+T["wall"])/inner; B = (-T["casimir"]-T["V1"]-T["V2"])/inner; Cc = T["V3"]/inner
    st = sorted(((7*B+sg*math.sqrt(49*B*B-192*A*Cc))/(16*Cc))**(-1/3) for sg in (1, -1))
    f = lambda r: A/r**18-B/r**21+Cc/r**24
    out["second_balance"] = dict(A=A, B=B, C=Cc, AC_over_B2=A*Cc/B**2, window=[.25, 49/192], rho_min_max=st, V_min_max=[f(z) for z in st],
        curve=[[float(r), f(r)] for r in np.round(np.r_[np.arange(.95, 1.301, .025), np.arange(1.35, 2.01, .1)], 3)])
    out["mismatch_cost"] = "V rises by %.4g Vmin times (1 - a/ell_B)^2" % (l*l/4/inner)
    # first balance: fixed shape, in units of the curvature term at the minimum
    r = l/a
    out["first_balance_curve_L_over_L0"] = [[float(z), z**-9, -2*r*z**-12, r*r*z**-15, z**-9-2*r*z**-12+r*r*z**-15] for z in np.round(np.arange(.9, 1.61, .05), 2)]
    # b direction
    out["b_curve"] = [[float(b), V(L, s, b)/v] for b in np.round(np.arange(-.35, .351, .07), 2)]
    # Hessian in units of Vmin, log lengths and shears
    H = hess(x)*DS/v; sc = np.r_[np.ones(7), np.full(3, 1e3)]; H = H*np.outer(sc, sc); out["hessian_eigenvalues"] = np.linalg.eigvalsh(H).tolist()
    # neighbouring flux values, everything else refitted
    nb = {}
    for g in (geff-4, geff-2, geff, geff+2, geff+4):
        y = fit(x.copy(), g); nb[str(int(g+2))] = Vx(y, g)/v
    out["V_when_g_changes"] = nb
    # warp profile
    c = 32*q*X**2/(X*Y*U*Vv*Z); out["warp"] = dict(C=c, rms=c/math.sqrt(11520), max=c/96, min=c*(1/96-1/32), pole_7=math.pi/343, pole_16=math.pi/4096, K_zero_radius=math.pi**(1/3))
    out["aspect_XY"] = X/Y; out["aspect_formula"] = math.sqrt(6*W*W*Z/q+U*U/Vv**2)
    (HERE/"numbers.json").write_text(json.dumps(out, indent=1))
    for k in ('second_balance','mismatch_cost'): print(k, json.dumps(out[k]))
if __name__ == '__main__': main()
