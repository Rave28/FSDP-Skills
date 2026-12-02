"""Scalar ideal elastic-perfectly-plastic elements under monotone strain increments."""
from exact import q,need,arr,obj,main,F

def clamp(x,a,b):return min(max(x,a),b)

def solve(d):
    need(set(d)=={'elastic_k','elements','strain_path'},'required fields: elastic_k,elements,strain_path')
    k0=q(d['elastic_k']);need(k0>=0,'nonnegative elastic stiffness')
    path=[q(v) for v in arr(d['strain_path'],1,201,'strain_path')];e=path[0]
    elements=[];p=[]
    for el in arr(d['elements'],1,32,'elements'):
        need(set(obj(el))=={'k','yield','plastic0'},'element fields k,yield,plastic0 required')
        k,Y,p0=map(q,(el['k'],el['yield'],el['plastic0']));need(k>0 and Y>0 and abs(k*(e-p0))<=Y,'positive k,yield and admissible initial state required');elements.append((k,Y));p.append(p0)
    def energy(e,p):return k0*e*e/2+sum(k*(e-z)**2/2 for (k,Y),z in zip(elements,p))
    def record(e,p):
        stress=[k*(e-z) for (k,Y),z in zip(elements,p)]
        return {'strain':e,'plastic':list(p),'element_stress':stress,'stress':k0*e+sum(stress),'stored_energy':energy(e,p),'tangent_increasing':k0+sum(k for (k,Y),s in zip(elements,stress) if s<Y),'tangent_decreasing':k0+sum(k for (k,Y),s in zip(elements,stress) if s>-Y)}
    records=[dict(record(e,p),work=F(0),dissipation=F(0))];totalwork=F(0);totaldiss=F(0)
    for f in path[1:]:
        z=[clamp(x,f-Y/k,f+Y/k) for (k,Y),x in zip(elements,p)]
        diss=sum(Y*abs(y-x) for (k,Y),x,y in zip(elements,p,z));work=energy(f,z)-energy(e,p)+diss
        totalwork+=work;totaldiss+=diss;records.append(dict(record(f,z),work=work,dissipation=diss));p=z;e=f
    cycle=None
    if len(path)>1 and path[0]==path[-1]:
        # A composition of interval projections on the real line is itself an interval projection.
        a=[];b=[]
        for k,Y in elements:
            lo=path[0]-Y/k;hi=path[0]+Y/k
            for f in path[1:]:lo=clamp(lo,f-Y/k,f+Y/k);hi=clamp(hi,f-Y/k,f+Y/k)
            a.append(lo);b.append(hi)
        need(all(lo<=x<=hi for x,lo,hi in zip(p,a,b)),'cycle projection witness failure')
        cycle={'fixed_plastic_intervals':[[lo,hi] for lo,hi in zip(a,b)],'final_state_fixed_by_repetition':True,'scope':'same monotone segment endpoints repeated; independent parallel ideal elements'}
    return {'status':'EXACT_DECLARED_HISTORY','records':records,'total_work':totalwork,'total_dissipation':totaldiss,'stored_energy_change':records[-1]['stored_energy']-records[0]['stored_energy'],'closed_strain_cycle':cycle}
if __name__=='__main__':main(solve)
