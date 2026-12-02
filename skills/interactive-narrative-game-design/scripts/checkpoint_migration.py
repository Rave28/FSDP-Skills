#!/usr/bin/env python3
"""Conservative prefix-preserving migration for admitted W032-format HTML stories.
Read data only. Never execute HTML. Caller supplies independently selected exact
artifact identities and already-reviewed old/new models. No future equivalence.
"""
import argparse, base64, hashlib, json, re
from pathlib import Path

MARK=b'<script id="bundle" type="application/json">'
END=b'</script>'
LIMIT=16_000_000

def need(ok,message):
    if not ok:raise ValueError(message)
def sha(b):return hashlib.sha256(b).hexdigest()
def digest(x):return sha(json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False).encode())
def pairs(rows):
    d={}
    for k,v in rows:
        need(k not in d,'Duplicate JSON key');d[k]=v
    return d
def strict_json(b):
    def invalid(s):raise ValueError('Nonfinite JSON number')
    return json.loads(b,object_pairs_hook=pairs,parse_constant=invalid)
def fields(x,ks):need(isinstance(x,dict) and set(x)==set(ks.split()),'Unexpected contract fields')
def ids(xs):
    need(isinstance(xs,list) and all(isinstance(x,str) and x.strip() for x in xs) and len(xs)==len(set(xs)),'Invalid ID list')
    return set(xs)
def unpack(raw,expected):
    need(isinstance(raw,bytes) and len(raw)<=LIMIT and isinstance(expected,str) and sha(raw)==expected,'Artifact identity mismatch or size limit')
    need(raw.count(MARK)==1,'Expected exactly one authored JSON block')
    a,rest=raw.split(MARK,1);need(END in rest,'Missing JSON block end');payload,b=rest.split(END,1)
    shell=a+MARK+b'__BUNDLE__'+END+b
    d=strict_json(payload);fields(d,'graph media ui embedded revision')
    g,m=d['graph'],d['media'];need(g['status']=='COMPILED','Graph not compiled');fields(m,'graph_sha256 locales assets variants choice_labels');need(m['graph_sha256']==digest(g),'Graph binding mismatch')
    need(d['revision']==digest({'media':digest(m),'ui':d['ui'],'template':sha(shell)}),'Runtime revision mismatch')
    locales=ids(m['locales']);need(0<len(locales)<=12 and set(d['ui'])==locales,'Locale mismatch')
    need(isinstance(g['views'],dict) and 0<len(g['views'])<=10000 and g['start'] in g['views'],'Invalid graph')
    need(isinstance(m['assets'],dict) and len(m['assets'])<=256 and set(m['assets'])==set(d['embedded']),'Embedded asset coverage mismatch')
    for k,asset in m['assets'].items():
        fields(asset,'path kind sha256 facts scope');need(asset['scope']=='local_preview','Asset scope not admitted');ids(asset['facts']);kind=asset['kind'];need(kind in ('svg','wav'),'Unsupported asset kind')
        prefix='data:'+('image/svg+xml' if kind=='svg' else 'audio/wav')+';base64,';s=d['embedded'][k];need(isinstance(s,str) and s.startswith(prefix),'Embedded asset type mismatch')
        raw_asset=base64.b64decode(s[len(prefix):],validate=True);need(sha(raw_asset)==asset['sha256'],'Embedded asset digest mismatch')
    # Validate the traversed graph structure and locale entries. Full story/media
    # admission remains with their original owners and is not inferred here.
    return d,shell

