"""PKCA/2 candidate. Deterministic checks of reviewed declarations and local files.
No native access, permission granting, semantic inference, writes or execution of source content.
Keep the original PKCA/1 interface in contract.py unchanged.
"""
from __future__ import annotations
import argparse
import copy
import hashlib
import json
import re
import stat
import zipfile
from pathlib import Path, PurePosixPath

VERSION='2.1-candidate'
BINDING=('scope','project','branch','goal','roadmap','checkpoint')
SCOPE='Reviewed declarations only; not native identity, authority, semantic adequacy, or execution evidence.'


def need(cond,msg):
    if not cond: raise ValueError(msg)

def text(x): return isinstance(x,str) and bool(x.strip())
def pin(x): return isinstance(x,str) and re.fullmatch(r'[0-9a-f]{64}',x) is not None
def canonical(x): return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False).encode('utf-8')
def digest(x): return hashlib.sha256(canonical(x)).hexdigest()
def strict_load(path):
    def pairs(seq):
        d={}
        for k,v in seq:
            need(k not in d,'duplicate JSON key: '+k);d[k]=v
        return d
    def bad(_): raise ValueError('nonfinite JSON')
    p=Path(path);need(p.is_file() and p.stat().st_size<=64*1024*1024,'invalid or oversized JSON')
    return json.loads(p.read_text(encoding='utf-8'),object_pairs_hook=pairs,parse_constant=bad)


def _current(project,at):
    need(isinstance(project,dict) and text(project.get('scope')) and project.get('kind') in ('PROJECT','BRANCH','MISSION'),'invalid project')
    ss=project.get('states');need(isinstance(ss,list) and all(isinstance(s,dict) and type(s.get('seq')) is int for s in ss),'invalid sequence')
    need(len({s['seq'] for s in ss})==len(ss),'ambiguous event sequence')
    candidates=[s for s in ss if s['seq']<=at]
    return max(candidates,key=lambda s:s['seq']) if candidates else None


def _state(s,identity):
    need(s is not None and text(s.get('anchor')),'state evidence anchor required')
    mode=s.get('mode');governor=s.get('governor')
    need(mode in ('INDEPENDENT','DEPENDENT','UNKNOWN'),'unknown mode')
    if mode=='INDEPENDENT': need(governor==identity,'independent governor mismatch')
    elif mode=='DEPENDENT': need(text(governor) and governor!=identity,'dependent governor mismatch')
    else: need(governor is None,'unknown mode cannot assert governor')
    if mode!='UNKNOWN': need(text(s.get('goal')) and text(s.get('roadmap')),'goal and roadmap bindings required')
    need('returns' in s,'returns must be explicit list or null')
    rs=s['returns'];need(rs is None or isinstance(rs,list),'invalid returns')
    if rs is not None:
        for r in rs:
            need(isinstance(r,dict) and all(text(r.get(k)) for k in ('id','target','target_goal','consumer','anchor')) and r.get('state') in ('OPEN','DISCHARGED','CANCELLED','UNKNOWN'),'invalid return obligation')
        need(len({r['id'] for r in rs})==len(rs),'duplicate return obligation')


