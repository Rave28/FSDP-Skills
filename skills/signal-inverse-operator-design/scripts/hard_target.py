"""Exact target interval conditional on a finite declared joint hard-error box.
No probabilistic coverage, physical truth, real calibration or field admission.
"""
import hashlib
import itertools
import json
import re
import sympy as S
from common import q, matrix, vector, fields, cli


def need(ok, message):
    if not ok: raise ValueError(message)


def digest(x):
    return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=True,allow_nan=False).encode()).hexdigest()


def mat(a):
    return S.Matrix([[S.Rational(q(v)) for v in r] for r in a])


def col(v): return S.Matrix([S.Rational(q(x)) for x in v])


def arr(x): return [str(v) for v in x]


def particular(A,y):
    x,params=A.gauss_jordan_solve(y)
    return x.subs({p:0 for p in params})


def conditional_range(operator,target,readings,loadings):
    A=mat(matrix(operator,cap=24)); m,n=A.shape
    c=col(vector(target,n,24)); y=col(vector(readings,m,24))
    need(isinstance(loadings,list) and len(loadings)==m and all(isinstance(r,list) for r in loadings),'loading rows required')
    k=len(loadings[0]);need(all(len(r)==k for r in loadings),'ragged loadings')
    need(k<=128,'factor count outside contract')
    L=mat(loadings) if k else S.zeros(m,0)
    # Zero columns are irrelevant to the feasible image; retain zero values in witnesses.
    active=[j for j in range(k) if any(L[:,j])]
    if len(active)>10: return {'status':'SEARCH_LIMIT','reason':'more than ten active hard factors'}
    B=L[:,active] if active else S.zeros(m,0); h=len(active)
    N=A.T.nullspace(); N=S.Matrix.hstack(*N).T if N else S.zeros(0,m)
    D=N*B; b=N*y
    if D.row_join(b).rank()!=D.rank():return {'status':'INCONSISTENT_RECORD','reason':'affine compatibility fails'}
    independent=list(D.T.rref()[1]); r=len(independent)
    D=D[independent,:] if independent else S.zeros(0,h); b=b[independent,:] if independent else S.zeros(0,1)
    null=next((v for v in A.nullspace() if (c.T*v)[0]!=0),None)
    w=None if null is not None else particular(A.T,c)
    lo=hi=None; low=high=None; count=0
    def world(z):
        full=S.zeros(k,1)
        for j,v in zip(active,z):full[j]=v
        x=particular(A,y-L*full)
        need(A*x+L*full==y,'internal witness failure')
        return {'x':arr(x),'z':arr(full)}
    for piv in itertools.combinations(range(h),r):
        free=[j for j in range(h) if j not in piv]
        if r:
            P=D[:,list(piv)]
            if P.det()==0:continue
            inverse=P.inv()
        for signs in itertools.product((-1,1),repeat=len(free)):
            z=S.zeros(h,1)
            for j,v in zip(free,signs):z[j]=v
            if r:
                zp=inverse*(b-D*z)
                if any(abs(v)>1 for v in zp):continue
                for j,v in zip(piv,zp):z[j]=v
            if D*z!=b:raise ArithmeticError('internal compatibility failure')
            count+=1
            if null is not None:
                direction=null/(c.T*null)[0]
                return {'status':'TARGET_UNBOUNDED','compatible_witness':world(z),'null_witness':arr(direction),'target_change':'1'}
            value=(w.T*(y-B*z))[0]
            if lo is None or value<lo:lo=value;low=z.copy()
            if hi is None or value>hi:hi=value;high=z.copy()
    if lo is None:return {'status':'INCONSISTENT_RECORD','reason':'box and full record have empty intersection'}
    return {'status':'EXACT_DECLARED_RANGE','interval':[str(lo),str(hi)],'lower_witness':world(low),'upper_witness':world(high),'compatible_vertex_occurrences':count,'target_contrast':arr(w)}


