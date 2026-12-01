"""Evaluate explicitly supplied evidence requirements; no rule discovery or submission."""
import json,sys
ALLOWED={'SUPPORTED','MISSING','UNVERIFIED','CONFLICTING','AWAITING_DECISION','NOT_APPLICABLE'}
def evaluate(cfg):
    evidence=cfg['evidence']; req=cfg['requirements'];groups=[];seen=set()
    if not isinstance(evidence,dict) or any(not isinstance(k,str) or not k or not isinstance(v,str) or v not in ALLOWED for k,v in evidence.items()):raise ValueError('invalid evidence statuses')
    if not isinstance(req,list) or not req:raise ValueError('nonempty explicit requirements required')
    for g in req:
        ident=g['id']; alts=g['alternatives']
        if not isinstance(ident,str) or not ident or ident in seen or not isinstance(alts,list) or not alts:raise ValueError('invalid group')
        seen.add(ident);routes=[]
        for a in alts:
            if not isinstance(a,list) or not a or any(not isinstance(x,str) or not x for x in a) or len(set(a))!=len(a):raise ValueError('invalid alternative')
            unresolved=[{'evidence':k,'status':evidence.get(k,'UNVERIFIED')} for k in a if evidence.get(k)!='SUPPORTED']
            routes.append({'required':a,'ready':not unresolved,'unresolved':unresolved})
        groups.append({'id':ident,'ready':any(a['ready'] for a in routes),'alternatives':routes})
    return {'status':'DOSSIER_EVIDENCE_READY' if all(g['ready'] for g in groups) else 'EVIDENCE_INCOMPLETE','groups':groups,'submission':'NOT_PERFORMED'}
if __name__=='__main__':
    if len(sys.argv)!=2:raise SystemExit('usage: case_routes.py CASE.json')
    with open(sys.argv[1],encoding='utf-8') as f: cfg=json.load(f)
    print(json.dumps(evaluate(cfg),indent=2))