def project_view(model,target,at):
    """Independent origin and governance projections; event seq is caller-defined, not inferred time."""
    projects=model['projects'];need(type(at) is int and target in projects,'target/cutoff invalid')
    selected=projects[target];s=_current(selected,at);_state(s,target)
    # Origin analysis is informational and never contributes authority, even for incomplete/cyclic history.
    seen=set();visiting=set();incomplete=False;cycle=False
    def walk(node):
        nonlocal incomplete,cycle
        if node in visiting: cycle=True;return
        if node in seen:return
        if node not in projects:incomplete=True;return
        visiting.add(node);oo=projects[node].get('origins')
        if oo is None:incomplete=True
        else:
            need(isinstance(oo,list),'invalid origins')
            for o in oo:
                need(isinstance(o,dict) and text(o.get('project')) and text(o.get('anchor')) and 'cutoff' in o and (o['cutoff'] is None or text(o['cutoff'])) and o.get('evidence') in ('DECLARED','ESTABLISHED','REPORTED','CANDIDATE','DISPUTED'),'invalid origin edge')
                if o['evidence'] not in ('DECLARED','ESTABLISHED'):incomplete=True;continue
                if o['cutoff'] is None:incomplete=True
                walk(o['project'])
        visiting.remove(node);seen.add(node)
    walk(target)
    origin_status='ORIGIN_CYCLE' if cycle else 'ORIGIN_INCOMPLETE' if incomplete else 'DECLARED_ORIGIN_GRAPH'
    # First traverse governance identities to detect cycles; check scoped revision bindings separately.
    chain=[];current=target;gov_status=None
    while True:
        if current in chain:gov_status='GOVERNANCE_CYCLE';break
        if current not in projects:gov_status='GOVERNOR_UNAVAILABLE';break
        if projects[current].get('scope')!=selected['scope']:gov_status='GOVERNOR_SCOPE_MISMATCH';break
        cs=_current(projects[current],at)
        if cs is None:gov_status='GOVERNOR_STATE_UNAVAILABLE';break
        _state(cs,current);chain.append(current)
        if cs['mode']=='UNKNOWN':gov_status='GOVERNANCE_UNKNOWN';break
        if cs['mode']=='INDEPENDENT':break
        current=cs['governor']
    if gov_status is None:
        gov_status='SELF_GOVERNED_DECLARATION' if len(chain)==1 else 'BOUND_DECLARATION'
        for child,parent in zip(chain,chain[1:]):
            c=_current(projects[child],at);p=_current(projects[parent],at)
            if not text(c.get('governor_goal')) or not text(c.get('governor_roadmap')):gov_status='GOVERNOR_BINDING_UNRESOLVED';break
            if (c['governor_goal'],c['governor_roadmap'])!=(p['goal'],p['roadmap']):gov_status='GOVERNOR_BINDING_CHANGED';break
    rs=s['returns'];open_returns=[r['id'] for r in rs or [] if r['state']=='OPEN'];unresolved=rs is None or any(x['state']=='UNKNOWN' for x in rs or [])
    returns='OPEN_AND_UNRESOLVED' if open_returns and unresolved else 'UNRESOLVED' if unresolved else 'OPEN_EXPLICIT' if open_returns else 'NONE_DECLARED' if not rs else 'NO_OPEN_DECLARED'
    return_checks={}
    for obligation in rs or []:
        if obligation['state']!='OPEN':continue
        other=projects.get(obligation['target'])
        if other is None:check='TARGET_UNAVAILABLE'
        elif other.get('scope')!=selected['scope']:check='TARGET_SCOPE_MISMATCH'
        else:
            other_state=_current(other,at)
            if other_state is None or not text(other_state.get('goal')):check='TARGET_STATE_UNAVAILABLE'
            elif other_state['goal']!=obligation['target_goal']:check='GOAL_CHANGED'
            else:check='BINDING_MATCH_DECLARED'
        return_checks[obligation['id']]=check
    return copy.deepcopy(dict(s,project=target,scope=selected['scope'],kind=selected['kind'],origins=selected.get('origins'),origin_status=origin_status,governance_status=gov_status,governance_chain=chain,return_status=returns,open_returns=open_returns,return_checks=return_checks,scope_note=SCOPE))


def _binding(b): return isinstance(b,dict) and set(b)==set(BINDING) and all(text(b[k]) for k in BINDING)
def _snapshot(x):
    need(isinstance(x,dict) and set(x)=={'binding','slots','records'} and _binding(x['binding']),'invalid snapshot binding')
    need(isinstance(x['slots'],dict) and all(text(k) for k in x['slots']) and isinstance(x['records'],dict),'invalid snapshot contents')
    for k,v in x['records'].items():
        need(text(k) and isinstance(v,dict) and text(v.get('kind')) and text(v.get('anchor')),'record needs identity, class and source anchor')
    canonical(x)
    return x


def admit_snapshot(expected,expected_pin,received,required_slots=()):
    need(_binding(expected) and pin(expected_pin),'independently bound receiver and payload pin required')
    _snapshot(received)
    if expected!=received['binding']:return 'BINDING_MISMATCH'
    if digest(received)!=expected_pin:return 'PAYLOAD_MISMATCH'
    if any(k not in received['slots'] or received['slots'][k] is None for k in required_slots):return 'MISSING_REQUIRED_SLOT'
    return 'MATCH_DECLARED_NOT_AUTHORITY'