def solve_packet(d):
    fields(d,['packet','expected_packet_sha256','model'])
    packet=d['packet']; fields(packet,['body','sha256']); body=packet['body']
    need(packet['sha256']==d['expected_packet_sha256']==digest(body),'packet binding mismatch')
    need(body['schema']=='joint-hard-field/v1','unsupported packet schema')
    rows=body['rows']; factors=body['factors']; model=d['model']
    fields(model,['operator_id','revision','row_ids','row_quantity','row_unit','target_id','target_unit','operator','target','packet_sha256'])
    for k in ('operator_id','revision','row_quantity','row_unit','target_id','target_unit'):
        need(isinstance(model[k],str) and model[k].strip(),'missing model identity')
    need(model['packet_sha256']==packet['sha256'],'model packet mismatch')
    need(isinstance(rows,list) and 1<=len(rows)<=24 and isinstance(factors,list) and len(factors)<=128,'packet shape')
    ids=[r['observation_id'] for r in rows]
    need(ids==model['row_ids'] and len(set(ids))==len(ids),'row order/identity mismatch')
    need(len({r['event_id'] for r in rows})==len(rows),'duplicate primitive event')
    kinds={r['evidence_kind'] for r in rows}
    need(len(kinds)==1 and kinds<= {'SYNTHETIC','OBSERVED','REPORTED'},'mixed or unknown evidence kind')
    need(all((r['quantity'],r['unit'])==(model['row_quantity'],model['row_unit']) for r in rows),'measurement semantics mismatch')
    for key in ('receipt_sha256','policy_sha256','calibration_set_sha256','record_set_sha256'):
        need(isinstance(body[key],str) and re.fullmatch('[0-9a-f]{64}',body[key]),'missing producer digest')
    for r in rows:
        for key in ('record_sha256','calibration_sha256'):
            need(isinstance(r[key],str) and re.fullmatch('[0-9a-f]{64}',r[key]),'missing row digest')
    need(len({f['id'] for f in factors})==len(factors),'duplicate primitive factor')
    m=len(rows); L=[[] for _ in rows]
    for f in factors:
        need(f['basis'] in ('SHARED_DECLARED','ROW_LOCAL_OUTER') and isinstance(f['source'],str) and f['source'].strip(),'factor evidence')
        values=vector(f['loadings'],m,24)
        need(f['basis']=='SHARED_DECLARED' or sum(x!=0 for x in values)<=1,'row-local factor reused')
        for i,v in enumerate(values): L[i].append(str(v))
    factor_ids=[f['id'] for f in factors]
    uses={fid:0 for fid in factor_ids}
    for r,v in zip(rows,L):
        terms=r['terms']
        need(isinstance(terms,dict) and terms,'missing source hard-error terms')
        declared={}
        for name,t in terms.items():
            need(isinstance(name,str) and name.strip(),'invalid term name')
            fields(t,['factor_id','loading'])
            fid=t['factor_id']
            need(isinstance(fid,str) and fid in uses and fid not in declared,'unknown or repeated term factor')
            declared[fid]=q(t['loading']);uses[fid]+=1
        need(all(q(x)==declared.get(fid,0) for fid,x in zip(factor_ids,v)),'term/loading projection mismatch')
        need(sum(abs(q(x)) for x in v)==q(r['hard_radius']),'marginal hard bound mismatch')
    need(all(uses[f['id']]>0 and (f['basis']=='SHARED_DECLARED' or uses[f['id']]==1) for f in factors),'unused or incorrectly shared primitive')
    output=conditional_range(model['operator'],model['target'],[r['corrected_value'] for r in rows],L)
    result={'schema':'hard-target-result/v1','packet_sha256':packet['sha256'],'model_sha256':digest(model),'row_ids':ids,
            'target_id':model['target_id'],'target_unit':model['target_unit'],'cutoff':body['cutoff'],'evidence_kind':next(iter(kinds)),**output,
            'scope':'Exact for declared linear operator, unrestricted state and additive primitive box; actual physical sharing and completeness not authenticated.'}
    return {'body':result,'sha256':digest(result)}


if __name__=='__main__':cli(solve_packet)
