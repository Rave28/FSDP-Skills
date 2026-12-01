"""Local advisory projection of declared transfer metadata, not a transfer tool."""
import hashlib
import json
import re
import sys
from collections import defaultdict, deque

_SCOPE = {'packet_id', 'origin', 'destination', 'purpose'}
_COMMON = {'id', 'revision', 'kind', 'classification', 'mode', 'evidence_class', 'payload_sha256'}
_KINDS = {'SOURCE', 'CLAIM', 'METHOD', 'STATE', 'AUTHORITY'}
_MODES = {'COPIED_ALLOWED', 'SANITIZED_DERIVATIVE', 'POINTER_ONLY', 'EXCLUDED', 'MISSING'}
_SOURCE_STATUS = {'OPENED_ORIGINAL_BYTES', 'OPENED_TEXT', 'METADATA_OR_SEARCH_HIT', 'SOURCE_REPORTED', 'UNAVAILABLE', 'EXCLUDED'}
_RECEIPT_KINDS = {'TRANSFER_REVIEW', 'PACKET_CHECK', 'ORIGINAL_CHECK'}


def _opaque(s):
    return isinstance(s, str) and bool(re.fullmatch(r'[A-Za-z0-9_.:-]{1,128}', s))


def _sha(s):
    return isinstance(s, str) and bool(re.fullmatch(r'[0-9a-f]{64}', s))


def _require(ok, message):
    if not ok:
        raise ValueError(message)


def fingerprint(record):
    return hashlib.sha256(json.dumps(record, sort_keys=True, separators=(',', ':'),
                                      ensure_ascii=True, allow_nan=False).encode()).hexdigest()


def binding(scope, item):
    return fingerprint({'scope': scope, 'record_sha256': fingerprint(item)})


def _validate_item(item):
    _require(isinstance(item, dict), 'item must be an object')
    kind = item.get('kind')
    _require(isinstance(kind, str) and kind in _KINDS, 'unknown item kind')
    expected = _COMMON | ({'source_status', 'original_sha256'} if kind == 'SOURCE' else {'routes'})
    _require(set(item) == expected, 'unexpected or missing item fields')
    _require(all(_opaque(item[k]) for k in ('id','revision','evidence_class')), 'invalid opaque identifier')
    _require(isinstance(item['classification'], str) and item['classification'] in
             {'ORDINARY','PROTECTED','UNKNOWN'}, 'unknown classification')
    mode = item['mode']
    _require(isinstance(mode,str) and mode in _MODES, 'unknown transfer mode')
    _require(_sha(item['payload_sha256']) if mode not in {'EXCLUDED','MISSING'} else
             item['payload_sha256'] is None, 'invalid payload digest')
    if kind == 'SOURCE':
        status = item['source_status']
        _require(isinstance(status,str) and status in _SOURCE_STATUS, 'invalid source status')
        _require(_sha(item['original_sha256']) if status == 'OPENED_ORIGINAL_BYTES' else
                 item['original_sha256'] is None, 'original digest requires inspected original bytes')
        if mode == 'COPIED_ALLOWED':
            _require(status == 'OPENED_ORIGINAL_BYTES' and item['payload_sha256'] == item['original_sha256'],
                     'copy must match inspected original bytes')
        if status == 'EXCLUDED':
            _require(mode == 'EXCLUDED', 'excluded source cannot be carried')
        if status == 'UNAVAILABLE':
            _require(mode in {'MISSING','EXCLUDED','POINTER_ONLY'}, 'unavailable source cannot supply payload content')
    else:
        _require(mode in {'SANITIZED_DERIVATIVE','MISSING','EXCLUDED'}, 'claims require a reviewed derivative')
        _require(isinstance(item['routes'], list), 'routes must be a list')
        for route in item['routes']:
            _require(isinstance(route,list) and bool(route), 'empty or invalid support route')
            ids = set()
            for dep in route:
                _require(isinstance(dep,dict) and set(dep) == {'id','basis','record_sha256'} and
                         _opaque(dep['id']) and _sha(dep['record_sha256']) and
                         isinstance(dep['basis'],str) and dep['basis'] in {'REFERENCE','ORIGINAL'},
                         'invalid support dependency')
                _require(dep['id'] not in ids, 'duplicate dependency in route')
                ids.add(dep['id'])


def _validate_receipt(r):
    _require(isinstance(r,dict) and set(r) == {'binding','kind','outcome','sha256'}, 'invalid receipt fields')
    _require(_sha(r['binding']) and isinstance(r['kind'],str) and r['kind'] in _RECEIPT_KINDS and
             isinstance(r['outcome'],str) and r['outcome'] in {'PASS','FAIL'}, 'invalid receipt identity')
    _require(r['sha256'] is None if r['kind']=='TRANSFER_REVIEW' else
             (_sha(r['sha256']) or (r['outcome']=='FAIL' and r['sha256'] is None)), 'invalid receipt digest')


