"""Exact two-axis reviewed joint validity envelope. Pure preview; no admission/effects."""
from copy import deepcopy
from fractions import Fraction as F
from itertools import combinations
from cognitive_workspace import (project, issues, need, digest, fact_ref, claim_ref,
                                 claim_identity, is_text, effect_issues)
from guarded_support import rational


def read_rows(rows, names, limit, allow_strict=False):
    need(isinstance(rows,list) and 0<len(rows)<=limit, 'row count')
    out=[]
    for row in rows:
        need(isinstance(row,dict) and set(row)=={'coefficients','rhs','relation'}, 'row shape')
        need(row['relation'] in (('<=','<') if allow_strict else ('<=',)), 'unsupported relation')
        c=row['coefficients'];need(isinstance(c,dict) and bool(c) and set(c)<=set(names),'axis mismatch')
        a,b=(rational(c.get(k,0)) for k in names)
        need(a or b,'zero normal')
        out.append((a,b,rational(row['rhs']),row['relation']))
    return out


def vertices(rows):
    """Rows (a,b,c,<=). Caller supplies bounded box constraints. Exact intersections.
    Includes degenerate feasible segments/singletons. No assertion for unbounded inputs.
    """
    pts=set()
    for (a,b,c,_),(d,e,f,_) in combinations(rows,2):
        det=a*e-b*d
        if not det:continue
        x,y=(c*e-b*f)/det,(a*f-c*d)/det
        if all(u*x+v*y<=w for u,v,w,_ in rows):pts.add((x,y))
    return sorted(pts)


def preview(workspace, certificate, expected_pin):
    p=project(workspace)
    out={'status':'HOLD','scope':deepcopy(workspace['scope']),'branch':workspace['branch'],
         'basis':workspace['mode'],'admission':'DRAFT_ONLY_REVIEW_REQUIRED','external_effects':'NONE',
         'unresolved_effects':sorted(k for k,e in workspace['effects'].items() if e['status'] in ('pending','unknown'))}
    try:
        c=workspace['claims'][certificate]
        need(claim_identity(c)==expected_pin and p[certificate]['status']=='SUPPORTED','theorem missing/stale/unsupported')
        need(c['contract']=='reviewed-affine-joint-envelope-2d-v1' and c['level']=='reviewed','wrong theorem contract')
        spec=c['value'];need(isinstance(spec,dict) and set(spec)=={'scope','binding','assertion','axes','relations','inequalities','effects'},'certificate shape')
        need(spec['scope']==workspace['scope'] and is_text(spec['binding']),'scope/binding mismatch')
        need(isinstance(spec['assertion'],dict) and set(spec['assertion'])=={'contract','value'},'assertion shape')
        axes=spec['axes'];need(isinstance(axes,dict) and len(axes)==2,'exactly two axes required');names=sorted(axes)
        refs=[claim_ref(workspace,certificate)];box=[]
        def admitted(k):
            f=workspace['facts'][k]; ref=fact_ref(workspace,k)
            need(not issues(workspace,[ref],p) and f.get('binding')==spec['binding'],'fact not admitted for this binding')
            refs.append(ref);return f['value']
        for k in names:
            desc=axes[k];need(is_text(k) and isinstance(desc,dict) and set(desc)=={'quantity','unit'} and all(map(is_text,desc.values())),'axis identity')
            v=admitted(k);need(isinstance(v,dict) and set(v)=={'quantity','unit','lo','hi'},'axis shape')
            need(all(v[x]==desc[x] for x in ('quantity','unit')),'axis quantity/unit mismatch')
            lo,hi=rational(v['lo']),rational(v['hi']);need(lo<=hi,'reversed bounds');box.append((lo,hi))
        (xl,xh),(yl,yh)=box
        rows=[(F(1),F(0),xh,'<='),(F(-1),F(0),-xl,'<='),(F(0),F(1),yh,'<='),(F(0),F(-1),-yl,'<=')]
        relations=spec['relations'];need(isinstance(relations,list) and 0<len(relations)<=8 and all(map(is_text,relations)) and len(set(relations))==len(relations) and not set(relations)&set(names),'relation identifiers')
        for k in relations:
            v=admitted(k);need(isinstance(v,dict) and set(v)=={'axes','inequalities'} and v['axes']==axes,'relation axis binding')
            rows.extend(read_rows(v['inequalities'],names,16))
        need(len(rows)<=68,'joint row limit')
        guards=read_rows(spec['inequalities'],names,128,True)
        gaps=effect_issues(workspace,spec['effects']);out.update(effect_gaps=gaps,theorem_pin=expected_pin)
        if gaps:return {**out,'status':'EFFECT_UNRESOLVED'}
        if spec['effects']:return {**out,'status':'EFFECT_BOUND_REVIEW_REQUIRED'}
        pts=vertices(rows)
        if not pts:return {**out,'status':'HOLD_INCONSISTENT_JOINT_DOMAIN','reason':'empty joint domain; no vacuous admission'}
        checks=[]
        for a,b,rhs,rel in guards:
            pt=max(pts,key=lambda t:a*t[0]+b*t[1]);v=a*pt[0]+b*pt[1]
            checks.append({'maximum':str(v),'rhs':str(rhs),'relation':rel,'satisfied':v<=rhs if rel=='<=' else v<rhs,
                           'witness':dict(zip(names,map(str,pt)))})
        out.update(checks=checks,vertices=[dict(zip(names,map(str,t))) for t in pts])
        if not all(r['satisfied'] for r in checks):return {**out,'status':'OUTSIDE_CERTIFIED_ENVELOPE'}
        out.update(status='ELIGIBLE_FOR_REVIEW',assertion=deepcopy(spec['assertion']),support=refs,
                   instance_sha256=digest({'scope':workspace['scope'],'branch':workspace['branch'],'mode':workspace['mode'],'support':refs,'assertion':spec['assertion']}))
        return out
    except (KeyError,TypeError,ValueError,AttributeError) as e:return {**out,'reason':str(e)}
