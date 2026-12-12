"""PKCA multi-checkpoint receiver, an additive local extension to PKCA/2.
Reviewed selected projections and explicit metadata only. No native retrieval, writes,
source execution, semantic admission, automatic merge, or authority determination.
"""
from __future__ import annotations
import argparse
import copy
import json
import sys
import pkca

VERSION='1.0-candidate'
SCOPE='Selected reviewed projection only; no complete raw corpus, native lineage, access, authority, or execution guarantee.'


def need(c,m):
    if not c: raise ValueError(m)


def _binding(b):
    return isinstance(b,dict) and set(b)==set(pkca.BINDING) and all(pkca.text(b[k]) for k in pkca.BINDING)


def _validate_intent(intent,expected_intent_pin):
    need(pkca.pin(expected_intent_pin) and pkca.digest(intent)==expected_intent_pin,'independent receiving intent pin mismatch')
    need(isinstance(intent,dict) and set(intent)=={'schema','coverage','anchors','required_slots'} and intent['schema']=='PKCA-reentry/1' and intent['coverage']=='SELECTED_REVIEWED_RECORDS','invalid receiving contract')
    slots=intent['required_slots'];need(isinstance(slots,list) and all(pkca.text(x) for x in slots) and len(set(slots))==len(slots),'invalid required slots')
    aa=intent['anchors'];need(isinstance(aa,list) and 0<len(aa)<=256,'anchor count outside supported bounds')
    anchors={};index={};previous=None;lane=None;retained={}
    for i,a in enumerate(aa):
        need(isinstance(a,dict) and set(a)=={'binding','sha256','previous','source','record_pins'} and _binding(a['binding']) and pkca.pin(a['sha256']) and pkca.text(a['source']),'invalid anchor')
        b=a['binding'];c=b['checkpoint'];now=tuple(b[k] for k in ('scope','project','branch'))
        if lane is None:lane=now
        need(now==lane,'foreign project/branch/scope in selected lineage')
        need(c not in anchors and a['previous']==previous,'ambiguous checkpoint or unbound predecessor')
        rp=a['record_pins'];need(isinstance(rp,dict) and all(pkca.text(k) and pkca.pin(v) for k,v in rp.items()),'invalid retained record inventory')
        need(all(rp.get(k)==v for k,v in retained.items()),'declared lineage loses or overwrites retained record')
        retained=rp;anchors[c]=a;index[c]=i;previous=c
    return anchors,index,previous,slots


