"""Instance-bound numerical witness checks and documentary gate support.

The caller independently supplies the expected claim contract and admitted
record metadata. Matching bytes/structure is not authenticity, source meaning,
field evidence, human acceptance or permission to execute.
"""
import hashlib
import json
import re
from pathlib import Path
from dynamic_policy import solve, best_fixed, replay, SearchLimit


def _id(x):return isinstance(x,str) and bool(x.strip())
def _pin(x):return isinstance(x,str) and bool(re.fullmatch(r'[0-9a-f]{64}',x))


def model_digest(model):
    """Canonical UTF-8 JSON identity (integer/string exact model quantities)."""
    def check(x):
        if x is None or type(x) in (str,int,bool):return
        if isinstance(x,(list,tuple)):
            for v in x:check(v)
            return
        if isinstance(x,dict) and all(isinstance(k,str) for k in x):
            for v in x.values():check(v)
            return
        raise ValueError('canonical exact JSON: floats or unsupported values')
    check(model)
    raw=json.dumps(model,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode('utf-8')
    return hashlib.sha256(raw).hexdigest()


def verify_policy_claim(model,claim,expected,max_nodes=100000,max_orders=10000):
    """Check a bound or optimum for the exact named policy class.

    Feasibility is replayed; optimality additionally recomputes the appropriate
    bounded recurrence/comparator. This is not an independent formal proof of
    the solver or an empirical evaluation. Pass expected independently.
    """
    def reject(reason):return {'status':'REJECTED','reason':reason}
    fields={'model_sha256','target','unit','kind','policy_class'}
    if not isinstance(expected,dict) or not fields<=expected.keys() or set(expected)-fields-{'fixed_order'}:return reject('invalid independently expected contract')
    if not _pin(expected['model_sha256']) or not all(_id(expected[k]) for k in ('target','unit')) or expected['kind'] not in ('upper_bound','optimum') or expected['policy_class'] not in ('adaptive','direct','fixed_order','best_fixed'):return reject('invalid expected target, units, quantity kind or policy class')
    pc=expected['policy_class']
    if (pc=='fixed_order')!=('fixed_order' in expected):return reject('fixed-order contract must specify exactly its order')
    if not isinstance(claim,dict) or set(claim)!={'contract','value','policy','witness_order'} or claim['contract']!=expected:return reject('claim/expected contract mismatch')
    if type(claim['value']) is not int or claim['value']<0:return reject('invalid exact cost bound')
    try:
        if model_digest(model)!=expected['model_sha256']:return reject('model revision mismatch')
        if ('objective' in model and model['objective']!=expected['target']) or ('unit' in model and model['unit']!=expected['unit']):return reject('model-declared target/unit mismatch')
        order=claim['witness_order']
        if pc=='adaptive' and order is not None:return reject('adaptive witness must use adaptive contract')
        if pc=='direct' and order!=[]:return reject('direct witness must use empty order')
        if pc=='fixed_order' and (not isinstance(order,list) or order!=expected['fixed_order']):return reject('fixed-order witness differs')
        if pc=='best_fixed' and not isinstance(order,list):return reject('fixed class needs an actual witness order')
        witness=replay(model,claim['policy'],order=order,max_nodes=max_nodes)
        actual=witness['worst_cost']
        if actual>claim['value']:return reject('feasible witness exceeds claimed bound')
        if expected['kind']=='optimum':
            if actual!=claim['value']:return reject('optimum must equal feasible witness value')
            optimum=best_fixed(model,max_orders=max_orders,max_nodes=max_nodes) if pc=='best_fixed' else solve(model,order=order,max_nodes=max_nodes)
            if optimum['status']=='LIMIT_EXCEEDED':return {'status':'UNRESOLVED_LIMIT','reason':'optimization cap','witness':witness}
            if optimum['status']!='FEASIBLE' or optimum['cost']!=claim['value']:return reject('witness does not match optimum for expected policy class')
        return {'status':'SUPPORTED_DECLARED_MODEL','contract':expected,'value':claim['value'],'witness':witness,
                'scope':'exact instance and named policy class; no source authenticity, model completeness or behavioral claim'}
    except SearchLimit:return {'status':'UNRESOLVED_LIMIT','reason':'replay cap'}
    except (ValueError,TypeError,KeyError,AttributeError) as e:return reject(str(e))


class PinnedResourceLoader:
    """One captured, hash-verified local snapshot per path in this operation.

    This does not control host Skill/context loading. Cached bytes are the
    pinned snapshot, not a current-live-source guarantee. Changed expected
    revision requires a fresh loader/capture. Root is an already allowed local
    source directory; the helper does not fetch or grant access.
    """
    def __init__(self,root,max_bytes=20_000_000):
        self.root=Path(root).resolve(strict=True)
        if not self.root.is_dir() or type(max_bytes) is not int or max_bytes<1:raise ValueError('explicit local root and byte cap required')
        self.max_bytes=max_bytes;self.cache={};self.captures=0

    def read_once(self,relative_path,expected_sha256):
        if not _id(relative_path) or not _pin(expected_sha256):raise ValueError('relative path and independently expected SHA-256 required')
        p=Path(relative_path)
        if p.is_absolute() or '..' in p.parts:raise ValueError('path outside allowed root')
        target=(self.root/p).resolve()
        if not target.is_relative_to(self.root):raise ValueError('path outside allowed root')
        if target in self.cache:
            pin,raw=self.cache[target]
            if pin!=expected_sha256:raise ValueError('changed revision; capture independently')
            return raw
        if not target.is_file():raise ValueError('local source absent')
        with target.open('rb') as f:raw=f.read(self.max_bytes+1)
        if len(raw)>self.max_bytes:raise ValueError('source exceeds byte cap')
        if hashlib.sha256(raw).hexdigest()!=expected_sha256:raise ValueError('source hash mismatch')
        self.cache[target]=(expected_sha256,raw);self.captures+=1
        return raw


def qualify_gate(m):
    """Check the declared documentary obligation mapping only.

    Missing or wrong-scope records are not failures in the real world. Even a
    structurally complete admitted set is eligible for accountable review,
    never an automatic grant, budget, trial, or external execution.
    """
    if not isinstance(m,dict) or set(m)!={'scope','requirements','records'} or not _id(m['scope']) or not isinstance(m['requirements'],list) or not m['requirements'] or not isinstance(m['records'],list):raise ValueError('scope, nonempty requirements and records required')
    req={}
    for r in m['requirements']:
        if not isinstance(r,dict) or set(r)!={'id','allow_na'} or not _id(r['id']) or r['id'] in req or type(r['allow_na']) is not bool:raise ValueError('invalid or duplicate obligation')
        req[r['id']]=r
    rec={}
    for r in m['records']:
        if not isinstance(r,dict) or set(r)!={'id','status','scope','source_id','revision','justification'} or not _id(r['id']) or r['id'] not in req or r['id'] in rec or r['status'] not in ('ADMITTED','MISSING','REJECTED','NOT_APPLICABLE'):raise ValueError('invalid, unrelated or duplicate record')
        rec[r['id']]=r
    results={};open_ids=[]
    for k,r in req.items():
        e=rec.get(k)
        if e is None:state='MISSING'
        elif e['status'] in ('MISSING','REJECTED'):state=e['status']
        elif e['scope']!=m['scope'] or not all(_id(e[x]) for x in ('source_id','revision','justification')):state='UNQUALIFIED_SCOPE_OR_PROVENANCE'
        elif e['status']=='NOT_APPLICABLE' and not r['allow_na']:state='UNQUALIFIED_NA'
        else:state=e['status']
        results[k]=state
        if state not in ('ADMITTED','NOT_APPLICABLE'):open_ids.append(k)
    return {'status':'HOLD' if open_ids else 'REVIEW_ELIGIBLE','obligations':results,'open':open_ids,
            'execution_authorized':False,'scope':'declared evidence records and scope binding; substantive admission and authority are external'}


# Keep the E4 declared-menu comparison API as well as the instance-bound API.
from claim_witness_e4 import check_minimum
