import numpy as np, json, math, sys
from scipy.special import loggamma
from scipy.interpolate import CubicSpline
from concurrent.futures import ProcessPoolExecutor
CURVES={'11a3':((0,-1,1,0,0),11,0),'37a1':((0,0,1,-1,0),37,1),'389a1':((0,1,1,-2,0),389,2)}
def primes(n):
    s=np.ones(n,bool); s[:2]=0
    for i in range(2,int(n**.5)+1):
        if s[i]: s[i*i::i]=0
    return np.nonzero(s)[0]
def ap(a,p):
    a1,a2,a3,a4,a6=a
    if p==2: return 3-1-sum((y*y+a1*x*y+a3*y-(x**3+a2*x*x+a4*x+a6))%2==0 for x in range(2) for y in range(2))
    x=np.arange(p,dtype=np.int64); b2=a1*a1+4*a2;b4=2*a4+a1*a3;b6=a3*a3+4*a6
    f=(((4*x+b2)%p*x+2*b4)%p*x+b6)%p
    qr=-np.ones(p,int); qr[(x*x)%p]=1; qr[0]=0
    return -int(qr[f].sum())
def euler(a,N,m,nmax):
    b=np.zeros(nmax+1); b[1]=1
    for p in primes(nmax+1):
        p=int(p); A=ap(a,p); kmax=int(math.log(nmax)/math.log(p)+1e-9)
        if N%p==0: roots=[(A/math.sqrt(p))**m]
        else:
            t=math.acos(A/(2*math.sqrt(p))); roots=[np.exp(1j*(m-2*k)*t) for k in range(m+1)]
        c=np.zeros(kmax+1,complex); c[0]=1
        for r in roots:
            for k in range(1,kmax+1): c[k]+=r*c[k-1]
        new=b.copy()
        for k in range(1,kmax+1):
            idx=np.arange(1,nmax//p**k+1); idx=idx[idx%p!=0]
            new[idx*p**k]=b[idx]*c[k].real
        b=new
    return b
def logG(u,m):
    out=0
    for k in range((m+1)//2):
        v=u+(m-2*k)/2; out=out+math.log(2)-v*math.log(2*math.pi)+loggamma(v)
    if m%2==0:
        v=u+(m//2)%2; out=out-v/2*math.log(math.pi)+loggamma(v/2)
    return out
class L:
    def __init__(s,name,m):
        s.a,N,s.rank=CURVES[name]; s.m=m; s.N=N**m; nmax=[0,400,900,3000][m]
        s.b=euler(s.a,N,m,nmax)
        # phi(x) = inverse Mellin transform of the gamma factor
        lx=np.linspace(math.log(1e-4),math.log(60),6000); c=1.5; y=np.linspace(-60,60,6001); G=np.exp(logG(c+1j*y,m))*(y[1]-y[0])/(2*math.pi)
        if m==1: s.phi=lambda x:2*np.sqrt(x)*np.exp(-2*math.pi*x)
        else:
            lx=np.linspace(math.log(1e-4),math.log(12),4000)
            phi=np.array([(G*np.exp(-(c+1j*y)*l)).sum().real for l in lx]); sp=CubicSpline(lx,phi)
            s.phi=lambda x:np.where(np.log(x)<lx[-1],sp(np.minimum(np.log(x),lx[-1])),0.0)
        n=np.arange(1,nmax+1); s.th=lambda t:np.array([(s.b[1:]*s.phi(n*q/math.sqrt(s.N))).sum() for q in t])
        t=np.array([1.05,1.2,1.4]); r=s.th(1/t)/(t*s.th(t)); s.ratio=r; s.eps=round(r.mean())
        w=np.linspace(0,math.log(12*math.sqrt(s.N)),2401); s.w=w; s.tw=s.th(np.exp(w)); q=np.ones(2401);q[1:-1:2]=4;q[2:-1:2]=2; s.q=q*(w[1]-w[0])/3
    def Lam(s,u):
        u=np.asarray(u,complex); e=np.exp(np.multiply.outer(u,s.w))+s.eps*np.exp(np.multiply.outer(1-u,s.w)); return (e*s.tw*s.q).sum(-1)
    def val(s,u): u=np.asarray(u,complex); return s.Lam(u)*np.exp(-u/2*math.log(s.N)-logG(u,s.m))
    def zeros(s,T):
        t=np.arange(0.02,T,0.005); z=s.Lam(.5+1j*t)*np.exp(-logG(.5+1j*t,s.m).real); g=z.real if s.eps==1 else z.imag
        i=np.nonzero(g[:-1]*g[1:]<0)[0]; return [round(float(t[k]-g[k]*.005/(g[k+1]-g[k])),3) for k in i]
    def count(s,T):
        P=[(1.8-1j*T),(1.8+1j*T),(-.8+1j*T),(-.8-1j*T),(1.8-1j*T)]; tot=0
        for A,B in zip(P,P[1:]):
            u=A+(B-A)*np.linspace(0,1,1500); v=s.Lam(u); tot+=np.angle(v[1:]/v[:-1]).sum()
        return tot/(2*math.pi)
def job(k):
    name,m,T=k; o=L(name,m); z=o.zeros(T)
    r=dict(curve=name,m=m,eps=o.eps,fe=[round(float(x),5) for x in o.ratio],zeros=z,box=T,count=round(float(o.count(T)),3))
    if m==1:
        r['L2']=float(o.val(1.5).real); r['half']=float(o.val(.5+1e-9).real)
        if name!='389a1': r['an']=[int(round(o.b[n]*math.sqrt(n))) for n in range(1,61)]
        if name=='37a1' :
            r['grid']=np.round(np.abs(o.val(np.add.outer(np.linspace(-.5,1.5,21),1j*np.linspace(0,12,49)))),2).tolist()
    return r
def chunk(ps): return [ap(CURVES['37a1'][0],int(p)) for p in ps]
if __name__=='__main__':
    K=[('11a3',1,12),('37a1',1,11),('389a1',1,9),('11a3',2,8),('37a1',2,6),('11a3',3,5)]
    with ProcessPoolExecutor(6) as ex:
        out=list(ex.map(job,K)); P=primes(60000); P=P[P!=37]; A=np.array(sum(ex.map(chunk,np.array_split(P,48)),[]))
    th=np.arccos(A/(2*np.sqrt(P))); h=np.histogram(th,bins=24,range=(0,math.pi))[0]
    st={'primes':len(P),'hist24':h.tolist(),'mean_U':[round(float((np.sin((m+1)*th)/np.sin(th)).mean()),4) for m in range(1,6)]}
    hh=.3; S=[]
    for d in np.arange(0,10.6,.5):
        tot=ab=0
        for p,t in zip(np.append(P,37),np.append(th,np.nan)):
            for j in range(1,18):
                w=hh-abs(d-j*math.log(p))
                if j*math.log(p)>d+hh: break
                if w>0:
                    bb=2*math.cos(j*t) if p!=37 else (-1/math.sqrt(37))**j
                    tot+=math.log(p)*p**(-j/2)*bb*w; ab+=2*math.log(p)*p**(-j/2)*w
        S.append((float(d),round(tot,3),round(ab,2)))
    json.dump(dict(L=out,sato_tate=st,S_h=S),open(sys.argv[1],'w'))
    for r in out: print({k:v for k,v in r.items() if k!='grid'})
    print(st);print(S)
