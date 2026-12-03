#!/usr/bin/env python3
"""Scalar envelope control: exact rational corridor; numerical catalytic formula.
No uncertain-dynamics guarantee, deployment or physical model validation.
"""
import json
import math
import sys
from fractions import Fraction as F
from pathlib import Path


class InputError(ValueError):
    pass


def fields(d, required, optional=()):
    if not isinstance(d, dict) or not set(required) <= d.keys() or not d.keys() <= set(required) | set(optional):
        raise InputError('unexpected or missing fields')


def rat(x):
    if type(x) is int:
        if x.bit_length() > 160:
            raise InputError('integer too large')
        return F(x)
    if isinstance(x, F):
        if max(x.numerator.bit_length(), x.denominator.bit_length()) > 160:
            raise InputError('rational too large')
        return x
    if not isinstance(x, str) or len(x) > 64:
        raise InputError('use an integer or exact integer/fraction string')
    parts = x.split('/')
    if len(parts) not in (1, 2) or any(not p.removeprefix('-').isascii() or not p.removeprefix('-').isdigit() for p in parts):
        raise InputError('invalid rational literal')
    try:
        return F(x)
    except (ValueError, ZeroDivisionError) as e:
        raise InputError('invalid rational') from e


def interval(x):
    if not isinstance(x, list) or len(x) != 2:
        raise InputError('expected closed interval [lo,hi]')
    lo, hi = map(rat, x)
    if lo > hi:
        raise InputError('reversed interval')
    return lo, hi


def corridor(d):
    """For b'=v in [-down,up], find pointwise closest feasible stock to peak.
    Minimize sum integral weight*(b-peak)^2 with endpoint interval, fixed bounds.
    Exact for all admissible absolutely continuous paths, not just sampled knots.
    """
    fields(d, ['mode', 'initial', 'stock', 'terminal', 'peak', 'periods'])
    lo, hi = interval(d['stock'])
    zl, zh = interval(d['terminal'])
    x0, q = rat(d['initial']), rat(d['peak'])
    if not lo <= x0 <= hi or not lo <= zl <= zh <= hi:
        raise InputError('initial and terminal interval must lie inside stock bounds')
    periods = d['periods']
    if not isinstance(periods, list) or not 1 <= len(periods) <= 128:
        raise InputError('1..128 periods required')
    rows = []
    for p in periods:
        fields(p, ['duration','up','down'], ['weight'])
        dt, up, down, w = (rat(p['duration']),rat(p['up']),rat(p['down']),rat(p.get('weight',1)))
        if dt <= 0 or min(up,down,w) < 0:
            raise InputError('positive duration and nonnegative rates/weight required')
        rows.append((dt,up,down,w))
    T = sum(r[0] for r in rows)
    total_up = sum(dt*up for dt,up,down,w in rows)
    total_down = sum(dt*down for dt,up,down,w in rows)
    reachable = [max(lo,x0-total_down), min(hi,x0+total_up)]
    if max(reachable[0],zl) > min(reachable[1],zh):
        return {'status':'INFEASIBLE_DECLARED_ENDPOINT','reachable_terminal':reachable,'terminal_requirement':[zl,zh]}
    # Every line is represented by value at start of period, slope.
    t = F(0); cu = cd = F(0); loss = F(0); segments = []
    for index,(dt,up,down,w) in enumerate(rows):
        lower = [(lo,F(0)),(x0-cd,-down),(zl-total_up+cu,up)]
        upper = [(hi,F(0)),(x0+cu,up),(zh+total_down-cd,-down)]
        lines = lower+upper+[(q,F(0))]
        cuts = {F(0),dt}
        for j,(a,b) in enumerate(lines):
            for c,e in lines[j+1:]:
                if b != e:
                    s=(c-a)/(b-e)
                    if 0 < s < dt:
                        cuts.add(s)
        def val(s):
            l=max(a+b*s for a,b in lower); h=min(a+b*s for a,b in upper)
            if l>h:
                raise ArithmeticError('inconsistent reachability corridor')
            return min(max(q,l),h)
        points=sorted(cuts)
        for a,b in zip(points,points[1:]):
            xa,xb=val(a),val(b); h=b-a; v=(xb-xa)/h
            if not -down<=v<=up or not lo<=xa<=hi or not lo<=xb<=hi:
                raise ArithmeticError('unrealizable envelope')
            if segments and segments[-1]['end_stock']!=xa:
                raise ArithmeticError('discontinuous envelope')
            ea,eb=xa-q,xb-q
            local=w*h*(ea*ea+ea*eb+eb*eb)/3
            loss+=local
            if segments and segments[-1]['period']==index and segments[-1]['rate']==v:
                segments[-1]['end_time']=t+b; segments[-1]['end_stock']=xb; segments[-1]['loss']+=local
            else:
                segments.append({'period':index,'start_time':t+a,'end_time':t+b,'start_stock':xa,'end_stock':xb,'rate':v,'loss':local})
        t+=dt; cu+=dt*up; cd+=dt*down
    if segments[0]['start_stock']!=x0 or not zl<=segments[-1]['end_stock']<=zh:
        raise ArithmeticError('endpoint witness mismatch')
    return {'status':'EXACT_DECLARED_OPTIMUM','horizon':T,'minimum_loss':loss,'final_stock':segments[-1]['end_stock'],'reachable_terminal':reachable,'unique_stock_path_certified':all(w>0 for dt,up,down,w in rows),'segments':segments,'scope':'Known scalar rate bounds; no terminal cost beyond terminal interval; not a robust uncertain-dynamics policy.'}


