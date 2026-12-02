#!/usr/bin/env python3
"""Exact 1-D contact field and primal/dual gap on broken affine trials."""
import json, sys
from fractions import Fraction as F
from fields import rat, obj, boundary, field, encode


def solve(d):
    required={'lengths','conductivity','source','contact_resistance','left','right'}
    optional={'trial_traces','equilibrated_q0'}
    if type(d) is not dict or not required<=d.keys() or set(d)-required-optional:
        raise ValueError('unexpected or missing contact model fields')
    if any(type(d[k]) is not list for k in ('lengths','conductivity','source','contact_resistance')):
        raise ValueError('cell and contact arrays must be lists')
    n=len(d['lengths'])
    if not 1<=n<=24 or len(d['conductivity'])!=n or len(d['source'])!=n or len(d['contact_resistance'])!=n-1:
        raise ValueError('matching physical cell arrays and n-1 interface resistances required')
    L,K,G,R=([rat(x) for x in d[k]] for k in ('lengths','conductivity','source','contact_resistance'))
    if min(L)<=0 or min(K)<=0 or any(r<0 for r in R):raise ValueError('positive lengths/conductivity and nonnegative contact resistance required')
    if n+sum(r>0 for r in R)>24:raise ValueError('at most 24 physical plus positive-resistance virtual cells')
    left,right=boundary(d['left']),boundary(d['right'])
    # Virtual cells are a resistance-coordinate algebra device only. A zero-source
    # unit-k slab of length r eliminates exactly to the interface jump energy.
    ext=dict(mode='field',lengths=[],conductivity=[],source=[],left=d['left'],right=d['right']); indices=[]
    for i in range(n):
        indices.append(len(ext['lengths']))
        for k in ('lengths','conductivity','source'):ext[k].append(d[k][i])
        if i<n-1 and R[i]>0:
            ext['lengths'].append(d['contact_resistance'][i]);ext['conductivity'].append(1);ext['source'].append(0)
    base=field(ext)
    if base['status']=='INCOMPATIBLE_NEUMANN_DATA':return base
    exact=[base['nodal_values'][i:i+2] for i in indices]
    physical_nodes=[F(0)];flux=[base['interface_flux_q'][0]]
    for l,g in zip(L,G):physical_nodes.append(physical_nodes[-1]+l);flux.append(flux[-1]+g*l)
    jumps=[exact[i][1]-exact[i+1][0] for i in range(n-1)]
    assert jumps==[r*flux[i+1] for i,r in enumerate(R)]
    # Keep physical coordinates rather than reporting artificial contact lengths.
    cells=[dict(base['cells'][j],x_left=physical_nodes[i]) for i,j in enumerate(indices)]
    trial=[base['p1_nodal_values'][i:i+2] for i in indices]
    if 'trial_traces' in d:
        t=d['trial_traces']
        if type(t) is not list or len(t)!=n or any(type(p) is not list or len(p)!=2 for p in t):raise ValueError('one pair of affine trial traces per physical cell required')
        trial=[[rat(x) for x in p] for p in t]
    for B,v in ((left,trial[0][0]),(right,trial[-1][1])):
        if B[0]=='D' and v!=B[1]:raise ValueError('trial violates essential boundary value')
    for i,r in enumerate(R):
        if r==0 and trial[i][1]!=trial[i+1][0]:raise ValueError('trial jump across zero resistance')
    q0=rat(d['equilibrated_q0']) if 'equilibrated_q0' in d else flux[0]
    q=[q0+x-flux[0] for x in flux];traction=[q[0],-q[-1]]
    primal=dual=bulk_gap=contact_gap=boundary_gap=F(0)
    for i,(l,k,g) in enumerate(zip(L,K,G)):
        a,b=trial[i];slope=(b-a)/l;p=q[i]
        primal+=k*slope*slope*l/2-g*l*(a+b)/2
        flux_energy=(p*p*l+p*g*l*l+g*g*l**3/3)/(2*k)
        dual-=flux_energy
        bulk_gap+=k*slope*slope*l/2+slope*(p*l+g*l*l/2)+flux_energy
    for i,r in enumerate(R):
        if r:
            j=trial[i][1]-trial[i+1][0];p=q[i+1]
            primal+=j*j/(2*r);dual-=r*p*p/2;contact_gap+=(j-r*p)**2/(2*r)
    for B,v,t in ((left,trial[0][0],traction[0]),(right,trial[-1][1],traction[1])):
        if B[0]=='D':dual+=t*B[1]
        else:
            h,g=B[1:];primal+=h*v*v/2-g*v
            if not h:
                if t!=g:raise ValueError('equilibrated flux violates pure natural traction')
            else:dual-=(g-t)**2/(2*h);boundary_gap+=(h*v-g+t)**2/(2*h)
    gap=primal-dual;energy=base['exact_functional']
    assert min(bulk_gap,contact_gap,boundary_gap)>=0 and gap==bulk_gap+contact_gap+boundary_gap
    assert dual<=energy<=primal
    if 'trial_traces' not in d:assert primal==base['p1_functional']
    if q0==flux[0]:assert dual==energy
    return {'status':'EXACT_CONTACT_FIELD_CERTIFICATE','uniqueness':base['uniqueness'],'physical_nodes':physical_nodes,'exact_traces':exact,'flux_nodes':flux,'physical_cells':cells,'contact_jumps':jumps,'exact_functional':energy,'trial_traces':trial,'equilibrated_flux_nodes':q,'primal_upper':primal,'dual_lower':dual,'primal_dual_gap':gap,'gap_terms':{'bulk':bulk_gap,'contact':contact_gap,'boundary':boundary_gap},'energy_error_squared_bound':2*gap,'scope':'Exact scalar 1-D fixed linear contact law, no interfacial storage, positive piecewise-constant conductivity, piecewise-constant source, Dirichlet/nonnegative Robin/natural data; no physical validation.'}


if __name__=='__main__':
    try:
        if len(sys.argv)!=2:raise ValueError('supply one JSON file')
        with open(sys.argv[1],'rb') as f:raw=f.read(1000001)
        if len(raw)>1000000:raise ValueError('input too large')
        print(json.dumps(solve(json.loads(raw,object_pairs_hook=obj)),default=encode,indent=2,sort_keys=True))
    except (ValueError,TypeError,KeyError,ZeroDivisionError,AttributeError,ArithmeticError,IndexError,OSError) as exc:
        print(json.dumps({'status':'INVALID_INPUT','reason':str(exc)}),file=sys.stderr);sys.exit(2)
