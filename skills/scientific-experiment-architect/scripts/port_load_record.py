"""Conditional exact port-load analysis; does not admit a physical model."""
import json
import sys
from fractions import Fraction as Q
from pathlib import Path
from hybrid_thermal import (local_admittance, recover_hybrid, dual_load_admittance,
                            visible_modes, visible_modes_unscaled)


def exact(x):
    if type(x) not in (int,str):
        raise ValueError('use exact rational strings or integers, not floats/bools')
    return Q(x)


def analyze(d):
    if not isinstance(d,dict):raise ValueError('record must be an object')
    mode=d.get('mode')
    if mode not in ('ideal','dual','hybrid'):raise ValueError('unknown mode')
    extra='masses' if mode=='dual' else 'lambda'
    if set(d)!={'mode','samples',extra}:raise ValueError('unexpected record fields')
    rows=d['samples']; width=3 if mode=='ideal' else 4
    if not isinstance(rows,list) or not 2<=len(rows)<=64 or any(not isinstance(r,list) or len(r)!=width for r in rows):
        raise ValueError('expected 2 to 64 rows of declared width')
    p=sorted(tuple(map(exact,r)) for r in rows)
    if len({r[0] for r in p})!=len(p) or any(r[0]<=0 or any(not 0<x<=1 for x in r[1:]) for r in p):
        raise ValueError('distinct positive frequencies and normalized values in (0,1] required')
    ans={'status':'CONDITIONAL_RESULT','mode':mode,'physical_admission':False,
         'scope':'Exact arithmetic conditional on the declared passive port and unchanged external transfer model.'}
    if mode=='hybrid':
        values=recover_hybrid(p,exact(d['lambda']))
        ans['parameters']=dict(zip(('a','b','cd','heater_time','sensor_time','local_area_fraction'),map(str,values)))
        return ans
    if mode=='dual':
        m=d['masses']
        if not isinstance(m,list) or len(m)!=2:raise ValueError('two masses required')
        m1,m2=map(exact,m)
        points=[(s,*dual_load_admittance(s,b/l1,b/l2,m1,m2)) for s,b,l1,l2 in p]
        ans['points']=[{'s':str(s),'Y':str(y),'contact':str(k)} for s,y,k in points]
        if len({k for s,y,k in points})!=1:
            ans.update(status='CONTACT_MISMATCH',scope='Recovered contact is not constant; no shared-contact rank conclusion.')
            return ans
        ans['contact']=str(points[0][2]); pairs=[(s,y) for s,y,k in points]
        ranker=visible_modes_unscaled
    else:
        pairs=[(s,local_admittance(s,b,l,exact(d['lambda']))) for s,b,l in p]
        if any(t<=0 for s,t in pairs):raise ValueError('nonpositive normalized port admittance')
        ans['points']=[{'s':str(s),'t':str(t)} for s,t in pairs];ranker=visible_modes
    n=len(pairs)-len(pairs)%2
    count,lower=ranker(pairs[:n])
    ans.update(rank_sample_count=n,visible_hidden_rates={'count':count,'lower_bound_only':lower})
    return ans


def unique(pairs):
    d={}
    for k,v in pairs:
        if k in d:raise ValueError('duplicate JSON key')
        d[k]=v
    return d


def main():
    try:
        if len(sys.argv)!=2:raise ValueError('usage: port_load_record.py EXAMPLE.json')
        path=Path(sys.argv[1]);
        if path.stat().st_size>262144:raise ValueError('record too large')
        out=analyze(json.loads(path.read_text(encoding='utf-8'),object_pairs_hook=unique))
    except (ValueError,TypeError,KeyError,ZeroDivisionError,OSError) as exc:
        print(json.dumps({'status':'INVALID_OR_INCOMPATIBLE_RECORD','reason':str(exc)}))
        return 2
    print(json.dumps(out,indent=2,sort_keys=True))
    return 0 if out['status']=='CONDITIONAL_RESULT' else 3

if __name__=='__main__':sys.exit(main())
