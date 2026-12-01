"""Project a bound hard-target result into a conditional claim decision.
Not empirical admission, legal permission, field authentication or deployment.
"""
import hashlib
import json
import re
import sys
from fractions import Fraction as Q


def need(ok,message):
    if not ok:raise ValueError(message)


def digest(x):
    return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=True,allow_nan=False).encode()).hexdigest()


def rational(x):
    need(type(x) in (str,int) and len(str(x))<=120,'exact number required')
    a=Q(x);need(max(a.numerator.bit_length(),a.denominator.bit_length())<=512,'rational bound');return a


def assess(d):
    need(isinstance(d,dict) and set(d)=={'claim_id','result','expected','comparison','threshold'},'invalid input')
    need(isinstance(d['claim_id'],str) and d['claim_id'].strip(),'claim ID required')
    need(d['comparison'] in ('>','>='),'only > and >= supported'); t=rational(d['threshold'])
    result,expected=d['result'],d['expected']; b=result['body']
    keys=('packet_sha256','model_sha256','target_id','target_unit','cutoff','evidence_kind')
    need(isinstance(expected,dict) and set(expected)==set(keys)|{'result_sha256'},'independent expected binding required')
    need(all(isinstance(expected[k],str) and expected[k].strip() for k in expected),'missing expected identity')
    need(all(re.fullmatch('[0-9a-f]{64}',expected[k]) for k in ('packet_sha256','model_sha256','result_sha256')),'invalid expected digest')
    out={'claim_id':d['claim_id'],'authority':'NOT_GRANTED','field_status':'FIELD_LINK_UNRESOLVED','comparison':d['comparison'],'threshold':str(t)}
    if result.get('sha256')!=expected['result_sha256'] or digest(b)!=expected['result_sha256'] or any(b.get(k)!=expected[k] for k in keys):
        return {**out,'decision':'HOLD_BINDING_MISMATCH'}
    need(b.get('schema')=='hard-target-result/v1','unsupported result schema')
    need(b['evidence_kind'] in ('SYNTHETIC','OBSERVED','REPORTED'),'unsupported evidence kind')
    if b['evidence_kind']=='SYNTHETIC':out['field_status']='SIMULATION_ONLY'
    out['result_sha256']=result['sha256'];out['model_sha256']=b['model_sha256'];out['target_id']=b['target_id'];out['target_unit']=b['target_unit']
    status=b['status']
    if status=='INCONSISTENT_RECORD':decision='INCONSISTENT_DECLARED_MODEL'
    elif status=='TARGET_UNBOUNDED':decision='UNIDENTIFIABLE_UNDER_DECLARED_MODEL'
    elif status=='SEARCH_LIMIT':decision='UNRESOLVED_SEARCH_LIMIT'
    elif status=='EXACT_DECLARED_RANGE':
        lo,hi=map(rational,b['interval']);need(lo<=hi,'invalid range')
        strict=d['comparison']=='>'
        decision=('SUPPORTED_CONDITIONAL' if (lo>t if strict else lo>=t) else
                  'REFUTED_CONDITIONAL' if (hi<=t if strict else hi<t) else 'UNRESOLVED_THRESHOLD')
        out['interval']=[str(lo),str(hi)]
    else:raise ValueError('unsupported target status')
    return {**out,'decision':decision,'scope':'Declared model only. Authenticate actual evidence, reference and field comparison separately; no automatic promotion.'}


if __name__=='__main__':
    try:
        def unique(pairs):
            d=dict(pairs);need(len(d)==len(pairs),'duplicate JSON key');return d
        with open(sys.argv[1],'rb') as f: raw=f.read(2000001)
        need(len(raw)<=2000000,'input too large');print(json.dumps(assess(json.loads(raw,object_pairs_hook=unique,parse_constant=lambda x: (_ for _ in ()).throw(ValueError('nonfinite JSON')))),indent=2,sort_keys=True))
    except (ValueError,KeyError,TypeError,IndexError,AttributeError,OSError,ZeroDivisionError,OverflowError) as e:
        print(json.dumps({'status':'INVALID_INPUT','reason':str(e)}));sys.exit(2)
