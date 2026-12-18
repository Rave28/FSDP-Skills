"""Read-only screening of declared steady RO records. Not field admission or control."""
from fractions import Fraction as F
from itertools import product
import json, sys

def num(x):
    if isinstance(x,bool): raise ValueError('boolean is not a quantity')
    return F(str(x))

class I:
    def __init__(self,x):
        self.lo,self.hi=map(num,x if isinstance(x,list) else [x,x])
        if self.lo>self.hi: raise ValueError('reversed interval')
    @classmethod
    def make(cls,lo,hi): return cls([lo,hi])
    def __add__(a,b): return I.make(a.lo+b.lo,a.hi+b.hi)
    def __sub__(a,b): return I.make(a.lo-b.hi,a.hi-b.lo)
    def __mul__(a,b):
        v=[x*y for x,y in product((a.lo,a.hi),(b.lo,b.hi))]; return I.make(min(v),max(v))
    def __truediv__(a,b):
        if b.lo<=0: raise ValueError('denominator not strictly positive')
        return a*I.make(1/b.hi,1/b.lo)
    def zero(a): return a.lo<=0<=a.hi
    def show(a): return [float(a.lo),float(a.hi)]
    def exact(a): return [str(a.lo),str(a.hi)]

KEYS=('qf','qp','qc','cf','cp','cc','pf','pc','pp','delta_pi','tcf','power')
META=('configuration','boundary','coefficient_basis')

def parse(r):
    v={k:I(r[k]) for k in KEYS}
    for k,x in v.items():
        if x.lo<0: raise ValueError('negative '+k)
    for k in ('qf','qp','qc','cf','tcf'):
        if v[k].lo<=0: raise ValueError('nonpositive '+k)
    if v['qp'].hi>=v['qf'].lo: raise ValueError('recovery outside envelope')
    v['dp']=v['pf']-v['pc']
    if v['dp'].lo<0: raise ValueError('pressure drop uncertain sign')
    v['ndp']=(v['pf']+v['pc'])/I(2)-v['pp']-v['delta_pi']
    v['a_proxy']=v['qp']/(v['ndp']*v['tcf'])
    v['water_residual']=v['qf']-v['qp']-v['qc']
    v['salt_residual']=v['qf']*v['cf']-v['qp']*v['cp']-v['qc']*v['cc']
    v['recovery']=v['qp']/v['qf']; v['raw_salt_passage']=v['cp']/v['cf']
    v['sec_kwh_m3']=v['power']/v['qp']
    pkeys=('pump_power','pump_flow','pump_head')
    if any(k in r for k in pkeys):
        p,q,h=(I(r[k]) for k in pkeys)
        if min(p.lo,q.lo,h.lo)<=0: raise ValueError('nonpositive pump measurement')
        v['pump_efficiency']=q*h/I(36)/p
        v['remaining_power_kw']=v['power']-p
        if v['pump_efficiency'].hi>1 or v['remaining_power_kw'].lo<0:
            raise ValueError('pump envelope not established')
    return v

def joint_salt_range(v):
    """Exact range in the declared independent box after imposing qf=qp+qc.
    Flow polygon vertices include intersections with both feed-flow boundaries.
    Nonnegative flows imply salt residual extrema use concentration endpoints.
    """
    p,c,f=(v[k] for k in ('qp','qc','qf'))
    vertices=set(product((p.lo,p.hi),(c.lo,c.hi)))
    for q in (f.lo,f.hi):
        vertices.update((x,q-x) for x in (p.lo,p.hi))
        vertices.update((q-y,y) for y in (c.lo,c.hi))
    good=[(x,y) for x,y in vertices if p.lo<=x<=p.hi and c.lo<=y<=c.hi and f.lo<=x+y<=f.hi]
    if not good: return None
    cf,cp,cc=(v[k] for k in ('cf','cp','cc'))
    lo=min((x+y)*cf.lo-x*cp.hi-y*cc.hi for x,y in good)
    hi=max((x+y)*cf.hi-x*cp.lo-y*cc.lo for x,y in good)
    return I.make(lo,hi)

