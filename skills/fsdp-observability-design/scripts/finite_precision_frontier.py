"""Exact worst compatible scalar width frontier for finite deterministic panels."""
import argparse
import itertools
import json
from pathlib import Path
from finite_target_design import atom

MAX_MODELS=256
MAX_MEASUREMENTS=16

def need(ok,message):
    if not ok:
        raise ValueError(message)

def unique_object(pairs):
    d={}
    for k,v in pairs:
        need(k not in d,'duplicate JSON key')
        d[k]=v
    return d

def analyze(d):
    need(isinstance(d,dict) and {'models','measurements'}<=set(d)<={'models','measurements','observations','tolerance'},'invalid input fields')
    models=d['models'];meas=d['measurements'];obs=d.get('observations',{})
    need(isinstance(models,list) and isinstance(meas,dict) and isinstance(obs,dict),'invalid input types')
    t={}
    for m in models:
        need(isinstance(m,dict) and set(m)=={'id','target'},'invalid model')
        w=m['id'];v=m['target']
        need(isinstance(w,str) and w and w not in t and type(v) is int,'unique model ID and integer target required')
        t[w]=v
    typed={}
    for q,out in meas.items():
        need(isinstance(q,str) and q and isinstance(out,dict) and set(out)==set(t),'each measurement must cover all models')
        typed[q]={w:atom(x) for w,x in out.items()}
    need(set(obs)<=set(meas),'unknown observed measurement')
    observed={q:atom(x) for q,x in obs.items()}
    tol=d.get('tolerance')
    if 'tolerance' in d:
        need(type(tol) is int and tol>=0,'tolerance must be a nonnegative integer')
    W=sorted(w for w in t if all(typed[q][w]==v for q,v in observed.items()))
    names=sorted(set(meas)-set(obs))
    result={'scope':'DECLARED_FINITE_DETERMINISTIC_FIXED_PANELS_ONLY','feasible_models':W}
    if not W:
        return result|{'status':'INCONSISTENT_DATA'}
    if len(t)>MAX_MODELS or len(names)>MAX_MEASUREMENTS:
        return result|{'status':'SEARCH_LIMIT'}
    allbits=(1<<len(names))-1
    # Every world is compatible with itself, so a zero-width fiber has a witness.
    best=[(0,W[0],W[0])]*(allbits+1)
    for a,b in itertools.combinations(W,2):
        mask=sum(1<<i for i,q in enumerate(names) if typed[q][a]!=typed[q][b])
        gap=abs(t[a]-t[b])
        if gap>best[mask][0]:
            best[mask]=(gap,a,b)
    # Subset maximum: after completing bit i, all subsets differing only on
    # processed coordinates have contributed to the value at each mask.
    for i in range(len(names)):
        bit=1<<i
        for m in range(allbits+1):
            if m&bit and best[m^bit][0]>best[m][0]:
                best[m]=best[m^bit]
    entries=[None]*(len(names)+1)
    for s in range(allbits+1):
        gap,a,b=best[allbits^s]
        count=s.bit_count()
        row=entries[count]
        if row is None or gap<row['worst_width']:
            entries[count]={'count':count,'measurements':[q for i,q in enumerate(names) if s&(1<<i)],
                            'worst_width':gap,'witness':[a,b],'optimal_panel_count':1}
        elif gap==row['worst_width']:
            row['optimal_panel_count']+=1
    for row in entries:
        # Exact absolute-error radius is width/2; preserve rational arithmetic.
        w=row['worst_width'];row['minimax_absolute_error']={'numerator':w//2 if w%2==0 else w,'denominator':1 if w%2==0 else 2}
    result.update(status='FRONTIER_FOUND',frontier=entries,
                  strict_improvement_counts=[r['count'] for i,r in enumerate(entries) if i==0 or r['worst_width']<entries[i-1]['worst_width']],
                  full_menu_irreducible_width=entries[-1]['worst_width'])
    if 'tolerance' in d:
        result['tolerance']=tol
        result['minimum_count_for_tolerance']=next((r['count'] for r in entries if r['worst_width']<=tol),None)
    return result

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--input',required=True,type=Path);a=p.parse_args()
    try:
        need(a.input.stat().st_size<=8_000_000,'input too large')
        print(json.dumps(analyze(json.loads(a.input.read_text(),object_pairs_hook=unique_object)),indent=2,sort_keys=True))
    except (ValueError,TypeError,OSError) as e:
        print(json.dumps({'status':'INPUT_ERROR','message':str(e)}))
        return 2
    return 0

if __name__=='__main__':
    raise SystemExit(main())
