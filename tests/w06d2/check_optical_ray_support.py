"""Public synthetic oracle: direct propagation and intersection of constraint lines."""
from fractions import Fraction as F
from itertools import combinations
from random import Random
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'skills/optical-system-synthesis/scripts'))
import ray_support

def trace(es,n,y,u):
    yield y,u,n
    for e in es:
        k=e['kind']
        if k=='drift':y+=F(e['length'])*u/n
        elif k=='lens':u-=F(e['power'])*y
        elif k=='interface':
            m=F(e['out_index']);u-=(m-n)*F(e['curvature'])*y;n=m
        yield y,u,n

def dot(a,b,x,y):return a*x+b*y
rng=Random(72231)
for case in range(160):
    Y,U=F(rng.randrange(5),4),F(rng.randrange(5),8)
    n=F(rng.choice([1,2,3]),2)
    es=[]
    for k in range(rng.randrange(1,7)):
        kind=rng.choice(['drift','lens','interface','stop']);e={'kind':kind}
        if kind=='drift':e['length']=str(F(rng.randrange(5),2))
        if kind=='lens':e['power']=str(F(rng.randrange(-3,4),2))
        if kind=='interface':e.update(out_index=str(F(rng.choice([1,2,3]),2)),curvature=str(F(rng.randrange(-3,4),2)))
        if kind=='stop' or rng.random()<0.75:e['aperture']=str(F(rng.randrange(6),4))
        es.append(e)
    basis1=list(trace(es,n,F(1),F(0)));basis2=list(trace(es,n,F(0),F(1)))
    lines=[(1,0,Y),(-1,0,Y),(0,1,U),(0,-1,U)]
    for i,e in enumerate(es,1):
        if 'aperture' in e:
            a,b=basis1[i][0],basis2[i][0];c=F(e['aperture']);lines.extend([(a,b,c),(-a,-b,c)])
    vertices=set()
    for (a,b,c),(d,e,f) in combinations(lines,2):
        det=a*e-b*d
        if det:
            x,y=F(c*e-b*f)/det,F(a*f-c*d)/det
            if all(dot(p,q,x,y)<=r for p,q,r in lines):vertices.add((x,y))
    assert vertices, case
    result=ray_support.run(dict(mode='chain',input_index=str(n),ray_box=[str(Y),str(U)],elements=es))
    actual=set(map(tuple,result['input_polygon']))
    assert actual==vertices,(case,actual,vertices)
    observed=[list(trace(es,n,x,y)) for x,y in vertices]
    for key,fun in [('output_height',lambda t:t[-1][0]),('output_reduced_angle',lambda t:t[-1][1]),('output_physical_angle',lambda t:t[-1][1]/t[-1][2])]:
        vals=[fun(t) for t in observed];assert result[key]['range']==[min(vals),max(vals)],(case,key)
    assert result['max_abs_physical_angle_among_admitted']==max(abs(u/nn) for t in observed for _,u,nn in t),case
    # Compare rank/dimension directly, not from polygon's own area formula.
    origin=next(iter(vertices)); diffs=[(x-origin[0],y-origin[1]) for x,y in vertices]
    dim=2 if any(a*d-b*c for (a,b),(c,d) in combinations(diffs,2)) else int(len(vertices)>1)
    assert result['dimension']==dim,case
print('PASS 160 deterministic synthetic chains: independent exact half-plane vertex enumeration and direct scalar propagation; all joint vertices, ranges, angle bounds and dimensions match.')