def _order(items):
    # Check the entire declared graph, even unused alternative routes.
    incoming = {i:set() for i in items}
    children = defaultdict(set)
    for i,item in items.items():
        for route in item.get('routes',[]):
            for dep in route:
                d = dep['id']
                if d in items:
                    _require(dep['basis'] != 'ORIGINAL' or items[d]['kind']=='SOURCE',
                             'ORIGINAL basis must name a source')
                    incoming[i].add(d); children[d].add(i)
    todo = deque(sorted(i for i in incoming if not incoming[i])); result = []
    while todo:
        i = todo.popleft(); result.append(i)
        for child in sorted(children[i]):
            incoming[child].remove(i)
            if not incoming[child]: todo.append(child)
    _require(len(result)==len(items), 'cyclic support graph')
    return result


def _gate(receipts, expected):
    if any(r['outcome']=='FAIL' or r['sha256']!=expected for r in receipts):
        return 'CONFLICT'
    return 'PASS' if receipts else 'MISSING'


def project(data):
    """Return per-item status and route blockers; never grant permissions or copy data."""
    _require(isinstance(data,dict) and set(data)=={'scope','items','receipts'}, 'invalid projection fields')
    scope=data['scope']
    _require(isinstance(scope,dict) and set(scope)==_SCOPE and all(_opaque(v) for v in scope.values()), 'invalid scope')
    _require(isinstance(data['items'],list) and isinstance(data['receipts'],list), 'items and receipts must be lists')
    items={}; records={}
    for item in data['items']:
        _validate_item(item)
        i=item['id']; _require(i not in items, 'duplicate item identifier')
        items[i]=item; records[i]=fingerprint(item)
    receipts=defaultdict(list)
    for r in data['receipts']:
        _validate_receipt(r); receipts[(r['binding'],r['kind'])].append(r)
    result={}
    for i in _order(items):
        item=items[i]; b=binding(scope,item)
        review=_gate(receipts[(b,'TRANSFER_REVIEW')],None)
        packet=_gate(receipts[(b,'PACKET_CHECK')],item['payload_sha256'])
        orig=item.get('original_sha256')
        original=_gate(receipts[(b,'ORIGINAL_CHECK')],orig) if orig is not None else 'MISSING'
        mode=item['mode']; kind=item['kind']
        if item['classification']=='PROTECTED' or mode=='EXCLUDED':
            transfer=dest='EXCLUDE'
        elif item['classification']=='UNKNOWN':
            transfer=dest='REQUEST_SCOPE'
        elif mode=='MISSING':
            transfer='NO_PAYLOAD'; dest='VERIFY_SOURCE'
        elif review=='CONFLICT':
            transfer=dest='HOLD_CONFLICT'
        elif review!='PASS':
            transfer=dest='REQUEST_SCOPE'
        else:
            transfer='ELIGIBLE_FOR_LOCAL_PREPARATION'
            if packet=='CONFLICT' or original=='CONFLICT': dest='HOLD_CONFLICT'
            elif packet!='PASS': dest='VERIFY_PACKET'
            elif mode=='POINTER_ONLY' and original!='PASS': dest='VERIFY_SOURCE'
            else: dest='ACCEPT_AS_REFERENCE'
        sat=[]; blockers=[]
        for index,route in enumerate(item.get('routes',[])):
            blocked=[]
            for dep in route:
                d=dep['id']; prev=result.get(d)
                if prev is None: why='MISSING_DEPENDENCY'
                elif records[d]!=dep['record_sha256']: why='DEPENDENCY_RECORD_MISMATCH'
                elif prev['destination']!='ACCEPT_AS_REFERENCE': why=prev['destination']
                elif dep['basis']=='ORIGINAL' and not prev['original_checked_at_destination']: why='VERIFY_ORIGINAL'
                else: continue
                blocked.append({'id':d,'reason':why})
            if not blocked: sat.append(index)
            else: blockers.append({'route':index,'blocked':blocked})
        if dest=='ACCEPT_AS_REFERENCE' and kind!='SOURCE':
            if not sat: dest='HOLD_DEPENDENCY'
            elif kind in {'STATE','AUTHORITY'}: dest='RECHECK_AT_DESTINATION'
        result[i]={'transfer':transfer,'destination':dest,'evidence_class':item['evidence_class'],
                   'original_checked_at_destination':kind=='SOURCE' and dest=='ACCEPT_AS_REFERENCE' and original=='PASS',
                   'satisfied_routes':sat,'blocked_routes':blockers}
    return {'items':result,'native_authority_granted':False,'transfer_performed':False,
            'claim_validity_established':False,'scope':dict(scope)}


if __name__=='__main__':
    try:
        with open(sys.argv[1],encoding='utf-8') as f: data=json.load(f)
        print(json.dumps(project(data),indent=2,sort_keys=True))
    except (ValueError, OSError, IndexError) as exc:
        print('Invalid projection input: '+str(exc),file=sys.stderr); sys.exit(2)
