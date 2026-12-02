"""Minimum timely structural measurement menu in the fixed pulse-routing model."""
from itertools import combinations
from sympy import Matrix
from exact_io import keys, arr, integer, cli
from compartment_transport import response


def solve(d):
    keys(d,['model','cutoff_slot','menu']);m=d['model']
    keys(m,['retention','export','loss','steps','sources','nominal','target'])
    cutoff=integer(d['cutoff_slot'],0,1000);menu=arr(d['menu']);integer(len(menu),0,12)
    ids=[];reads=[];eligible=[];late=[]
    for i,o in enumerate(menu):
        keys(o,['id','readout','available_slot']);n=o['id'];r=o['readout']
        if type(n) is not str or not n or n in ids:raise ValueError('invalid/duplicate measurement ID')
        av=integer(o['available_slot'],0,1000);t=integer(r['step'],0,m['steps'])
        complete=t if r.get('kind')=='stock' else t+1
        if av<complete:raise ValueError('result cannot precede acquisition completion')
        ids.append(n);reads.append(r)
        if av<=cutoff:eligible.append(i)
        else:late.append(n)
    all_rows=response(dict(m,mode='response',observations=reads));p=len(all_rows['target_row']);T=Matrix([all_rows['target_row']])
    def rankable(I):
        A=Matrix([all_rows['response_rows'][i] for i in I]) if I else Matrix.zeros(0,p)
        return A.col_join(T).rank()==A.rank()
    out={'late':late,'eligible':[ids[i] for i in eligible],'cutoff_slot':cutoff,'scope':'Declared exact routing and independent offered measurement rows, acquisition/result slots fixed; no actual measurements or feasibility of field access.'}
    for k in range(min(p,len(eligible))+1):
        for I in combinations(eligible,k):
            if rankable(I):
                r=response(dict(m,mode='response',observations=[reads[i] for i in I]));assert r['status']=='IDENTIFIED_LINEAR_TARGET'
                return dict(out,status='EXACT_MINIMUM_TIMELY_MENU',selected=[ids[i] for i in I],decoder=r['decoder'],nominal_target=r['nominal_target'])
    r=response(dict(m,mode='response',observations=[reads[i] for i in eligible]));assert r['status']=='NONIDENTIFIED_WITH_NONNEGATIVE_WITNESSES'
    return dict(out,status='NO_TIMELY_SUFFICIENT_MENU',selected=None,rival_sources=r['rival_sources'],rival_targets=r['rival_targets'],shared_nominal_observations=r['observation_values'])


if __name__=='__main__':cli(solve)