def recover(intent,expected_intent_pin,offers):
    """Recover the final independently anchored selected view or return candidate needs.

    A valid full view may bypass missing preceding messages only because its exact
    record inventory is independently pinned and monotone over the declared spine.
    A reference-only plan is a conditional proposal, never a reconstruction.
    """
    anchors,index,target,slots=_validate_intent(intent,expected_intent_pin)
    need(isinstance(offers,list) and len(offers)<=1024,'offer count outside supported bounds')
    by={c:[] for c in anchors};rejected={};closed={};ids=set();sources={}
    for o in offers:
        need(isinstance(o,dict) and set(o)=={'id','checkpoint','base','kind','state','source','message'},'invalid offer shape')
        oid=o['id'];need(pkca.text(oid) and oid not in ids and pkca.text(o['source']),'ambiguous offer identity');ids.add(oid);sources[oid]=o['source']
        c=o['checkpoint'];base=o['base'];kind=o['kind'];state=o['state']
        if not pkca.text(c) or c not in anchors:rejected[oid]='OUTSIDE_DECLARED_LINEAGE';continue
        if kind not in ('FULL','DELTA') or state not in ('LOCAL','REFERENCE','CLOSED'):
            rejected[oid]='INVALID_OFFER_TYPE';continue
        if kind=='FULL' and base is not None:rejected[oid]='FULL_HAS_BASE';continue
        if kind=='DELTA':
            if not pkca.text(base) or base not in anchors or index[base]>=index[c]:rejected[oid]='BASE_NOT_DECLARED_PREDECESSOR';continue
            if any(anchors[base]['binding'][k]!=anchors[c]['binding'][k] for k in pkca.BINDING if k!='checkpoint'):
                rejected[oid]='DELTA_CROSSES_BINDING_CHANGE';continue
        if state=='CLOSED':closed[oid]=o['source'];continue
        if state=='REFERENCE':
            if o['message'] is not None:rejected[oid]='REFERENCE_CANNOT_CLAIM_LOCAL_PAYLOAD';continue
        else:
            msg=o['message']
            if not isinstance(msg,dict) or set(msg)!={'kind','payload'} or msg['kind']!=kind or not isinstance(msg['payload'],dict):
                rejected[oid]='INVALID_LOCAL_MESSAGE';continue
            if kind=='DELTA':
                d=msg['payload']
                if set(d)!={'base_sha256','target_sha256','target_binding','set','delete','append_records'} or d.get('base_sha256')!=anchors[base]['sha256'] or d.get('target_sha256')!=anchors[c]['sha256'] or d.get('target_binding')!=anchors[c]['binding']:
                    rejected[oid]='DELTA_HEADER_MISMATCH';continue
                # Discard independently demonstrable contradictions before fetching a base.
                changes=d['set'];deletions=d['delete'];added=d['append_records']
                if (not isinstance(changes,dict) or not all(pkca.text(k) for k in changes)
                    or not isinstance(deletions,list) or not all(pkca.text(k) for k in deletions)
                    or len(set(deletions))!=len(deletions) or set(changes)&set(deletions)
                    or not isinstance(added,dict)):
                    rejected[oid]='MALFORMED_DELTA_CHANGES';continue
                before=anchors[base]['record_pins'];after=anchors[c]['record_pins']
                expected_added={k:v for k,v in after.items() if k not in before}
                if set(added)!=set(expected_added) or any(pkca.digest(v)!=expected_added[k] for k,v in added.items()):
                    rejected[oid]='DELTA_RECORD_INVENTORY_CONTRADICTION';continue
        by[c].append(o)
    cache={};plan_cache={}

    def validate(c,y):
        a=anchors[c]
        need(pkca.admit_snapshot(a['binding'],a['sha256'],y,slots if c==target else ())=='MATCH_DECLARED_NOT_AUTHORITY','snapshot binding, pin or required slot mismatch')
        need({k:pkca.digest(v) for k,v in y['records'].items()}==a['record_pins'],'snapshot record inventory mismatch')
        return y

    def solve(c):
        if c in cache:return cache[c]
        ordered=sorted((o for o in by[c] if o['state']=='LOCAL' and o['id'] not in rejected),key=lambda o:(o['kind']!='FULL',o['id']))
        results=[]
        for o in ordered:
            oid=o['id'];base=o['base']
            try:
                if o['kind']=='FULL':
                    y=validate(c,o['message']['payload']);result=(y,[oid],[c])
                    cache[c]=result;return result  # direct verified view needs no earlier payload
                prior=solve(base)
                if prior is None:continue
                a=anchors[c];y=pkca.receive_delivery(prior[0],o['message'],a['binding'],a['sha256'],anchors[base]['sha256'],slots if c==target else ())
                validate(c,y);results.append((y,prior[1]+[oid],prior[2]+[c]))
            except (ValueError,TypeError,KeyError,AttributeError,RecursionError) as e:rejected[oid]=str(e)
        cache[c]=min(results,key=lambda r:(len(r[1]),r[1])) if results else None
        return cache[c]

    found=solve(target)
    common={'intent_sha256':expected_intent_pin,'target':copy.deepcopy(anchors[target]['binding']),'target_sha256':anchors[target]['sha256'],'coverage':intent['coverage'],'scope_note':SCOPE}
    if found:
        return dict(common,status='RECOVERED_SELECTED_VIEW',snapshot=copy.deepcopy(found[0]),used_offers=found[1],unreconstructed_anchors=[c for c in anchors if c not in found[2]],plans=[],rejected=rejected,closed=closed)

    def rank(p):return len(p['missing']),len(p['offers']),p['missing'],p['offers']

    def plans(c):
        if c in plan_cache:return plan_cache[c]
        done=solve(c)
        if done is not None:
            p=[{'offers':done[1],'missing':[]}];plan_cache[c]=p;return p
        alternatives=[]
        for o in by[c]:
            oid=o['id']
            if oid in rejected:continue
            is_ref=o['state']=='REFERENCE'
            if o['kind']=='FULL':
                if not is_ref:continue  # local full already attempted; invalid is never a retrieval plan
                prefixes=[{'offers':[],'missing':[]}]
            else:
                prefixes=plans(o['base'])
                if not prefixes:continue
                # One best declared prefix per target offer. No Cartesian route expansion.
                prefixes=[min(prefixes,key=rank)]
            for p in prefixes:
                missing=p['missing']+([oid] if is_ref else [])
                if missing:alternatives.append({'offers':p['offers']+[oid],'missing':missing})
        unique={}
        for p in sorted(alternatives,key=rank):unique.setdefault(tuple(sorted(p['missing'])),p)
        result=sorted(unique.values(),key=rank);plan_cache[c]=result;return result

    pp=plans(target)
    for p in pp:p.update(status='POTENTIAL_UNVERIFIED_ROUTE',locators={k:sources[k] for k in p['missing']})
    return dict(common,status='NEEDS_REFERENCES' if pp else 'NO_OFFERED_ROUTE',snapshot=None,used_offers=[],unreconstructed_anchors=list(anchors),plans=pp,rejected=rejected,closed=closed)


