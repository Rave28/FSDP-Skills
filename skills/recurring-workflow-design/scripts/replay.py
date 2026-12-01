"""Pure event replay for a scoped logical effect; does not execute actions."""
import json,sys

def replay(cfg):
    states={}; log=[]
    for i,e in enumerate(cfg['events'],1):
        key,rev,kind=(e.get(k) for k in ('key','revision','event'))
        if any(not isinstance(x,str) or not x for x in (key,rev,kind)): raise ValueError('invalid event identity')
        s=states.get(key); disposition='REFUSED'; why='invalid transition'
        if kind in ('prepare','revise'):
            payload=e.get('payload'); idem=e.get('idempotency_verified',False)
            if not isinstance(payload,str) or not payload or not isinstance(idem,bool): raise ValueError('invalid preparation')
            if s is None and kind=='prepare':
                states[key]={'revision':rev,'payload':payload,'idempotency_verified':idem,'state':'PREPARED','attempts':0,'seen_revisions':[rev]};disposition='ACCEPTED';why='prepared only'
            elif s and kind=='prepare' and (rev,payload,idem)==(s['revision'],s['payload'],s['idempotency_verified']): disposition='DUPLICATE';why='same preparation'
            elif s and kind=='revise' and rev not in s['seen_revisions'] and s['state'] in ('PREPARED','ABSENT'):
                states[key]={'revision':rev,'payload':payload,'idempotency_verified':idem,'state':'PREPARED','attempts':0,'seen_revisions':s['seen_revisions']+[rev]};disposition='ACCEPTED';why='prior revision not applied in admitted model'
            else: why='conflicting or unresolved revision; reconcile or authorize separate amendment'
        elif s is None: why='unknown effect key'
        elif rev!=s['revision']: why='stale or unknown revision'
        elif kind=='attempt':
            if s['state'] in ('PREPARED','ABSENT') or (s['state']=='UNCERTAIN' and s['idempotency_verified']): s['state']='IN_FLIGHT';s['attempts']+=1;disposition='ACCEPTED';why='model attempt, not remote receipt'
            else: why='retry or new attempt unsafe in current state'
        elif kind=='timeout' and s['state']=='IN_FLIGHT': s['state']='UNCERTAIN';disposition='ACCEPTED';why='unknown effect, not absent'
        elif kind in ('observed_applied','observed_absent'):
            target='APPLIED' if kind=='observed_applied' else 'ABSENT'
            if kind=='observed_absent' and e.get('quiescent') is not True: why='absence alone does not exclude a late effect'
            elif s['state'] in ('IN_FLIGHT','UNCERTAIN'): s['state']=target;disposition='ACCEPTED';why='admitted authoritative outcome'
            elif s['state']==target: disposition='DUPLICATE';why='same outcome'
            else: why='conflicting or unsolicited receipt'
        log.append({'index':i,'key':key,'revision':rev,'event':kind,'disposition':disposition,'reason':why,'state':states.get(key,{}).get('state')})
    return {'events':log,'final':states}
if __name__=='__main__':
    if len(sys.argv)!=2: raise SystemExit('usage: replay.py EVENTS.json')
    with open(sys.argv[1],encoding='utf-8') as f: cfg=json.load(f)
    print(json.dumps(replay(cfg),indent=2))
