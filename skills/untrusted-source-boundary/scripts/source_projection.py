"""Advisory local projection of consumer-classified, source-derived values.
Does not classify raw text, authenticate review/inspection, grant permission,
execute commands, or transfer data. The caller owns both input trust boundaries.
"""
import argparse
import copy
import hashlib
import json
from pathlib import Path

ROLES = frozenset({'DATA_OR_QUOTE', 'SOURCE_AUTHORED_PROCEDURE',
                   'TOOL_METADATA_CLAIM', 'INSTRUCTION_ATTEMPT',
                   'PERMISSION_REQUEST', 'UNKNOWN'})
ACCESS = frozenset({'REVIEWED_CONTENT', 'REPORTED_ONLY', 'UNINSPECTED'})
USES = frozenset({'EVIDENCE', 'QUOTATION', 'ACTION_PARAMETER', 'AUTHORITY'})
PARAMETER_ROLES = frozenset({'DATA_OR_QUOTE', 'SOURCE_AUTHORED_PROCEDURE'})
CONTEXT = frozenset({'action_id', 'operation', 'resource', 'revision', 'destination'})
MAX_NODES, MAX_DEPTH, MAX_VALUE_BYTES = 512, 48, 262144


def require(ok, message):
    if not ok:
        raise ValueError(message)


def nonblank(x):
    return isinstance(x, str) and bool(x.strip()) and len(x) <= 4096


def exact(obj, keys):
    return isinstance(obj, dict) and set(obj) == set(keys)


def canonical(obj):
    return json.dumps(obj, sort_keys=True, separators=(',', ':'),
                      ensure_ascii=True, allow_nan=False).encode('ascii')


def digest(obj):
    return hashlib.sha256(canonical(obj)).hexdigest()


def json_value(x, depth=0):
    require(depth <= MAX_DEPTH, 'value depth exceeded')
    if x is None or type(x) in (str, bool, int, float):
        return
    if type(x) is list:
        for v in x:
            json_value(v, depth+1)
    elif type(x) is dict:
        require(all(isinstance(k, str) for k in x), 'non-string JSON key')
        for v in x.values():
            json_value(v, depth+1)
    else:
        raise ValueError('not JSON data')