def locate(expected,observations,attempts=None,operation=None,access_epoch=None):
    """Resolve metadata by canonical object and scope, never by name or stale sandbox URL.
    This does not select a new provider revision or establish ability to transfer bytes.
    """
    keys=('provider','scope','object_id','file_id')
    need(isinstance(expected,dict) and all(pkca.text(expected.get(k)) for k in keys) and (expected.get('version') is None or pkca.text(expected['version'])),'unbound expected object/backing locator')
    need(isinstance(observations,list) and len(observations)<=10000,'invalid observations')
    candidates={};conflicts=[]
    for o in observations:
        need(isinstance(o,dict),'invalid metadata row')
        if any(o.get(k)!=expected[k] for k in keys[:3]):continue
        f=o.get('file_id');v=o.get('version');need(f is None or pkca.text(f),'invalid backing ID');need(v is None or pkca.text(v),'invalid version')
        for k in ('size','sha256'):
            val=o.get(k)
            need(val is None or (type(val) is int and val>=0 if k=='size' else pkca.pin(val)),'invalid observed content metadata')
        key=(f,v)
        if key not in candidates:candidates[key]=copy.deepcopy(o)
        else:
            row=candidates[key]
            for k in ('size','sha256'):
                if o.get(k) is not None:
                    if row.get(k) is None:row[k]=o[k]
                    elif row[k]!=o[k]:conflicts.append({'field':k,'observed':[row[k],o[k]],'file_id':f,'version':v})
    rows=list(candidates.values());status='OBJECT_NOT_OBSERVED'
    if len(rows)>1:status='AMBIGUOUS_LOCATOR'
    elif len(rows)==1:
        r=rows[0]
        if not pkca.text(r.get('file_id')):status='BACKING_UNRESOLVED'
        elif expected.get('version') is not None and r.get('version') is None:status='VERSION_UNRESOLVED'
        elif expected.get('version') is not None and r.get('version')!=expected['version']:status='VERSION_MISMATCH'
        elif expected['file_id']!=r['file_id']:status='BACKING_CHANGED_REVIEW'
        elif expected.get('version') is None:status='OBJECT_AND_BACKING_MATCH_REVISION_UNRESOLVED'
        else:status='EXACT_LOCATOR_MATCH_METADATA'
        for k in ('size','sha256'):
            if expected.get(k) is not None and r.get(k) is not None and expected[k]!=r[k]:
                conflicts.append({'field':k,'expected':expected[k],'observed':r[k],'file_id':r.get('file_id'),'version':r.get('version')})
        if conflicts:status='METADATA_CONTENT_CONFLICT'
    out={'status':status,'access':'METADATA_ONLY' if rows else 'NOT_OBSERVED','candidates':rows,'content_conflicts':conflicts,'scope_note':SCOPE}
    if attempts is not None:
        out['route']=pkca.route_status(attempts,expected,operation,access_epoch)
    return out


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('op',choices=['recover','locate']);p.add_argument('input');p.add_argument('--intent-pin');a=p.parse_args()
    try:
        d=pkca.strict_load(a.input)
        if a.op=='recover':out=recover(d['intent'],a.intent_pin,d['offers'])
        else:out=locate(d['expected'],d['observations'],d.get('attempts'),d.get('operation'),d.get('access_epoch'))
        print(json.dumps(out,ensure_ascii=False,indent=2));return 0
    except (ValueError,TypeError,KeyError,AttributeError,RecursionError,OSError) as e:
        print(json.dumps({'status':'INVALID_INPUT','reason':str(e),'scope_note':SCOPE},ensure_ascii=False));return 2

if __name__=='__main__':sys.exit(main())
