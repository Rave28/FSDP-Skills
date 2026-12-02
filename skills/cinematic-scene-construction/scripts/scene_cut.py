"""Build an editable cut ledger from explicitly declared scene and evidence assets."""
from input_util import *
from html import escape

KINDS={'planned_illustration','fictional_scene','observed_record','model_output','reenactment'}
LABELS={'planned_illustration':'ILLUSTRATION','fictional_scene':'FICTION','model_output':'MODEL RESULT','reenactment':'REENACTMENT'}

def solve(d):
    need(d['mode']=='cuts','unknown mode')
    claims=distinct(d['claims'],lo=0,hi=128)
    for k,c in claims.items():
        need(c['kind'] in ('observed','model','fiction'),'bad claim kind');text(c['text'])
    assets=distinct(d['assets'],lo=1,hi=128)
    lengths={}; anchors={}
    for k,a in assets.items():
        need(a['kind'] in KINDS,'unknown asset kind');lengths[k]=integer(a['duration_ms'],1,3_600_000)
        text(a['locator']);boolean(a['declared_preview_permission']);anchors[k]={}
        for r in items(a.get('anchors',[]),0,128):
            c=text(r['claim']);need(c in claims and c not in anchors[k],'invalid or repeated evidence anchor')
            lo=integer(r['from_ms'],0,lengths[k]);hi=integer(r['to_ms'],0,lengths[k]);need(lo<hi,'empty evidence span')
            need((claims[c]['kind']=='observed' and a['kind']=='observed_record') or (claims[c]['kind']=='model' and a['kind']=='model_output') or (claims[c]['kind']=='fiction' and a['kind']=='fictional_scene'),'claim evidence class mismatch')
            locus=text(r['locus']) if a['kind']=='model_output' else text(r.get('locus',a['locator']))
            anchors[k][c]=(lo,hi,locus)
    shots=distinct(d['shots'],lo=1,hi=128);checked={}
    for k,s in shots.items():
        v=s['visual'];need(v in assets,'missing visual');a=assets[v];need(a['declared_preview_permission'],'declared visual permission missing')
        start=integer(s['in_ms'],0,lengths[v]);end=integer(s['out_ms'],0,lengths[v]);need(start<end,'empty or reversed shot')
        required=LABELS.get(a['kind']);label=s.get('label','')
        need(isinstance(label,str),'invalid label')
        tags={v.strip() for v in label.split('|') if v.strip()}
        need(tags<=set(LABELS.values())|{'MODEL ONLY'},'unknown label token')
        if required:need(required in tags,'required continuous visual label missing: '+required)
        evidence=[];seen=set()
        for e in items(s.get('evidence',[]),0,128):
            c=text(e['claim']);u=text(e['asset']);need(c in claims and u in assets and c in anchors[u],'no matching source anchor')
            need(c not in seen,'duplicate claim in shot');seen.add(c)
            need(assets[u]['declared_preview_permission'],'declared evidence use missing')
            lo,hi,locus=anchors[u][c];ei=integer(e['from_ms'],0,lengths[u]);eo=integer(e['to_ms'],0,lengths[u]);need(ei<=lo<hi<=eo,'citation span omits evidence anchor')
            if u==v:need(start<=lo<hi<=end,'visible trim omits evidence anchor')
            if claims[c]['kind']=='model':need(bool(tags&{'MODEL ONLY','MODEL RESULT'}),'model claim requires model label throughout shot')
            if claims[c]['kind']=='fiction':need('FICTION' in tags,'fiction claim requires fictional label')
            if claims[c]['kind']=='observed':need(a['kind']!='fictional_scene','fiction cannot imply observed event')
            evidence.append({'claim':c,'kind':claims[c]['kind'],'text':claims[c]['text'],'asset':u,'locator':assets[u]['locator'],'source_span_ms':[ei,eo],'locus':locus,'span_semantics':'planned evidence-card span, not observation time' if assets[u]['kind']=='model_output' else 'declared media span'})
        stated=unique_text(s.get('claim_ids',[]),0,128);need(set(stated)==seen,'explicit claim lacks source binding')
        checked[k]={'shot_id':k,'visual':v,'visual_kind':a['kind'],'source_span_ms':[start,end],'duration_ms':end-start,'label':label,'framing':text(s['framing']),'movement':text(s['movement']),'image_plan':text(s['image_plan']),'sound_plan':text(s['sound_plan']),'narration':text(s['narration']),'evidence':evidence}
    required=set(unique_text(d['required_claims'],0,128));need(required<=set(claims),'unknown required claim')
    result={}
    for name,c in distinct(d['cuts'],lo=1,hi=16).items():
        order=[text(i) for i in items(c['order'],1,128)];need(set(order)<=set(shots),'unknown shot');pos=0;seen=set();timeline=[]
        for k in order:
            s=checked[k];dur=s['duration_ms'];timeline.append({**s,'start_ms':pos,'end_ms':pos+dur});pos+=dur;seen.update(e['claim'] for e in s['evidence'])
        need(required<=seen,'cut omits protected claims')
        result[name]={'intent':text(c['intent']),'duration_ms':pos,'timeline':timeline,'covered_claims':sorted(seen),'remaining_review':'Check narration, temporal juxtaposition, implied causation, evidence adequacy, consent, sound and actual rendered output; this ledger checks declared bindings only.'}
    return {'status':'DECLARED_CUT_PLAN_CONSISTENT','title':text(d['title']),'cuts':result,'actual_footage_created':False}


