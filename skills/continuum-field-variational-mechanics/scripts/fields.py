#!/usr/bin/env python3
"""Exact bounded 1-D scalar field and coherent quarter-wave examples."""
import json, re, sys
from fractions import Fraction as F


def rat(x):
    if type(x) is int:
        if abs(x).bit_length()>256: raise ValueError('integer too large')
        return F(x)
    if not isinstance(x,str) or len(x)>80 or not re.fullmatch(r'[+-]?\d+(?:/\d+|\.\d+)?',x):
        raise ValueError('use finite exact rational strings or integers')
    return F(x)


def obj(pairs):
    d={}
    for k,v in pairs:
        if k in d: raise ValueError('duplicate key: '+k)
        d[k]=v
    return d


def keys(d, required):
    if not isinstance(d,dict) or set(d)!=set(required): raise ValueError('expected keys '+str(required))


def boundary(b):
    if b.get('kind')=='dirichlet':
        keys(b,['kind','value']);return ('D',rat(b['value']),F(0))
    if b.get('kind')=='natural':
        keys(b,['kind','h','g']);h,g=rat(b['h']),rat(b['g'])
        if h<0:raise ValueError('negative Robin coefficient outside coercive model')
        return ('N',h,g)
    raise ValueError('unknown boundary kind')


def linear(A,b):
    """Small exact nonsingular linear solve (used on reduced FE space)."""
    a=[list(row)+[v] for row,v in zip(A,b)];n=len(a)
    for j in range(n):
        p=next((i for i in range(j,n) if a[i][j]),None)
        if p is None: raise ArithmeticError('unexpected singular matrix')
        a[j],a[p]=a[p],a[j];w=a[j][j];a[j]=[v/w for v in a[j]]
        for i in range(n):
            if i!=j and a[i][j]:
                w=a[i][j];a[i]=[v-w*t for v,t in zip(a[i],a[j])]
    return [row[-1] for row in a]


def field(d):
    keys(d,['mode','lengths','conductivity','source','left','right'])
    if any(not isinstance(d[name],list) or not 1<=len(d[name])<=24 for name in ('lengths','conductivity','source')):raise ValueError('cell arrays must be lists of length 1..24')
    ell,k,f=([rat(x) for x in d[name]] for name in ('lengths','conductivity','source'))
    n=len(ell)
    if not 1<=n<=24 or len(k)!=n or len(f)!=n or min(ell)<=0 or min(k)<=0:raise ValueError('1..24 cells, positive lengths/conductivities, matching sources required')
    left,right=boundary(d['left']),boundary(d['right']);R=S=total=F(0)
    for L,K,G in zip(ell,k,f):
        R+=L/K;S+=(total*L+G*L*L/2)/K;total+=G*L
    # q=-k u', q'=f, u_R=u_0-R q_0-S.
    # Natural traction is k u' n, not physical outward q n.
    if left[0]=='D': A=[[F(1),F(0)]];rhs=[left[1]]
    else: A=[[left[1],F(1)]];rhs=[left[2]]
    if right[0]=='D': A.append([F(1),-R]);rhs.append(right[1]+S)
    else:
        h,g=right[1:];A.append([h,-1-h*R]);rhs.append(g+total+h*S)
    gauge=(left[0]==right[0]=='N' and left[1]==right[1]==0)
    if gauge:
        mismatch=left[2]+right[2]+total
        if mismatch:
            return {'status':'INCOMPATIBLE_NEUMANN_DATA','compatibility_residual':mismatch,'meaning':'No solution to declared field equation and both natural boundary conditions.'}
        u0,q0=F(0),left[2]
    else: u0,q0=linear(A,rhs)
    x=[F(0)];u=[u0];q=[q0];cells=[];energy=F(0);gap=F(0)
    for L,K,G in zip(ell,k,f):
        cells.append({'x_left':x[-1],'length':L,'u_coefficients_local_s':[u[-1],-q[-1]/K,-G/(2*K)],'q_coefficients_local_s':[q[-1],G]})
        energy+=(q[-1]**2*L+q[-1]*G*L**2+G**2*L**3/3)/(2*K)-G*(u[-1]*L-q[-1]*L**2/(2*K)-G*L**3/(6*K))
        gap+=G**2*L**3/(24*K)
        x.append(x[-1]+L);u.append(u[-1]-(q[-1]*L+G*L**2/2)/K);q.append(q[-1]+G*L)
    for b,v in ((left,u[0]),(right,u[-1])):
        if b[0]=='N':energy+=b[1]*v*v/2-b[2]*v
    for b,v,tr in ((left,u[0],q[0]),(right,u[-1],-q[-1])):
        assert v==b[1] if b[0]=='D' else b[1]*v+tr==b[2]
    # Independent weak-form assembly: P1 Galerkin on the supplied mesh.
    M=[[F(0)]*(n+1) for _ in range(n+1)];bvec=[F(0)]*(n+1);fixed={}
    for i,(L,K,G) in enumerate(zip(ell,k,f)):
        for j in (i,i+1):
            M[j][j]+=K/L; bvec[j]+=G*L/2
        M[i][i+1]-=K/L;M[i+1][i]-=K/L
    for j,B in ((0,left),(n,right)):
        if B[0]=='D':fixed[j]=B[1]
        else:M[j][j]+=B[1];bvec[j]+=B[2]
    if gauge:fixed[0]=F(0)
    free=[j for j in range(n+1) if j not in fixed]
    uf=linear([[M[i][j] for j in free] for i in free],[bvec[i]-sum(M[i][j]*v for j,v in fixed.items()) for i in free])
    v=[F(0)]*(n+1)
    for j,w in list(fixed.items())+list(zip(free,uf)):v[j]=w
    res=[sum(a*w for a,w in zip(row,v))-b for row,b in zip(M,bvec)]
    assert all(res[i]==0 for i in free) and (not gauge or res[0]==0)
    assert v==u
    e_fe=sum(v[i]*sum(M[i][j]*v[j] for j in range(n+1))/2-bvec[i]*v[i] for i in range(n+1))
    assert e_fe-energy==gap and q[-1]-q[0]==total
    return {'status':'EXACT_FIELD_CERTIFICATE','uniqueness':'modulo additive constant; gauge u(0)=0' if gauge else 'unique', 'nodes':x,'nodal_values':u,'interface_flux_q':q,'cells':cells,'outward_variational_traction':[q[0],-q[-1]],'outward_physical_flux':[-q[0],q[-1]],'integrated_source':total,'flux_balance_residual':q[-1]-q[0]-total,'exact_functional':energy,'p1_nodal_values':v,'p1_weak_residual':res,'p1_functional':e_fe,'p1_energy_gap':gap,'energy_seminorm_error_squared':2*gap,'scope':'Exact piecewise constant coefficients and sources, scalar 1-D weak solution; functional is not a universal physical energy.'}

