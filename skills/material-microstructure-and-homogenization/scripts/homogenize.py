"""Exact rational 2D constitutive laminate and discrete periodic-cell correctors."""
from fractions import Fraction
import sympy as sp
from exact_io import q, arr, vec, keys, integer, cli


def rat(x):
    return sp.Rational(q(x))


def outmat(m):
    return [[str(m[i,j]) for j in range(m.cols)] for i in range(m.rows)]


def matrix(x,n,m):
    return sp.Matrix([[rat(z) for z in arr(r,m)] for r in arr(x,n)])


def laminate(d):
    keys(d, ['mode','layers'], ['normal','gradient'])
    layers=arr(d['layers']); integer(len(layers),1,32)
    weights=[]; tensors=[]
    for l in layers:
        keys(l,['fraction','tensor']); f=rat(l['fraction']); k=matrix(l['tensor'],2,2)
        if f<=0 or k!=k.T or k[0,0]<=0 or k.det()<=0: raise ValueError('positive fractions and SPD phase tensors required')
        weights.append(f); tensors.append(k)
    if sum(weights)!=1: raise ValueError('fractions must sum to one')
    n=matrix([d.get('normal',[1,0])],1,2).T
    if n.dot(n)!=1: raise ValueError('normal must be rational unit vector')
    r=sp.Matrix([[n[0],-n[1]],[n[1],n[0]]])
    ks=[r.T*k*r for k in tensors]
    h=sum(f/k[0,0] for f,k in zip(weights,ks))
    c=sum(f*k[0,1]/k[0,0] for f,k in zip(weights,ks))
    t=sum(f*(k[1,1]-k[0,1]**2/k[0,0]) for f,k in zip(weights,ks))
    eff=r*sp.Matrix([[1/h,c/h],[c/h,t+c*c/h]])*r.T
    g=matrix([d.get('gradient',[1,0])],1,2).T; gl=r.T*g
    jn=(gl[0]+c*gl[1])/h
    gs=[r*sp.Matrix([(jn-k[0,1]*gl[1])/k[0,0],gl[1]]) for k in ks]
    js=[k*v for k,v in zip(tensors,gs)]
    energy=sum(f*(v.T*k*v)[0] for f,k,v in zip(weights,tensors,gs))
    avg_g=sum((f*v for f,v in zip(weights,gs)),sp.zeros(2,1))
    avg_j=sum((f*v for f,v in zip(weights,js)),sp.zeros(2,1))
    upper=sum((f*k for f,k in zip(weights,tensors)),sp.zeros(2)); lower=sum((f*k.inv() for f,k in zip(weights,tensors)),sp.zeros(2)).inv()
    def psd(a): return a==a.T and a[0,0]>=0 and a[1,1]>=0 and a.det()>=0
    assert avg_g==g and avg_j==eff*g and all(n.dot(j)==jn for j in js) and energy==(g.T*eff*g)[0]
    assert psd(upper-eff) and psd(eff-lower)
    return {'status':'EXACT_LAMINATE','effective_tensor':outmat(eff),'phase_gradients':[outmat(v) for v in gs],'phase_fluxes':[outmat(v) for v in js],'energy':str(energy),'normal_flux':str(jn),'arithmetic_tensor_upper':outmat(upper),'harmonic_tensor_lower':outmat(lower),'balance_verified':True}


def periodic(d):
    keys(d,['mode','nodes','edges','measure'],['gradient','trial_potential','trial_flux'])
    n=integer(d['nodes'],1,24); edges=arr(d['edges']); m=integer(len(edges),1,96); vol=rat(d['measure'])
    if vol<=0: raise ValueError('positive cell measure required')
    B=sp.zeros(n,m); D=sp.zeros(m,2); weights=[]; adj=[set() for _ in range(n)]
    for i,e in enumerate(edges):
        keys(e,['tail','head','shift','conductance']); a=integer(e['tail'],0,n-1); b=integer(e['head'],0,n-1); k=rat(e['conductance']); shift=vec(e['shift'],2)
        if k<=0 or (a==b and not any(shift)): raise ValueError('positive conductance and nontrivial edge required')
        B[a,i]-=1; B[b,i]+=1; D[i,:]=sp.Matrix([[sp.Rational(x) for x in shift]]); weights.append(k); adj[a].add(b);adj[b].add(a)
    K=sp.diag(*weights); L=B*K*B.T; rhs=-B*K*D
    remaining=set(range(n)); gauges=[]
    while remaining:
        s=min(remaining); gauges.append(s); seen={s}; stack=[s]
        while stack:
            i=stack.pop()
            for j in adj[i]-seen: seen.add(j);stack.append(j)
        remaining-=seen
    free=[i for i in range(n) if i not in gauges]; U=sp.zeros(n,2)
    if free:
        M=L.extract(free,free).inv()*rhs.extract(free,[0,1])
        for i,a in enumerate(free): U[a,:]=M[i,:]
    E=D+B.T*U; J=K*E; eff=E.T*J/vol
    assert B*J==sp.zeros(n,2) and D.T*J/vol==eff and eff==eff.T
    g=matrix([d.get('gradient',[1,0])],1,2).T; exact=(g.T*eff*g)[0]; j=J*g
    p=matrix([d.get('trial_potential',[0]*n)],1,n).T; ep=D*g+B.T*p
    flux=matrix([d.get('trial_flux',[0]*m)],1,m).T
    if B*flux!=sp.zeros(n,1): raise ValueError('trial flux must satisfy exact node balance')
    lo=(2*(flux.T*D*g)[0]-(flux.T*K.inv()*flux)[0])/vol; hi=(ep.T*K*ep)[0]/vol
    at_opt=(2*(j.T*D*g)[0]-(j.T*K.inv()*j)[0])/vol
    assert lo<=exact<=hi and at_opt==exact
    return {'status':'EXACT_DISCRETE_CELL','effective_tensor':outmat(eff),'correctors':outmat(U),'edge_flux_columns':outmat(J),'gauge_nodes':gauges,'rank':eff.rank(),'null_directions':[outmat(v) for v in eff.nullspace()],'gradient_energy':str(exact),'trial_lower':str(lo),'trial_upper':str(hi),'optimal_dual':str(at_opt),'balance_verified':True}


def run(d):
    if d.get('mode')=='laminate': return laminate(d)
    if d.get('mode')=='periodic': return periodic(d)
    raise ValueError('unknown mode')

if __name__=='__main__': cli(run)