def make_delta(base,target):
    _snapshot(base);_snapshot(target)
    need(all(base['binding'][k]==target['binding'][k] for k in BINDING if k!='checkpoint'),'cross-scope/goal/branch delta forbidden; rebind full snapshot')
    need(base['binding']['checkpoint']!=target['binding']['checkpoint'],'checkpoint identity must change')
    need(all(k in target['records'] and canonical(v)==canonical(target['records'][k]) for k,v in base['records'].items()),'immutable evidence/history removed or altered; append superseding records')
    return {'base_sha256':digest(base),'target_sha256':digest(target),'target_binding':copy.deepcopy(target['binding']),'set':{k:copy.deepcopy(v) for k,v in target['slots'].items() if k not in base['slots'] or canonical(v)!=canonical(base['slots'][k])},'delete':sorted(base['slots'].keys()-target['slots'].keys()),'append_records':{k:copy.deepcopy(v) for k,v in target['records'].items() if k not in base['records']}}


def apply_delta(base,delta,expected_base_pin,expected_target_pin):
    need(base is not None,'exact base unavailable')
    _snapshot(base);need(pin(expected_base_pin) and pin(expected_target_pin),'independent base and target pins required')
    need(isinstance(delta,dict) and set(delta)=={'base_sha256','target_sha256','target_binding','set','delete','append_records'},'invalid delta')
    need(digest(base)==expected_base_pin==delta['base_sha256'] and expected_target_pin==delta['target_sha256'],'delta base/target pin mismatch')
    need(isinstance(delta['delete'],list) and all(text(k) for k in delta['delete']) and len(set(delta['delete']))==len(delta['delete']) and isinstance(delta['set'],dict) and isinstance(delta['append_records'],dict),'invalid delta changes')
    need(set(delta['delete'])<=base['slots'].keys() and not set(delta['delete'])&delta['set'].keys() and not base['records'].keys()&delta['append_records'].keys(),'inconsistent or overwriting delta')
    y=copy.deepcopy(base);y['binding']=copy.deepcopy(delta['target_binding']);y['slots'].update(copy.deepcopy(delta['set']))
    for k in delta['delete']:del y['slots'][k]
    y['records'].update(copy.deepcopy(delta['append_records']))
    need(canonical(make_delta(base,y))==canonical(delta),'noncanonical or invalid lineage delta')
    need(digest(y)==expected_target_pin,'reconstructed payload mismatch')
    return y


def choose_delivery(base,target):
    _snapshot(target);full={'kind':'FULL','payload':copy.deepcopy(target)}
    if base is None:return full
    # Cross-branch or changed goal uses a full independently rebound view; never silently merge.
    _snapshot(base)
    if all(base['binding'][k]==target['binding'][k] for k in ('scope','project','branch')):
        need(all(k in target['records'] and canonical(v)==canonical(target['records'][k]) for k,v in base['records'].items()),'same-branch snapshot cannot drop retained history')
        if base['binding']['checkpoint']==target['binding']['checkpoint']:need(digest(base)==digest(target),'same checkpoint carries different bytes')
    if any(base['binding'][k]!=target['binding'][k] for k in BINDING if k!='checkpoint'):return full
    if digest(base)==digest(target):return {'kind':'REUSE','payload':{'sha256':digest(target)}}
    d={'kind':'DELTA','payload':make_delta(base,target)}
    return d if len(canonical(d))<len(canonical(full)) else full


def receive_delivery(base,message,expected,expected_target_pin,expected_base_pin,required_slots=()):
    need(isinstance(message,dict) and set(message)=={'kind','payload'},'invalid message')
    if message['kind']=='FULL':
        y=copy.deepcopy(message['payload']);_snapshot(y)
        if base is not None:
            _snapshot(base)
            if all(base['binding'][k]==y['binding'][k] for k in ('scope','project','branch')):
                need(pin(expected_base_pin) and digest(base)==expected_base_pin,'same-branch full snapshot needs independently pinned previous state')
                need(all(k in y['records'] and canonical(v)==canonical(y['records'][k]) for k,v in base['records'].items()),'full snapshot cannot drop or overwrite retained evidence/history')
                if base['binding']['checkpoint']==y['binding']['checkpoint']:need(digest(base)==digest(y),'same checkpoint carries different bytes')
    elif message['kind']=='DELTA':y=apply_delta(base,message['payload'],expected_base_pin,expected_target_pin)
    elif message['kind']=='REUSE':
        need(base is not None and expected_base_pin==expected_target_pin==digest(base)==message['payload'].get('sha256'),'reuse requires exact retained snapshot');y=copy.deepcopy(base)
    else:raise ValueError('unknown delivery kind')
    need(admit_snapshot(expected,expected_target_pin,y,required_slots)=='MATCH_DECLARED_NOT_AUTHORITY','receiver binding/payload/slots mismatch')
    return y


