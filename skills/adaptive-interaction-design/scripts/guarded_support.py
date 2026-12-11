"""Reviewed affine validity envelopes; fresh support previews, never silent pin substitution.
The domain owner must establish the theorem and independence/completeness of the box.
Pure rational arithmetic. No evidence authentication, admission, storage, or effects.
"""
from fractions import Fraction
from copy import deepcopy
from cognitive_workspace import (project, issues, need, digest, fact_ref, claim_ref,
                                 claim_identity, is_text, effect_issues)


def rational(x):
    need(type(x) is int or isinstance(x,str), 'exact integer/rational string required')
    need(len(str(x))<=100, 'rational length limit')
    try:return Fraction(x)
    except (ValueError,ZeroDivisionError):raise ValueError('invalid rational')


def preview(workspace, certificate, expected_pin):
    """Return a *candidate* support group with current exact pins, not an admitted claim.
    Certificate must be a supported reviewed theorem claim, independently pinned.
    Fact values are {quantity, unit, lo, hi}; all combinations in box are covered.
    A failed guard is NOT a refutation. Existing effects stay visible.
    """
    p=project(workspace)
    # Keep unresolved effects visible even on a failed check.
    out={'status':'HOLD','basis':workspace['mode'],'scope':deepcopy(workspace['scope']),
         'branch':workspace['branch'],'external_effects':'NONE','admission':'DRAFT_ONLY_REVIEW_REQUIRED',
         'unresolved_effects':sorted(k for k,e in workspace['effects'].items() if e['status'] in ('pending','unknown'))}
    try:
        c=workspace['claims'][certificate]
        need(claim_identity(c)==expected_pin and p[certificate]['status']=='SUPPORTED','theorem missing/stale/unsupported')
        need(c['contract']=='reviewed-affine-validity-envelope-v1' and c['level']=='reviewed','wrong theorem contract')
        spec=c['value']; need(isinstance(spec,dict) and set(spec)=={'scope','assertion','axes','inequalities','effects'},'certificate shape')
        need(spec['scope']==workspace['scope'],'certificate scope mismatch')
        need(isinstance(spec['assertion'],dict) and set(spec['assertion'])=={'contract','value'},'assertion shape')
        axes=spec['axes']; need(isinstance(axes,dict) and 0<len(axes)<=32,'axis count')
        refs=[claim_ref(workspace,certificate)]; box={}
        for k,desc in axes.items():
            need(is_text(k) and isinstance(desc,dict) and set(desc)=={'quantity','unit'} and all(map(is_text,desc.values())),'axis identity')
            f=workspace['facts'][k]; ref=fact_ref(workspace,k)
            need(not issues(workspace,[ref],p),'axis not admitted')
            v=f['value'];need(isinstance(v,dict) and set(v)=={'quantity','unit','lo','hi'},'axis record shape')
            need(all(v[k]==desc[k] for k in ('quantity','unit')),'axis quantity/unit mismatch')
            lo,hi=rational(v['lo']),rational(v['hi']);need(lo<=hi,'reversed bounds')
            refs.append(ref);box[k]=(lo,hi)
        inequalities=spec['inequalities'];need(isinstance(inequalities,list) and 0<len(inequalities)<=128,'inequality count')
        rows=[]
        for row in inequalities:
            need(isinstance(row,dict) and set(row)=={'coefficients','rhs','relation'},'inequality shape')
            coeff=row['coefficients'];need(isinstance(coeff,dict) and bool(coeff) and set(coeff)<=set(box),'unknown axis')
            need(row['relation'] in ('<=','<'),'inequality relation')
            co={k:rational(v) for k,v in coeff.items()};need(any(co.values()),'zero inequality')
            witness={k:box[k][int(a>=0)] for k,a in co.items()}
            maximum=sum((a*witness[k] for k,a in co.items()),Fraction(0));rhs=rational(row['rhs'])
            valid=maximum<=rhs if row['relation']=='<=' else maximum<rhs
            rows.append({'maximum':str(maximum),'rhs':str(rhs),'relation':row['relation'],'satisfied':valid,'box_corner':{k:str(v) for k,v in witness.items()}})
        gaps=effect_issues(workspace,spec['effects']);out.update(checks=rows,effect_gaps=gaps,theorem_pin=expected_pin)
        if gaps:out['status']='EFFECT_UNRESOLVED'
        elif spec['effects']:out['status']='EFFECT_BOUND_REVIEW_REQUIRED' # transient effect state is not a proof reference
        elif not all(r['satisfied'] for r in rows):out['status']='OUTSIDE_CERTIFIED_ENVELOPE'
        else:
            out.update(status='ELIGIBLE_FOR_REVIEW',assertion=deepcopy(spec['assertion']),support=refs,
                       instance_sha256=digest({'scope':workspace['scope'],'branch':workspace['branch'],'mode':workspace['mode'],'support':refs,'assertion':spec['assertion']}))
        return out
    except (KeyError,TypeError,ValueError,AttributeError) as e:
        return {**out,'reason':str(e)}
