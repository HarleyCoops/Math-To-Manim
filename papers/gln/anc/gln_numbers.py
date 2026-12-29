"""Numbers for the gln films. Nothing here comes from the Lean library; they illustrate known cases."""
import json, math
import numpy as np, mpmath as mp
N=4000
def primes(n):
    s=bytearray([1])*(n+1); s[0]=s[1]=0
    for i in range(2,int(n**.5)+1):
        if s[i]: s[i*i::i]=bytearray(len(s[i*i::i]))
    return [i for i in range(n+1) if s[i]]
def eta_prod(factors,n):
    """prod over (d,e) of prod_m (1-q^{dm})^e, coefficients to q^n (python ints)"""
    a=[0]*(n+1); a[0]=1
    for d,e in factors:
        for _ in range(e):
            for m in range(d,n+1,d):
                for k in range(n,m-1,-1): a[k]-=a[k-m]
    return a
P=primes(N); out={}
def shift(a): return [0]+a[:-1]
g23=shift(eta_prod([(1,1),(23,1)],N))      # eta(z)eta(23z), weight 1, level 23
f11=shift(eta_prod([(1,2),(11,2)],N))      # eta(z)^2 eta(11z)^2, weight 2, level 11
D=shift(eta_prod([(1,24)],1200))           # Delta, weight 12
roots={p:sum((x*x*x-x-1)%p==0 for x in range(p)) for p in P if p<1000}
bad=[p for p in roots if p!=23 and roots[p]-1!=g23[p]]
print('cubic mismatch',bad)
show=[p for p in P if p<=101]
out['cubic']={'primes':show,'roots_mod_p':[roots[p] for p in show],'a_p':[g23[p] for p in show]}
c={k:sum(1 for p in roots if p!=23 and roots[p]==k) for k in (0,1,3)}; t=sum(c.values())
out['cubic_density']={'primes_below_1000_without_23':t,'count_by_roots':c,'fraction':{k:round(v/t,3) for k,v in c.items()}}
def pts(p): # y^2+y=x^3-x^2
    from collections import Counter
    L=Counter((y*y+y)%p for y in range(p)); return 1+sum(L[(x**3-x*x)%p] for x in range(p))
out['E11']={'primes':show,'points':[pts(p) for p in show],'a_p':[f11[p] for p in show]}
print('E11 mismatch',[p for p in P if p<600 and p!=11 and p+1-pts(p)!=f11[p]])
print('tau',D[1:8]); q=[p for p in P if p<1200]
r=[D[p]/(2*p**5.5) for p in q]; out['tau_ratio']={'primes':show,'tau':[D[p] for p in show],'tau_over_2p^(11/2)':[round(D[p]/(2*p**5.5),4) for p in show],'max_abs_p<1200':round(max(map(abs,r)),4)}
th=np.array([math.acos(f11[p]/(2*p**.5)) for p in P if p!=11]); h,_=np.histogram(th,bins=12,range=(0,math.pi))
e=np.linspace(0,math.pi,13); F=lambda x:(x-math.sin(2*x)/2)/math.pi
out['sato_tate_E11']={'primes_below':N,'count':len(th),'hist_12_bins_fraction':[round(x/len(th),4) for x in h],'sin2_law':[round(F(e[i+1])-F(e[i]),4) for i in range(12)]}
# zeros: Lambda(t)=2*int_1^inf f(iy/sqrt N) y^{k/2-1/2...} cos(t log y); f=sum a_n exp(-2 pi n y/sqrt N)
def zeros(a,lev,k,T,sgn=1):
    x=np.linspace(0,math.log(60*math.sqrt(lev)/6.28+8),40001); y=np.exp(x)
    n=np.arange(1,400); F=np.zeros_like(y)
    for m in n:
        if a[m]: F+=a[m]*np.exp(-2*math.pi*m*y/math.sqrt(lev))
    w=F*y**(k/2); s=(x[1]-x[0])/3; W=np.ones(len(x)); W[1:-1:2]=4; W[2:-1:2]=2
    g=lambda t: 2*s*np.sum(W*w*np.cos(t*x))
    ts=np.arange(0.05,T,0.02); v=[g(t) for t in ts]; z=[]
    for i in range(len(ts)-1):
        if v[i]*v[i+1]<0:
            lo,hi=ts[i],ts[i+1]
            for _ in range(50):
                m=(lo+hi)/2
                if g(lo)*g(m)<=0: hi=m
                else: lo=m
            z.append(round((lo+hi)/2,4))
    return z
mp.mp.dps=15
out['zeros_zeta']=[round(float(mp.zetazero(i).imag),4) for i in range(1,11)]
out['zeros_g23']=zeros(g23,23,1,16); out['zeros_E11_centered']=zeros(f11,11,2,16)
json.dump(out,open(__file__.replace('.py','.json'),'w'),indent=1); print(json.dumps(out))