def stamp(ms,srt=False):
    sec,ms=divmod(ms,1000);mins,sec=divmod(sec,60);hours,mins=divmod(mins,60)
    return f'{hours:02}:{mins:02}:{sec:02}{"," if srt else "."}{ms:03}'

def render_html(r):
    e=lambda x:escape(str(x),quote=True)
    body=['<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>'+e(r['title'])+'</title><style>body{font:16px/1.55 system-ui,sans-serif;max-width:1050px;margin:40px auto;padding:0 24px;color:#172535;background:#f8fafc}h1{font-size:32px}h2{border-top:2px solid #b5c9cf;padding-top:22px}article{border:1px solid #cbd5df;background:white;margin:18px 0;border-radius:8px;padding:18px}.time{font-variant-numeric:tabular-nums;color:#41586c;font-weight:650}.label{display:inline-block;background:#e5edf1;padding:3px 8px;font-size:12px}.shot{display:grid;grid-template-columns:1fr 1.25fr;gap:24px}.frame{border:2px solid #456575;aspect-ratio:16/9;padding:14px;display:flex;flex-direction:column;justify-content:space-between;background:#eef5f4}small{color:#41586c}@media(max-width:650px){.shot{display:block}}</style><body>','<h1>'+e(r['title'])+'</h1><p>Editable production storyboard. Planned illustrations, not actual footage. The source and evidence classes are declared, not independently authenticated.</p>']
    for k,c in r['cuts'].items():
        body.append('<h2>'+e(k.replace('_',' ').title())+' &middot; '+e(stamp(c['duration_ms']))+'</h2><p>'+e(c['intent'])+'</p>')
        for s in c['timeline']:
            body.append('<article><div class="time">'+e(stamp(s['start_ms']))+' &ndash; '+e(stamp(s['end_ms']))+' &middot; '+e(s['shot_id'])+'</div><div class="shot"><div class="frame"><small>'+e(s['framing'])+' / '+e(s['movement'])+'</small><strong>'+e(s['image_plan'])+'</strong><span class="label">'+e(s['label'])+'</span></div><div><b>Voice / narration</b><p>'+e(s['narration'])+'</p><b>Sound</b><p>'+e(s['sound_plan'])+'</p><small>Evidence: '+e('; '.join(f"{a['claim']} [{a['kind']}] — {a['locator']}; {a['locus']}" for a in s['evidence']) or 'No factual assertion')+'</small></div></div></article>')
        body.append('<p><small>'+e(c['remaining_review'])+'</small></p>')
    body.append('</body></html>');return '\n'.join(body)

def render_srt(c):
    return '\n\n'.join(f"{i}\n{stamp(s['start_ms'],True)} --> {stamp(s['end_ms'],True)}\n[{s['label']}]\n{s['narration']}" for i,s in enumerate(c['timeline'],1))+'\n'

if __name__=='__main__':cli(solve)