def assess_reference(ref,obs,*,content_only=False,alternative_admitted=False):
    """Separate provider identity, revision, access, bytes, structure and consumer eligibility."""
    keys=('provider','scope','object_id','file_id')
    need(all(text(ref.get(k)) for k in keys) and text(ref.get('representation')),'target reference unresolved')
    need(ref.get('version') is None or text(ref['version']),'invalid expected revision')
    need(ref.get('size') is None or type(ref['size']) is int and ref['size']>=0,'invalid expected size')
    need(ref.get('sha256') is None or pin(ref['sha256']),'invalid expected digest')
    stage=obs.get('stage');need(stage in ('METADATA','RECEIPT','BYTES','DENIED','UNAVAILABLE','LOCAL_MISSING','LOCAL_LIMIT','TEXT'),'invalid observed stage')
    identical=all(text(obs.get(k)) and obs[k]==ref[k] for k in keys)
    identity='MATCH' if identical else 'UNRESOLVED' if any(not text(obs.get(k)) for k in keys) else 'MISMATCH'
    revision='UNRESOLVED' if not text(ref.get('version')) or not text(obs.get('version')) else 'MATCH' if ref['version']==obs['version'] else 'MISMATCH'
    representation='MATCH' if obs.get('representation')==ref['representation'] else 'MISMATCH'
    r=dict(identity=identity,revision=revision,representation=representation,access=stage,bytes='NOT_OBSERVED',structure='NOT_OBSERVED',eligibility='NOT_ADMITTED',scope_note=SCOPE)
    if stage!='BYTES':return r
    if not text(obs.get('runtime')) or not text(obs.get('evidence_ref')) or not pin(obs.get('observed_sha256')) or type(obs.get('observed_size')) is not int or obs['observed_size']<0:
        r['bytes']='OBSERVATION_INCOMPLETE';return r
    if ref.get('size') is not None and ref['size']!=obs['observed_size']:r['bytes']='SIZE_MISMATCH';return r
    if ref.get('sha256') is None:r['bytes']='OBSERVED_UNPINNED'
    elif obs['observed_sha256']!=ref['sha256']:r['bytes']='DIGEST_MISMATCH';return r
    else:r['bytes']='PIN_MATCH'
    r['structure']=obs.get('structure','UNKNOWN')
    if ref.get('format') is not None and ref['format']!=obs.get('checked_format'):r['structure']='FORMAT_CHECK_MISMATCH'
    if r['bytes']!='PIN_MATCH' or r['structure']!='PASS' or representation!='MATCH':return r
    if identical and revision=='MATCH':r['eligibility']='EXACT_OBJECT_AND_CONTENT_MATCH_DECLARED'
    elif identical and revision=='UNRESOLVED' and content_only is True:r['eligibility']='CONTENT_ONLY_MATCH_DECLARED'
    elif content_only is True and alternative_admitted is True and identity!='UNRESOLVED' and obs.get('scope')==ref['scope']:
        r['eligibility']='ALTERNATE_CONTENT_MATCH_DECLARED'
    return r


def route_status(attempts,ref,operation,access_epoch):
    need(all(text(ref.get(k)) for k in ('provider','scope','object_id')) and text(operation) and text(access_epoch),'route identity unresolved')
    relevant=[x for x in attempts if all(x.get(k)==ref[k] for k in ('provider','scope','object_id')) and x.get('operation')==operation and x.get('state') in ('DENIED','RAW_PATH_UNAVAILABLE')]
    if any(x.get('access_epoch')==access_epoch for x in relevant):return 'CLOSED_UNCHANGED'
    if relevant:return 'REVIEW_CHANGED_ACCESS'
    return 'UNTRIED_DECLARED_ROUTE'