def frame(b,key):
    g,m=b['graph'],b['media'];v=g['views'][key];fields(v,'scene flags variant known_before known_after reveals choices choice_order ending witness')
    need(isinstance(v['flags'],dict) and all(type(x) is bool for x in v['flags'].values()),'Invalid flags')
    before,after,reveals=(ids(v[x]) for x in ('known_before','known_after','reveals'));need(before|reveals==after,'Invalid knowledge transition')
    need(isinstance(v['choices'],dict) and ids(v['choice_order'])==set(v['choices']) and all(t in g['views'] for t in v['choices'].values()),'Invalid choice edges')
    need((v['ending'] is None and bool(v['choices'])) or (isinstance(v['ending'],str) and not v['choices']),'Invalid terminal state')
    entries=m['variants'][v['variant']];loc=ids(m['locales']);need(set(entries)==loc,'Variant locale mismatch')
    assets={};labels={}
    for l,e in entries.items():
        fields(e,'text text_facts visual alt alt_facts audio audio_fallback fallback_facts audio_budget_ms')
        for role in ('visual','audio'):
            a=e[role]
            if a is not None:
                need(a in m['assets'],'Missing bound asset');assets[a]=m['assets'][a]
    for c in v['choice_order']:
        e=m['choice_labels'][c];need(set(e)==loc,'Choice locale mismatch');labels[c]=e
    # Internal compiled view IDs and representative witness histories are not
    # visible; chosen successors are checked by replaying the actual prefix.
    return {'scene':v['scene'],'variant':v['variant'],'flags':v['flags'],'known_before':sorted(before),'known_after':sorted(after),'reveals':sorted(reveals),'ending':v['ending'],'choice_order':v['choice_order'],'entries':entries,'choice_labels':labels,'used_assets':assets,'ui':b['ui'],'locale_order':m['locales']}

def migrate(old,new,checkpoint,expected_old_sha,expected_new_sha):
    o,os=unpack(old,expected_old_sha);n,ns=unpack(new,expected_new_sha)
    need(os==ns,'Runtime shell changed; requires separate runtime equivalence review')
    fields(checkpoint,'revision history');h=checkpoint['history'];need(checkpoint['revision']==o['revision'],'Checkpoint source revision mismatch');need(isinstance(h,list) and len(h)<=10000 and all(isinstance(c,str) and c.strip() for c in h),'Invalid history')
    req={'old_html_sha256':expected_old_sha,'new_html_sha256':expected_new_sha,'checkpoint':checkpoint}
    result={'input_sha256':digest(req),'old_html_sha256':expected_old_sha,'new_html_sha256':expected_new_sha,'source_revision':o['revision'],'target_revision':n['revision'],'future_scope':'NOT_CERTIFIED','authority':'NOT_GRANTED','scope':'Exact admitted bytes, identical runtime shell, declared frames and all locale entries along replayed prefix; not semantic equivalence of changed text, future paths, authentication, comprehension or permission.'}
    # Validate the complete original history even if the target differs early.
    oi=o['graph']['start'];of=[]
    for i in range(len(h)+1):
        of.append(frame(o,oi))
        if i<len(h):
            need(h[i] in o['graph']['views'][oi]['choices'],'Invalid original history');oi=o['graph']['views'][oi]['choices'][h[i]]
    ni=n['graph']['start'];matched=[]
    for i,prior in enumerate(of):
        current=frame(n,ni)
        changed=[k for k in prior if digest(prior[k])!=digest(current[k])]
        if changed:return {**result,'status':'REVIEW_REQUIRED','checkpoint':None,'first_changed_frame':i,'changed_fields':changed,'matched_frames':len(matched),'matched_frame_digests':matched}
        matched.append(digest(prior))
        if i<len(h):
            need(h[i] in n['graph']['views'][ni]['choices'],'Inconsistent target edge');ni=n['graph']['views'][ni]['choices'][h[i]]
    return {**result,'status':'PREFIX_PRESERVED','checkpoint':{'revision':n['revision'],'history':list(h)},'matched_frames':len(matched),'matched_frame_digests':matched,'target_view':ni,'target_scene':n['graph']['views'][ni]['scene']}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('old',type=Path);p.add_argument('new',type=Path);p.add_argument('checkpoint',type=Path);p.add_argument('--old-sha256',required=True);p.add_argument('--new-sha256',required=True);a=p.parse_args()
    try:
        need(a.old.stat().st_size<=LIMIT and a.new.stat().st_size<=LIMIT and a.checkpoint.stat().st_size<=20000,'Input too large')
        r=migrate(a.old.read_bytes(),a.new.read_bytes(),strict_json(a.checkpoint.read_bytes()),a.old_sha256,a.new_sha256);print(json.dumps(r,ensure_ascii=False,sort_keys=True,indent=2));return 0
    except (ValueError,TypeError,KeyError,IndexError,AttributeError,OSError,RecursionError) as e:
        print(json.dumps({'status':'INVALID_INPUT','reason':str(e),'checkpoint':None}));return 2
if __name__=='__main__':raise SystemExit(main())