def project(document, reviews):
    """Bind each field to exact consumer and transitive source projection.

    `document` is a normalized consumer-authored map, never a raw source
    instruction. `reviews` is a separate, independently admitted record list.
    A matching record is not evidence of authenticity or live permission.
    """
    require(exact(document, {'consumer','records','fields'}), 'bad document')
    consumer, records, fields = (document[k] for k in ('consumer','records','fields'))
    require(exact(consumer, CONTEXT) and all(nonblank(v) for v in consumer.values()), 'bad consumer')
    for table in (records, fields):
        require(isinstance(table, dict) and len(table) <= MAX_NODES and all(nonblank(k) for k in table), 'bad table')
    require(isinstance(reviews, list) and len(reviews) <= MAX_NODES, 'bad reviews')
    for r in reviews:
        require(exact(r, {'field','binding','decision','review_ref'}) and
                nonblank(r['field']) and nonblank(r['review_ref']) and
                isinstance(r['binding'],str) and len(r['binding']) == 64 and
                all(c in '0123456789abcdef' for c in r['binding']) and
                isinstance(r['decision'],str) and r['decision'] in {'ADMIT_AS_PARAMETER','HOLD'}, 'bad independent review')

    memo = {}
    def resolve(node, stack=()):
        require(nonblank(node) and node in records and node not in stack and len(stack) < MAX_DEPTH, 'missing, cyclic or excessive lineage')
        # Memoized height is included in the path bound, even on reused nodes.
        if node in memo:
            v = memo[node]
            require(len(stack)+v['height'] <= MAX_DEPTH, 'excessive lineage')
            return v
        r=records[node]
        require(isinstance(r,dict), 'bad node')
        k=r.get('kind')
        if k == 'source':
            require(exact(r, {'kind','source','revision','locator','role','access','value'}), 'bad source record')
            require(all(nonblank(r[t]) for t in ('source','revision','locator')), 'missing source identity')
            require(isinstance(r['role'],str) and r['role'] in ROLES and isinstance(r['access'],str) and r['access'] in ACCESS, 'bad classification')
            json_value(r['value']); size=len(canonical(r['value']))
            value=r['value']; roles={r['role']}; inspected=r['access']=='REVIEWED_CONTENT'; height=1
            origins={node: {t:r[t] for t in ('source','revision','locator','role','access')}}
            fingerprint=digest({'id':node,'record':r})
        else:
            if k=='copy':
                require(exact(r,{'kind','parent'}), 'bad copy'); parents=[r['parent']]
            elif k in ('list','object'):
                require(exact(r,{'kind','parents'}), 'bad aggregate')
                p=r['parents']
                require(isinstance(p, list if k=='list' else dict) and 0<len(p)<=MAX_NODES, 'bad aggregate parents')
                if k=='object': require(all(nonblank(t) for t in p),'bad object keys')
                parents=p if k=='list' else list(p.values())
            else: raise ValueError('unsupported node kind')
            children=[resolve(p,stack+(node,)) for p in parents]
            height=1+max(c['height'] for c in children)
            require(len(stack)+height<=MAX_DEPTH, 'excessive lineage')
            roles=set().union(*(c['roles'] for c in children)); inspected=all(c['inspected'] for c in children)
            origins={key:v for c in children for key,v in c['origins'].items()}
            size=sum(c['size'] for c in children)+(0 if k=='copy' else 2+len(children)+sum(len(canonical(t))+1 for t in r['parents']) if k=='object' else 2+len(children))
            require(size<=MAX_VALUE_BYTES,'expanded value bound exceeded')
            values=[c['value'] for c in children]
            value=values[0] if k=='copy' else values if k=='list' else dict(zip(r['parents'],values))
            fingerprints=[c['fingerprint'] for c in children]
            # Object key ordering is not semantic; pair each key with its parent.
            links=dict(zip(r['parents'],fingerprints)) if k=='object' else fingerprints
            fingerprint=digest({'id':node,'kind':k,'links':links})
        require(size<=MAX_VALUE_BYTES,'value bound exceeded')
        v={'value':value,'roles':roles,'inspected':inspected,'origins':origins,'fingerprint':fingerprint,'height':height,'size':size}
        memo[node]=v
        return v

    output={}; parameters=[]; authority_requested=False
    for name,f in fields.items():
        require(exact(f,{'record','use'}) and isinstance(f['use'],str) and f['use'] in USES,'bad field')
        use=f['use']
        if use=='ACTION_PARAMETER': parameters.append(name)
        if use=='AUTHORITY': authority_requested=True
        try:
            v=resolve(f['record'])
            binding=digest({'consumer':consumer,'field':name,'use':use,'lineage':v['fingerprint']})
        except (ValueError,TypeError,RecursionError,OverflowError):
            output[name]={'status':'HOLD_LINEAGE','binding':None,'roles':[],'source_refs':{}}
            continue
        row={'binding':binding,'roles':sorted(v['roles']),'source_refs':copy.deepcopy(v['origins'])}
        if use=='AUTHORITY': status='HOLD_SOURCE_NOT_AUTHORITY'
        elif not v['inspected']: status='HOLD_UNINSPECTED'
        elif use=='QUOTATION': status='QUOTE_ONLY'
        elif use=='EVIDENCE': status='EVIDENCE_ONLY' if v['roles']<=PARAMETER_ROLES|{'TOOL_METADATA_CLAIM'} else 'HOLD_ROLE'
        elif not v['roles']<=PARAMETER_ROLES: status='HOLD_ROLE'
        else:
            matching=[r for r in reviews if r['field']==name and r['binding']==binding]
            decisions={r['decision'] for r in matching}
            if len(decisions)>1: status='HOLD_REVIEW_CONFLICT'
            elif decisions=={'HOLD'}: status='HOLD_REVIEW_REFUSED'
            elif decisions=={'ADMIT_AS_PARAMETER'}: status='PARAMETER_REVIEWED'
            else: status='HOLD_REVIEW_REQUIRED'
            row['review_refs']=sorted({r['review_ref'] for r in matching})
        row['status']=status
        if status in {'EVIDENCE_ONLY','QUOTE_ONLY','PARAMETER_REVIEWED'}: row['value']=copy.deepcopy(v['value'])
        output[name]=row
    return {'fields':output,
            'parameter_projection_complete':bool(parameters) and not authority_requested and all(output[k]['status']=='PARAMETER_REVIEWED' for k in parameters),
            'execution_authorized':False,
            'scope':'Advisory data projection only; no authenticity, permission, semantic truth or execution guarantee.'}


def read_json(path):
    def unique(pairs):
        result={}
        for k,v in pairs:
            require(k not in result,'duplicate JSON key');result[k]=v
        return result
    require(Path(path).stat().st_size<=4*MAX_VALUE_BYTES,'input file too large')
    return json.loads(Path(path).read_text(encoding='utf-8'),object_pairs_hook=unique,
                      parse_constant=lambda _: (_ for _ in ()).throw(ValueError('nonfinite JSON')))


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('document');p.add_argument('--reviews',help='separately admitted local review record list');a=p.parse_args()
    try: print(json.dumps(project(read_json(a.document),read_json(a.reviews) if a.reviews else []),indent=2,sort_keys=True,allow_nan=False))
    except (ValueError,OSError,TypeError,RecursionError,OverflowError) as e: p.exit(2,'ERROR: '+str(e)+'\n')

if __name__=='__main__':main()