# Rational complex pairs, time convention exp(i omega t), forward exp(-i k x).
Z=(F(0),F(0));I=(F(1),F(0))
def c(x): return (F(x),F(0))
def add(a,b):return (a[0]+b[0],a[1]+b[1])
def mul(a,b):return (a[0]*b[0]-a[1]*b[1],a[0]*b[1]+a[1]*b[0])
def mag2(a):return a[0]**2+a[1]**2
def div(a,b):
    d=mag2(b)
    if not d:raise ArithmeticError('zero complex divisor')
    return mul(a,(b[0]/d,-b[1]/d))
def sub(a,b):return add(a,(-b[0],-b[1]))

def stack(d):
    keys(d,['mode','left_impedance','right_impedance','layers'])
    zl,zr=rat(d['left_impedance']),rat(d['right_impedance'])
    if min(zl,zr)<=0 or not isinstance(d['layers'],list) or len(d['layers'])>24:raise ValueError('positive impedances; at most 24 layers')
    # Start with unit transmitted pressure, known right-going velocity, propagate right-to-left.
    a,b=I,c(1/zr);parsed=[]
    for lay in d['layers']:
        keys(lay,['impedance','quarter_turns']);z=rat(lay['impedance']);m=lay['quarter_turns']
        if z<=0 or type(m) is not int or m<0 or m>10**9:raise ValueError('positive impedance, integer phase in quarter turns')
        parsed.append((z,m%4))
    for z,m in reversed(parsed):
        cs=[1,0,-1,0][m];sn=[0,1,0,-1][m]
        a,b=add(mul(c(cs),a),mul((F(0),sn*z),b)),add(mul((F(0),F(sn)/z),a),mul(c(cs),b))
    t=div(c(2),add(a,mul(c(zl),b)));r=sub(mul(a,t),I)
    R=mag2(r);T=zl/zr*mag2(t)
    assert R+T==1 and mul(b,t)==div(sub(I,r),c(zl))
    zin=zr
    for z,m in reversed(parsed):
        if m%2:zin=z*z/zin
    assert r==c((zin-zl)/(zin+zl))
    return {'status':'EXACT_LOSSLESS_SCATTERING','input_impedance':zin,'pressure_reflection_re_im':r,'pressure_transmission_re_im':t,'reflected_power_fraction':R,'transmitted_power_fraction':T,'power_balance_residual':1-R-T,'scope':'Coherent normal-incidence lossless scalar acoustic waves at the declared frequency/phase; positive real impedances, layer phases integer multiples of pi/2.'}


def run(d):
    if not isinstance(d,dict):raise ValueError('expected object')
    if d.get('mode')=='field':return field(d)
    if d.get('mode')=='stack':return stack(d)
    raise ValueError('unsupported mode')


def encode(v):
    if isinstance(v,F):return str(v)
    raise TypeError(type(v).__name__)

if __name__=='__main__':
    try:
        if len(sys.argv)>2:raise ValueError('supply one JSON file or stdin')
        inp=open(sys.argv[1],encoding='utf8') if len(sys.argv)==2 else sys.stdin
        result=run(json.load(inp,object_pairs_hook=obj));print(json.dumps(result,default=encode,indent=2,sort_keys=True))
    except (ValueError,TypeError,KeyError,ZeroDivisionError,AttributeError,ArithmeticError,IndexError) as exc:
        print(json.dumps({'status':'INVALID_INPUT','reason':str(exc)}),file=sys.stderr);sys.exit(2)