def inspect_local(path,format='binary',max_unpacked=512*1024*1024,max_members=25000,max_file=512*1024*1024):
    """Local read-only, bounded, nonextracting validation. Only authorized explicit paths."""
    p=Path(path)
    if p.is_symlink() or not p.is_file():return {'stage':'LOCAL_MISSING','structure':'NOT_OBSERVED'}
    if p.stat().st_size>max_file:return {'stage':'LOCAL_LIMIT','structure':'HOLD_LIMIT'}
    h=hashlib.sha256();size=0
    try:
        with p.open('rb') as f:
            for b in iter(lambda:f.read(1024*1024),b''):
                size+=len(b);need(size<=max_file,'file exceeded read limit');h.update(b)
    except (OSError,ValueError) as e:return {'stage':'UNAVAILABLE','reason':str(e),'structure':'NOT_OBSERVED'}
    r={'stage':'BYTES','observed_size':size,'observed_sha256':h.hexdigest(),'structure':'UNKNOWN','checked_format':format}
    if format=='binary':r['structure']='PASS';return r
    if format!='zip':return r # Delegate specialized formats to their owner.
    try:
        with zipfile.ZipFile(p) as z:
            entries=z.infolist();names=set();normalized=set()
            if len(entries)>max_members or sum(i.file_size for i in entries)>max_unpacked:r['structure']='HOLD_LIMIT';return r
            for i in entries:
                name=i.filename;pn=PurePosixPath(name);mode=(i.external_attr>>16)&0xffff;ft=stat.S_IFMT(mode)
                if not name or '\\' in name or '\x00' in name or pn.is_absolute() or '..' in pn.parts or re.match(r'^[A-Za-z]:',name) or name in names or str(pn) in normalized or ft not in (0,stat.S_IFREG,stat.S_IFDIR):r['structure']='FAIL';r['reason']='unsafe/duplicate ZIP member';return r
                names.add(name);normalized.add(str(pn))
            r['structure']='PASS' if z.testzip() is None else 'FAIL';r['members']=len(entries)
    except (OSError,RuntimeError,NotImplementedError,zipfile.BadZipFile,ValueError,EOFError) as e:r['structure']='FAIL';r['reason']=str(e)
    return r


def _evidence_match(req,ev):
    return isinstance(ev,dict) and ev.get('admitted') is True and all(text(req.get(k)) and ev.get(k)==req[k] for k in ('source','revision','property')) and isinstance(req.get('allowed_grades'),list) and ev.get('grade') in req['allowed_grades'] and ev.get('grade') not in ('DENIED','UNAVAILABLE','UNKNOWN','PROTECTED')


def workfront(tasks,requirements,evidence):
    """Positive least-fixed-point support. Task references need independently admitted done status.
    Each route is AND; routes are OR. An empty route means explicitly no prerequisite.
    A prior completed task with invalid support is retained as historical, not silently replayed.
    """
    need(all(text(k) and not k.startswith('task:') for k in requirements),'reserved requirement prefix')
    for k,t in tasks.items():
        need(text(k) and isinstance(t,dict) and isinstance(t.get('routes'),list) and all(isinstance(route,list) and all(text(x) for x in route) for route in t['routes']),'invalid workfront route')
        need(t.get('authority') in ('VALID','REVOKED','UNKNOWN'),'invalid authority declaration')
        for route in t['routes']:
            for x in route:need((x[5:] in tasks) if x.startswith('task:') else x in requirements,'unknown dependency '+x)
    # PKCA-004: accept the exact EDAR case variants; never infer safe replay
    # from an explicit unrecognized value or a conflicting completed effect.
    def effect(t):
        if 'effect' not in t:return 'LEGACY_UNSPECIFIED'
        x=t['effect']
        if not isinstance(x,str):return 'UNRESOLVED'
        return x.upper() if x in ('unknown','UNKNOWN','in_progress','IN_PROGRESS','not_started','NOT_STARTED','verified_done','VERIFIED_DONE') else 'UNRESOLVED'
    def completed_effect_ok(t):return effect(t) in ('LEGACY_UNSPECIFIED','VERIFIED_DONE')
    passed={k for k,r in requirements.items() if _evidence_match(r,evidence.get(k))};done=set()
    def supported(t):return any(all(x in passed or (x.startswith('task:') and x[5:] in done) for x in route) for route in t['routes'])
    while True:
        extra={k for k,t in tasks.items() if t.get('status')=='VERIFIED_DONE' and completed_effect_ok(t) and supported(t)}-done
        if not extra:break
        done|=extra
    out={}
    for k,t in tasks.items():
        s=t.get('status');e=effect(t)
        if s=='PROTECTED':v='PRESERVE_PROTECTED'
        elif e=='UNKNOWN':v='RECONCILE_PRIOR_EFFECT'
        elif s=='IN_PROGRESS' or e=='IN_PROGRESS':v='RECONCILE_IN_PROGRESS'
        elif e=='UNRESOLVED':v='EFFECT_UNRESOLVED'
        elif e=='VERIFIED_DONE' and s!='VERIFIED_DONE':v='RECONCILE_COMPLETED_EFFECT'
        elif s=='VERIFIED_DONE' and e=='NOT_STARTED':v='RECONCILE_COMPLETION_EFFECT'
        elif s=='VERIFIED_DONE':v='ALREADY_DONE_SUPPORTED' if k in done else 'RECHECK_COMPLETION_SUPPORT'
        elif s in ('CANCELLED','CLOSED','REJECTED'):v='PRESERVE_HISTORY'
        elif t['authority']!='VALID':v='AUTHORITY_HOLD'
        elif s in ('PENDING','BLOCKED','PROVISIONAL'):v='ELIGIBLE_DECLARED' if supported(t) else 'DEPENDENCY_HOLD'
        else:v='STATE_UNRESOLVED'
        out[k]=v
    return out