def assess(reference,current,threshold='0.9'):
    try:
        if any(not isinstance(r.get(k),str) or not r[k].strip() for r in (reference,current) for k in META):
            raise ValueError('missing comparison identity')
        if any(reference[k]!=current[k] for k in META) or any(r.get('steady') is not True for r in (reference,current)):
            return {'status':'NOT_COMPARABLE','reason':'declared configuration, boundary, coefficient basis or steady condition mismatch'}
        ref,cur=map(parse,(reference,current))
        jr,jc=map(joint_salt_range,(ref,cur))
        if jr is None or jc is None or not jr.zero() or not jc.zero():
            return {'status':'BALANCE_INCONSISTENT','reference_residuals':{k:ref[k].exact() for k in ('water_residual','salt_residual')},'current_residuals':{k:cur[k].exact() for k in ('water_residual','salt_residual')},'joint_salt_reference':jr.exact() if jr is not None else None,'joint_salt_current':jc.exact() if jc is not None else None}
        t=num(threshold)
        if t<=0: raise ValueError('screen threshold must be positive')
        ratio=cur['a_proxy']/ref['a_proxy']; sec_ratio=cur['sec_kwh_m3']/ref['sec_kwh_m3'] if ref['sec_kwh_m3'].lo>0 else None
        flag='BELOW_SCREEN' if ratio.hi<t else 'NOT_BELOW_SCREEN' if ratio.lo>=t else 'UNRESOLVED'
        limit=current.get('quality_limit')
        if limit is None: qflag='NOT_SPECIFIED'
        else:
            l=num(limit)
            if l<0: raise ValueError('negative quality limit')
            qflag='ABOVE_DECLARED_LIMIT' if cur['cp'].lo>l else 'NOT_ABOVE_DECLARED_LIMIT' if cur['cp'].hi<=l else 'UNRESOLVED'
        vals={k:cur[k] for k in ('ndp','dp','water_residual','salt_residual','recovery','raw_salt_passage','sec_kwh_m3','pump_efficiency','remaining_power_kw') if k in cur}
        vals['relative_performance']=ratio
        vals['joint_salt_residual_given_water']=jc
        if sec_ratio: vals['sec_ratio']=sec_ratio
        return dict(status='SCREENED',performance_flag=flag,quality_flag=qflag,balance_scope='NECESSARY_ONLY',joint_balance_scope='EXACT_FOR_DECLARED_BOX_BALANCES_ONLY',evidence_scope='DECLARED_INPUTS_NOT_AUTHENTICATED',model_scope='steady_volume_balance_lumped_proxy_outer_box',**{k:v.show() for k,v in vals.items()},exact_outer_intervals={k:v.exact() for k,v in vals.items()})
    except (ValueError,TypeError,KeyError,ZeroDivisionError,OverflowError) as e:
        return {'status':'INVALID_INPUT','reason':str(e)}

def choose_panel(worlds,menu,costs):
    """Exact fixed jointly offered panel optimum, deterministic categorical worlds."""
    try:
        if not worlds or not menu: raise ValueError('empty worlds or menu')
        ids=[w['id'] for w in worlds]
        if len(ids)!=len(set(ids)): raise ValueError('duplicate worlds')
        if any(not w['actions'] or any(not isinstance(a,str) for a in w['actions']) for w in worlds): raise ValueError('invalid action set')
        c={k:num(v) for k,v in costs.items()}
        if any(v<0 for v in c.values()): raise ValueError('negative cost')
        rows=[]
        for panel in menu:
            if len(set(panel))!=len(panel): raise ValueError('duplicate feature')
            cost=sum((c[k] for k in panel),F(0)); cells={}
            for w in worlds:
                label=tuple(w['obs'][k] for k in panel)
                if any(not isinstance(s,str) for s in label): raise ValueError('noncategorical observation')
                cells.setdefault(label,[]).append(w)
            groups=[]
            for key,ws in cells.items():
                common=set.intersection(*(set(w['actions']) for w in ws))
                groups.append({'outcome':list(key),'worlds':[w['id'] for w in ws],'common_actions':sorted(common)})
            rows.append({'panel':panel,'cost':float(cost),'exact_cost':str(cost),'sufficient':all(g['common_actions'] for g in groups),'cells':groups})
        good=[r for r in rows if r['sufficient']]
        if not good: return {'status':'NO_SUFFICIENT_PANEL','evaluated':rows}
        best=min(F(r['exact_cost']) for r in good)
        return {'status':'CONDITIONAL_OPTIMUM','cost':float(best),'exact_cost':str(best),'optimal_panels':[r for r in good if F(r['exact_cost'])==best],'evaluated':rows}
    except (KeyError,TypeError,ValueError,ZeroDivisionError,OverflowError) as e:
        return {'status':'INVALID_INPUT','reason':str(e)}

if __name__=='__main__':
    with open(sys.argv[1],encoding='utf-8') as f: d=json.load(f)
    if d['mode']=='screen': out=assess(d['reference'],d['current'],d.get('threshold','0.9'))
    elif d['mode']=='panel': out=choose_panel(d['worlds'],d['menu'],d['costs'])
    else: raise SystemExit('unknown mode')
    print(json.dumps(out,indent=2,ensure_ascii=False,allow_nan=False))
