"""Proposed JSON-compatible ACK/COC-facing port. Not an observed native ABI.
Trusted scope, packet pin and reader callbacks are injected by caller, never taken
as authority from request data. No file/network access, eval, or installation.
"""
from evidence_kernel import load_packet,atoms,sha
SCHEMA='ESCD11-FEK-PORT/1'

def invoke(request,*,domain,evaluator,packet,expected_packet_sha,selective_reader=None,bulk_reader=None,row_bytes=None,full_bytes=None):
    if not isinstance(request,dict) or set(request)-{'schema','operation','domain_pin','evaluator','queries','max_rows'}:raise ValueError('request fields')
    if request.get('schema')!=SCHEMA or request.get('domain_pin')!=domain.pin or request.get('evaluator')!=evaluator:raise ValueError('request scope')
    if request.get('operation') not in ('inspect','plan','resolve'):raise ValueError('unsupported operation')
    queries=request.get('queries');ids=set();ee=[]
    if not isinstance(queries,list) or not queries:raise ValueError('query list')
    for q in queries:
        if not isinstance(q,dict) or set(q)!={'id','expression'} or not isinstance(q['id'],str) or not q['id'] or q['id'] in ids:raise ValueError('query identity')
        ids.add(q['id']);atoms(q['expression']);ee.append(q['expression'])
    e=load_packet(packet,expected_packet_sha,domain,evaluator);mode=request['operation'];budget=request.get('max_rows')
    if budget is not None and (type(budget)!=int or budget<0):raise ValueError('row budget')
    detail={}
    if mode=='plan':
        plan=e.plan_many(ee,budget);detail={'unique_rows':len(plan),'atom_obligations':sum(len(a) for _,_,a in plan),'requests':[{'id':k,'sha256':h,'atoms':list(aa)} for k,h,aa in plan]}
    elif mode=='resolve':
        if row_bytes is None or full_bytes is None:raise ValueError('cost contract required')
        _,detail=e.resolve_many(ee,selective_reader,bulk_reader,row_bytes,full_bytes,budget)
    new=e.dump();results={}
    for q in queries:
        r=e.summary(q['expression']);results[q['id']]={k:r[k] for k in ('lower_count','upper_count','unknown_count','status','existence','lo_hex','hi_hex','witness_ids')}
    return {'schema':SCHEMA,'operation':mode,'domain_pin':domain.pin,'evaluator':evaluator,'input_packet_sha256':expected_packet_sha,'output_packet_sha256':sha(new),'detail':detail,'results':results},new