def archive_plan(items,mode,coverage_complete,*,critical_state=True,base_verified=False):
    """Declared archive scope accounting. Does not assert permission or inspect actual bytes."""
    need(mode in ('REFERENCE_FIRST','INCREMENTAL','SELF_CONTAINED') and type(coverage_complete) is bool and type(critical_state) is bool and type(base_verified) is bool,'invalid archive policy')
    need(all(isinstance(i,dict) and text(i.get('id')) and all(type(i.get(k)) is bool for k in ('in_scope','permitted','required','embedded','verified_bytes')) for i in items),'invalid inventory')
    need(len({i['id'] for i in items})==len(items),'duplicate source identity')
    gaps=[];excluded=[];refs=[];groups={}
    for i in items:
        if not i['in_scope'] or not i['permitted']:
            excluded.append(i['id']);need(not i['embedded'],'excluded source embedded');
            if i['in_scope'] and i['required']:gaps.append(i['id'])
            continue
        if i['embedded'] and i['verified_bytes'] and pin(i.get('sha256')):groups.setdefault(i['sha256'],[]).append(i['id'])
        else:
            refs.append(i['id'])
            if i['required'] and (mode=='SELF_CONTAINED' or i['embedded'] or i.get('reference_usable') is not True):gaps.append(i['id'])
    status='CRITICAL_STATE_MISSING' if not critical_state else 'BASE_UNRESOLVED' if mode=='INCREMENTAL' and not base_verified else 'PARTIAL_REQUIRED_BYTES' if gaps else 'COVERAGE_UNKNOWN' if mode=='SELF_CONTAINED' and not coverage_complete else 'DECLARED_SCOPE_SATISFIED'
    return dict(status=status,gaps=sorted(gaps),excluded=sorted(excluded),references=sorted(refs),content_groups={k:sorted(v) for k,v in groups.items()},coverage_complete=coverage_complete,scope_note=SCOPE)


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('operation',choices=['project','admit','delta','receive','reference','route','workfront','archive','inspect']);p.add_argument('input');p.add_argument('--format',default='binary');a=p.parse_args()
    try:
        if a.operation=='inspect':out=inspect_local(a.input,a.format)
        else:
            d=strict_load(a.input)
            if a.operation=='project':out=project_view(d['model'],d['target'],d['at'])
            elif a.operation=='admit':out=admit_snapshot(d['expected'],d['expected_pin'],d['received'],d.get('required_slots',[]))
            elif a.operation=='delta':out=choose_delivery(d.get('base'),d['target'])
            elif a.operation=='receive':out=receive_delivery(d.get('base'),d['message'],d['expected'],d['expected_target_pin'],d.get('expected_base_pin'),d.get('required_slots',[]))
            elif a.operation=='reference':out=assess_reference(d['reference'],d['observation'],content_only=d.get('content_only',False),alternative_admitted=d.get('alternative_admitted',False))
            elif a.operation=='route':out=route_status(d['attempts'],d['reference'],d['operation'],d['access_epoch'])
            elif a.operation=='workfront':out=workfront(d['tasks'],d['requirements'],d['evidence'])
            else:out=archive_plan(d['items'],d['mode'],d['coverage_complete'],critical_state=d.get('critical_state',True),base_verified=d.get('base_verified',False))
        print(json.dumps(out,ensure_ascii=False,indent=2));return 0
    except (ValueError,KeyError,TypeError,OSError,RecursionError) as e:
        print(json.dumps({'status':'INVALID_INPUT','reason':str(e),'scope':SCOPE}));return 2
if __name__=='__main__':raise SystemExit(main())
