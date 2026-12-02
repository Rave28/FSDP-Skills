"""Exact monotone piecewise-affine uniaxial assemblies and ideal energy relaxation."""
from exact import F,q,need,arr,main

def knots(x):
    p=[tuple(q(a) for a in arr(z,2,2,'knot')) for z in arr(x,2,40,'knots')];need(all(a[0]<b[0] for a,b in zip(p,p[1:])),'knots must have increasing abscissae');return p

def interp(p,x):
    need(p[0][0]<=x<=p[-1][0],'outside declared constitutive domain')
    for (a,b),(c,d) in zip(p,p[1:]):
        if a<=x<=c:return b+(d-b)*(x-a)/(c-a)
    raise AssertionError('unreachable')

def slopes(p,x):
    left=right=None
    for (a,b),(c,d) in zip(p,p[1:]):
        s=(d-b)/(c-a)
        if a<x<=c:left=s
        if a<=x<c:right=s
    return [left,right]

def integral(p,x):
    need(p[0][0]<=x<=p[-1][0],'integration domain');s=F(0)
    for (a,b),(c,d) in zip(p,p[1:]):
        if x<=a:break
        t=min(x,c);v=b+(d-b)*(t-a)/(c-a);s+=(t-a)*(b+v)/2
    return s

def assembly(d):
    members=[]
    for r in arr(d['members'],1,16,'members'):
        L,A=q(r['length']),q(r['area']);p=knots(r['law']);need(L>0 and A>0,'positive length and area required');need(all(a[1]<b[1] for a,b in zip(p,p[1:])),'strict monotonicity required')
        # force-displacement relation
        f=[(L*e,A*s) for e,s in p];members.append((L,A,p,f))
    U=q(d['displacement']);mode=d['mode']
    if mode=='series':
        inv=[[(y,x) for x,y in f] for _,_,_,f in members]
        lo=max(p[0][0] for p in inv);hi=min(p[-1][0] for p in inv)
        if lo>hi:return {'status':'NO_COMMON_FORCE_DOMAIN'}
        bs=sorted({lo,hi}|{x for p in inv for x,y in p if lo<=x<=hi})
        aggregate=[(sum(interp(p,f) for p in inv),f) for f in bs]
        if U<aggregate[0][0] or U>aggregate[-1][0]:return {'status':'OUTSIDE_COMPATIBLE_DOMAIN','displacement_domain':[aggregate[0][0],aggregate[-1][0]]}
        force=aggregate[0][1] if len(aggregate)==1 else interp(aggregate,U)
        us=[interp(p,force) for p in inv];fs=[force]*len(us)
    else:
        need(mode=='parallel','unknown assembly mode');fspec=[f for _,_,_,f in members]
        lo=max(p[0][0] for p in fspec);hi=min(p[-1][0] for p in fspec)
        if lo>hi:return {'status':'NO_COMMON_DISPLACEMENT_DOMAIN'}
        bs=sorted({lo,hi}|{x for p in fspec for x,y in p if lo<=x<=hi})
        aggregate=[(x,sum(interp(p,x) for p in fspec)) for x in bs]
        if not lo<=U<=hi:return {'status':'OUTSIDE_COMPATIBLE_DOMAIN','displacement_domain':[lo,hi]}
        us=[U]*len(members);fs=[interp(p,U) for p in fspec];force=sum(fs)
    details=[];energy=F(0)
    for (L,A,p,f),u,fo in zip(members,us,fs):
        e=u/L;W=A*L*integral(p,e);energy+=W
        details.append({'displacement':u,'strain':e,'force':fo,'stress':fo/A,'energy_from_lower_knot':W})
    assert (sum(us)==U and all(f==force for f in fs)) if mode=='series' else (all(u==U for u in us) and sum(fs)==force)
    return {'status':'EQUILIBRIUM','force':force,'tangent_left_right':slopes(aggregate,U),'energy_from_member_lower_knots':energy,'effective_force_displacement_law':aggregate,'members':details}

def relax(d):
    p=knots(d['energy']);x=q(d['mean']);need(p[0][0]<=x<=p[-1][0],'mean outside domain');h=[]
    for z in p:
        while len(h)>=2 and (h[-1][1]-h[-2][1])*(z[0]-h[-1][0]) >= (z[1]-h[-1][1])*(h[-1][0]-h[-2][0]):h.pop()
        h.append(z)
    for a,b in zip(h,h[1:]):
        if a[0]<=x<=b[0]:
            t=(x-a[0])/(b[0]-a[0]);s=(b[1]-a[1])/(b[0]-a[0]);intercept=a[1]-s*a[0];lower=s*x+intercept;uniform=interp(p,x)
            assert all(s*u+intercept<=v for u,v in p)
            return {'status':'RELAXED_OPTIMUM','energy':lower,'homogeneous_energy':uniform,'gain':uniform-lower,'phases':[a,b],'fractions':[1-t,t],'supporting_line':[s,intercept],'lower_hull':h}
    raise AssertionError('unreachable')

def solve(d):return relax(d) if d['mode']=='relax' else assembly(d)
if __name__=='__main__':main(solve)
