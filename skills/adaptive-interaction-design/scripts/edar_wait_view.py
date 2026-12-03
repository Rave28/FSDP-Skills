#!/usr/bin/env python3
"""EDAR.1 offline waiting presentation descriptor, not an actual native control."""
import argparse,json
from pathlib import Path
FIELDS=('project','task','gate','target_revision','attempt_key','acceptance_id','consumer_id')
STATES=('AWAITING_EXTERNAL_RESULT','VERIFICATION_REQUIRED','SOURCE_UNAVAILABLE','BINDING_CHANGED','FAILED','RECOVERY_REQUIRED','ACCEPTED','ALREADY_COMPLETED','AUTHORITY_HOLD')
COPY={
'en':('Awaiting external result','Runner completed — Verify & continue','Verification pending','Check status','External evidence required','Provide result evidence','Recover current wait binding and verify fresh evidence; continue the identified consumer only if the existing gate is admitted and currently authorized. Do not dispatch, rerun, merge or grant new permission from this signal.','Provide the missing source/run identity or evidence for this wait; do not initiate a new run.'),
'ar':('بانتظار النتيجة الخارجية','اكتمل Runner — تحقق وتابع','التحقق معلق','تحقق من الحالة','الأدلة الخارجية مطلوبة','قدّم أدلة النتيجة','استعد ارتباط الانتظار الحالي وتحقق من الأدلة الحديثة؛ تابع الإجراء التابع المحدد فقط إذا تحقق الشرط القائم وبقي التفويض صالحًا. لا تبدأ تشغيلًا أو إعادة تشغيل أو دمجًا ولا تمنح صلاحية جديدة من هذه الإشارة.','قدّم هوية المصدر أو التشغيل المفقودة أو الأدلة لهذا الانتظار؛ لا تبدأ تشغيلًا جديدًا.'),
'fr':('En attente du résultat externe','Runner terminé — Vérifier et poursuivre','Vérification en attente','Vérifier le statut','Preuves externes nécessaires','Fournir les preuves du résultat','Retrouver le contexte actuel de l’attente et vérifier les preuves récentes ; poursuivre l’action dépendante identifiée seulement si la condition existante est satisfaite et l’autorisation toujours valide. Ne pas lancer, relancer, fusionner ni accorder de nouvelle permission à partir de ce signal.','Fournir l’identité de la source ou de l’exécution manquante, ou les preuves de cette attente ; ne pas lancer une nouvelle exécution.')}

SIGNAL={"en":"I report that this runner has completed; verify rather than assume success.","ar":"أبلغ عن اكتمال هذا التشغيل؛ تحقق منه ولا تفترض النجاح.","fr":"Je signale la fin de cette exécution ; vérifier plutôt que supposer le succès."}

def project(doc):
    if not isinstance(doc,dict): raise ValueError('object required')
    for field in ('native_supported','plain_text','protected','independent_ready'):
        if type(doc.get(field)) is not bool: raise ValueError('invalid '+field)
    state=doc.get('state'); gate=doc.get('gate'); b=doc.get('binding')
    if state not in STATES or not isinstance(gate,str) or not gate.strip(): raise ValueError('invalid state or gate')
    if b is not None and (not isinstance(b,dict) or set(b)!=set(FIELDS) or b['gate']!=gate or any(not isinstance(x,str) or not x.strip() for x in b.values())): raise ValueError('invalid binding')
    locale=doc.get('locale')
    if not isinstance(locale,str): raise ValueError('locale required')
    lang=locale.lower().replace('_','-').split('-')[0]
    if lang not in COPY: raise ValueError('author equivalent directly for this locale')
    # Consumer disposition overrides a provider-only status when both are supplied.
    consumer=doc.get('consumer_action')
    overrides={'RECONCILE_PRIOR_EFFECT':'RECOVERY_REQUIRED','CHECK_EXISTING_EFFECT':'RECOVERY_REQUIRED','AUTHORITY_HOLD':'AUTHORITY_HOLD','RECONCILE_BINDING':'BINDING_CHANGED','ALREADY_COMPLETED':'ALREADY_COMPLETED','RESUME_ELIGIBLE':'ACCEPTED','DIAGNOSE_FAILURE':'FAILED','RECONCILE_PRODUCER':'RECOVERY_REQUIRED','WAIT_FOR_SIGNAL':'AWAITING_EXTERNAL_RESULT','VERIFY_RESULT':'VERIFICATION_REQUIRED','REQUEST_EVIDENCE':'SOURCE_UNAVAILABLE','HOLD':'VERIFICATION_REQUIRED'}
    if consumer is not None:
        if not isinstance(consumer,str) or consumer not in overrides: raise ValueError('invalid consumer disposition')
        wanted=overrides[consumer]
        if consumer in ('WAIT_FOR_SIGNAL','RESUME_ELIGIBLE','DIAGNOSE_FAILURE','RECONCILE_PRODUCER','REQUEST_EVIDENCE') and state!=wanted: raise ValueError('consumer disposition contradicts dependency')
        state=wanted
    # No artificial user gate: these modes are advisory, no action is emitted.
    if doc['protected']: return {'mode':'PROTECTED_FORMAT','state':state}
    if doc['independent_ready']: return {'mode':'CONTINUE_INDEPENDENT','state':state}
    if state not in ('AWAITING_EXTERNAL_RESULT','VERIFICATION_REQUIRED','SOURCE_UNAVAILABLE'): return {'mode':'ROUTE_CURRENT_STATE','state':state}
    t= COPY[lang]
    needs_source=b is None or state=='SOURCE_UNAVAILABLE'
    if needs_source: title,label,verb=t[4],t[5],t[7]
    elif state=='VERIFICATION_REQUIRED': title,label,verb=t[2],t[3],t[6]
    else: title,label,verb=t[0],t[1],t[6]
    identity={'gate':gate} if b is None else b
    check_request=verb+'\nEDAR.1 '+json.dumps(identity,sort_keys=True,ensure_ascii=False,separators=(',',':'))
    signal=state=='AWAITING_EXTERNAL_RESULT' and not needs_source
    request=SIGNAL[lang]+'\n'+check_request if signal else check_request
    return {'mode':'NATIVE_ELIGIBLE' if doc['native_supported'] and not doc['plain_text'] else 'TEXT_EQUIVALENT','state':state,'title':title,'label':label,'request':request,'fallback':request,'status_label':t[3] if signal else None,'status_request':check_request if signal else None,'binding':identity,'effect':'REQUEST_VERIFICATION_OR_EVIDENCE_ONLY','scope':'Conditional presentation descriptor; no native render, monitoring or action occurred.'}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('input');a=p.parse_args()
    def pairs(seq):
        d={}
        for k,v in seq:
            if k in d: raise ValueError('duplicate key: '+k)
            d[k]=v
        return d
    def invalid(_): raise ValueError('nonfinite JSON')
    try: print(json.dumps(project(json.loads(Path(a.input).read_text(encoding='utf-8'),object_pairs_hook=pairs,parse_constant=invalid)),ensure_ascii=False,indent=2));return 0
    except (ValueError,OSError,RecursionError) as e: print(json.dumps({'mode':'INVALID_INPUT','reason':str(e)},ensure_ascii=False));return 2
if __name__=='__main__': raise SystemExit(main())