def catalytic(d):
    """Evaluate the admitted analytic theorem, with a bounded numeric domain."""
    fields(d,['mode','lambda','horizon'])
    lam,T=map(float,(rat(d['lambda']),rat(d['horizon'])))
    if not (0<=T<=1e4 and (T==0 or T>=1e-6) and (lam==0 or 1e-8<=lam<=1e4)):
        raise InputError('numeric scope: T=0 or 1e-6..1e4; lambda=0 or 1e-8..1e4')
    a=1+lam
    def rise(q): return -math.log1p(-lam*q)/lam if lam else q
    def fall(q): return (math.log1p(q)-math.log1p(-lam*q))/a
    def time(q): return rise(q)+fall(q)
    if lam:
        qstar=1/(lam*(math.sqrt(1+1/lam)+1))
        Tc=time(qstar)
    else:
        qstar=None; Tc=None
    if T==0:
        q=r=h=m=0.; u=None
    elif Tc is not None and T>Tc:
        q=qstar; r=rise(q); h=fall(q); m=T-r-h; u=a*q/(1+q)
    else:
        lo=0.; hi=min(T,qstar) if qstar is not None else T
        for _ in range(100):
            q=(lo+hi)/2
            if time(q)<T: lo=q
            else: hi=q
        q=(lo+hi)/2; r=rise(q); h=T-r; m=0.; u=None
    value=q*q/(1+q)+(q*(1-lam*q)/(1+q))*m
    phases=[{'allocation':1.,'duration':r}]
    if m>0: phases.append({'allocation':u,'duration':m})
    phases.append({'allocation':0.,'duration':h})
    return {'status':'ANALYTIC_OPTIMUM_NUMERIC_EVALUATION','lambda':lam,'horizon':T,'peak':q,'critical_time':Tc,'value':value,'terminal_stock':q*math.exp(-a*h),'phases':phases,'scope':'Normalized source model; positive rates, zero initial stocks, inexhaustible precursor, divisible control, no switching cost or residual credit. Floating-point evaluation, not an interval certificate.'}


def solve(d):
    if not isinstance(d,dict): raise InputError('expected object')
    if d.get('mode')=='corridor': return corridor(d)
    if d.get('mode')=='catalytic': return catalytic(d)
    raise InputError('unknown mode')


def unique_keys(pairs):
    out={}
    for k,v in pairs:
        if k in out: raise InputError('duplicate JSON key')
        out[k]=v
    return out


def main():
    try:
        if len(sys.argv)!=2: raise InputError('usage: stock_envelope.py INPUT.json')
        p=Path(sys.argv[1])
        if p.stat().st_size>256*1024: raise InputError('input too large')
        d=json.loads(p.read_text(),object_pairs_hook=unique_keys,parse_constant=lambda s: (_ for _ in ()).throw(InputError('nonfinite number')))
        result=solve(d)
        print(json.dumps(result,default=str,indent=2,allow_nan=False))
        return 3 if result['status']=='INFEASIBLE_DECLARED_ENDPOINT' else 0
    except (OSError,ValueError,TypeError,ArithmeticError) as e:
        print(json.dumps({'status':'INVALID_OR_NUMERIC_FAILURE','detail':str(e)}))
        return 2


if __name__=='__main__': sys.exit(main())
