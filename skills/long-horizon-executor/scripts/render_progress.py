#!/usr/bin/env python3
"""Optional read-only rendering of an already reconciled v1 checkpoint.
Structural validation is NOT source verification or authorization. No writes.
"""
import argparse, re, html
from pathlib import Path
from validate_checkpoint import load_checkpoint, validate

WORDS={
'en':{'title':'Roadmap progress','record':'Recorded state; not independently authenticated','time':'Time unknown','next':'Next exact action','count':'recorded verified / non-cancelled milestones','PENDING':'planned','IN_PROGRESS':'in progress','VERIFIED_DONE':'verified in recorded scope','BLOCKED':'blocked','PROVISIONAL':'provisional','CANCELLED':'cancelled'},
'ar':{'title':'تقدم خارطة العمل','record':'حالة مسجلة؛ لا يثبت العرض صحة الأدلة بذاته','time':'وقت التحقق غير معلوم','next':'الخطوة التالية','count':'منجز حسب السجل / المراحل غير الملغاة','PENDING':'مخطط','IN_PROGRESS':'قيد التنفيذ','VERIFIED_DONE':'متحقق ضمن النطاق المسجل','BLOCKED':'متوقف على شرط','PROVISIONAL':'مشروط / يحتاج تحققًا','CANCELLED':'ملغى'}}
ICONS={'PENDING':'○','IN_PROGRESS':'◉','VERIFIED_DONE':'✓','BLOCKED':'⏸','PROVISIONAL':'◐','CANCELLED':'–'}

def plain(s):
    s=' '.join(str(s).split());s=html.escape(s,quote=False)
    return re.sub(r'([\\`*_\[\]{}])',r'\\\1',s)

def render(doc,locale='en',next_id=None):
    try: errors=validate(doc)
    except (TypeError,KeyError,AttributeError,RecursionError) as exc:raise ValueError('invalid checkpoint shape') from exc
    if errors:raise ValueError('; '.join(errors))
    if locale not in WORDS:raise ValueError('unsupported locale')
    w=WORDS[locale]; tasks=doc['tasks']; by={t['id']:t for t in tasks}
    if next_id is not None:
        t=by.get(next_id)
        if not t or t['status'] not in ('PENDING','IN_PROGRESS') or any(by[d]['status']!='VERIFIED_DONE' for d in t['depends_on']):raise ValueError('next-id not structurally ready; reconcile state first')
    done=sum(t['status']=='VERIFIED_DONE' for t in tasks);den=sum(t['status']!='CANCELLED' for t in tasks)
    lines=['## '+w['title'], '',w['record']+' | '+plain(doc.get('last_checked_at') or w['time']),f'{done}/{den} {w["count"]}' if den else w['count']+': 0', '']
    for t in tasks:
        status=t['status']; icon='→' if t['id']==next_id else ICONS[status]
        note=plain(t.get('notes') or '')
        label=w[status]
        # Do not synthesize evidence or promote a pending task.
        if status=='VERIFIED_DONE':
            kinds=sorted({e['kind'] for e in t.get('evidence',[]) if e['kind'] in ('LOCAL_CHECKED','EXTERNAL_OBSERVED')});label+=' ('+', '.join(kinds)+')'
        lines.append(f'{icon} {plain(t["id"])} — {plain(t["title"])} · {label}'+(' · '+note if note else ''))
    lines.extend(['',f'**{w["next"]}:** '+plain(doc['next_exact_action'])])
    return '\n'.join(lines)+'\n'

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('checkpoint',type=Path);p.add_argument('--locale',choices=WORDS,default='en');p.add_argument('--next-id');a=p.parse_args()
    try:print(render(load_checkpoint(a.checkpoint),a.locale,a.next_id),end='')
    except (OSError,ValueError) as exc:p.exit(2,'HOLD: '+str(exc)+'\n')
if __name__=='__main__':main()
