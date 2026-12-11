"""Produce offline Arabic companion from exact Python-generated source case and consumed outputs."""
import argparse,json,hashlib
from pathlib import Path
from cognitive_workspace import digest,project,plan,prepare,radar,compare,fork,recheck

def load(p):return json.loads(p.read_text(encoding='utf-8'))
def build(case_dir,consumption):
    original=load(case_dir/'workspace.json');after=load(consumption/'workspace_after.json');branches=load(case_dir/'branches.json')
    returns=load(case_dir/'return_preview.json')['candidates'];goals=['design','handoff','evidence']
    names={'main':'قبل إنتاج المخرجات — الحالة الفعلية','after':'بعد إنتاج المخرجات — الحالة الفعلية','language-only':'قبل الإنتاج / تغير اللغة','compiler-revision':'قبل الإنتاج / تغير نموذج المصدر','one-witness-lost':'قبل الإنتاج / فقد شاهد واحد','both-witnesses-lost':'قبل الإنتاج / فقد الشاهدين','shared-unavailable':'قبل الإنتاج / المسار المشترك غير متاح','post-language':'بعد الإنتاج / تغير اللغة','post-model':'بعد الإنتاج / تغير النموذج','post-witness':'بعد الإنتاج / فقد شاهد واحد'}
    states={'main':original,'after':after,**branches,'post-language':fork(after,'post-language',{'language':'fr'}),'post-model':fork(after,'post-model',{'compiler_model':'changed-model-pin'}),'post-witness':fork(after,'post-witness',{'compiler_run':'withdrawn-one-proof'})}
    cases={};npreviews=0
    for k,s in states.items():
        p=project(s);claims={}
        for cid,c in s['claims'].items():
            consumers=sorted(other for other,z in s['claims'].items() if any(r['type']=='claim' and r['id']==cid for g in z['supports'] for r in g))
            claims[cid]={**p[cid],'value':c['value'],'contract':c['contract'],'supports':c['supports'],'consumers':consumers}
        plans={}
        for mask in range(8):
            gs=[g for i,g in enumerate(goals) if mask&(1<<i)];x=plan(s,gs,20);cost=x['minimum_full_cost'];previews=[]
            if mask and cost is not None and cost<=20:
                for chosen in x['optimal_full_plans']:
                    z=prepare(s,gs,cost,chosen);assert recheck(z,s)['valid'];previews.append(z);npreviews+=1
            plans[str(mask)]={'cost':cost,'separate':x['separate_cost'],'dedup':x['best_union_of_individual_minima'],'previews':previews,'blocked':[{'operation':n,'gaps':v} for n,v in x['blocked_operations'].items()]}
        cases[k]={'label':names[k],'mode':s['mode'],'workspace':digest(s),'claims':claims,'plans':plans,'radar':radar(s,goals),'impact':compare(after if k.startswith('post-') or k=='after' else original,s),'returns':returns if k=='language-only' else []}
    labels={'goals':{'design':'التصميم','handoff':'الاستئناف','evidence':'الأدلة'},'operations':{'inventory':'جرد الأساس','design_analysis':'تحليل التصميم المستقل','handoff_analysis':'تحليل الاستئناف المستقل','shared_map':'الخريطة المعرفية المشتركة','receipt_review':'مراجعة الإيصال','write_design':'كتابة مذكرة التصميم','write_handoff':'كتابة مذكرة الاستئناف','write_review':'كتابة مراجعة الأدلة'},'claims':{'inventory_done':'جرد الأساس مثبت','compiler_result':'الحد الحسابي لمترجم الأهداف','receipt_scope':'حدود دليل التفاعل','report_language':'لغة المذكرة','joint_operation_insight':'نتيجة اختيار العمليات المشتركة','ui_success_hypothesis':'فرضية العرض الناجح','joint_delivery_model':'نموذج تكلفة المخرجات','portable_scope_note':'ملاحظة قابلة للنقل','branch_language_note':'نتيجة خاصة بالفرع','shared_map_consumed':'استهلاك الخريطة المشتركة','scope_note_consumed':'استهلاك دليل النطاق','done_shared_map':'إنجاز الخريطة','done_receipt_review':'إنجاز مراجعة الإيصال','done_write_design':'إنجاز التصميم','done_write_handoff':'إنجاز الاستئناف','done_write_review':'إنجاز المراجعة'},'rules':{'shared-delivery-map':'خريطة تسليم مشتركة','receipt-evidence-bridge':'نقل دليل الإيصال إلى المراجعة','ui-assessment':'تقييم العرض الفعلي','already-known-minimum':'عدم تكرار الحساب المثبت','prototype-to-new-design':'نقل آلية المترجم إلى المهمة الحالية'},'status':{'SUPPORTED':'مدعومة','HOLD':'معلقة','HYPOTHESIS':'فرضية','ALREADY_SUPPORTED':'مخرج مثبت بالفعل','CANDIDATE_FOR_REVIEW':'فرصة مؤهلة للمراجعة','TARGET_PREMISE_MISSING':'شرط هدف مفقود','SOURCE_UNSUPPORTED':'دعم المصدر مفقود','EFFECT_UNRESOLVED':'أثر غير محسوم','OUTPUT_CONFLICT':'تعارض عقد المخرج','ELIGIBLE_FOR_REVIEW':'مرشحة للعودة بعد المراجعة','TARGET_SUPPORT_MISSING':'شاهد الهدف غير متاح','CONFLICT':'تعارض','SOURCE_UNSUPPORTED':'دعم المصدر غير متاح'}}
    body={'schema':1,'goals':goals,'cases':cases,'labels':labels,'source':load(case_dir/'source_map.json'),'prepared_previews':npreviews};return {**body,'bundle':digest(body)}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('case',type=Path);p.add_argument('consumption',type=Path);p.add_argument('output',type=Path);p.add_argument('--data',type=Path);a=p.parse_args();d=build(a.case,a.consumption);base=Path(__file__).resolve().parents[1]/'assets';t=(base/'cognitive-studio-template.html').read_text(encoding='utf-8');js=(base/'cognitive-studio-view.js').read_text(encoding='utf-8');encoded=json.dumps(d,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c');out=t.replace('__STUDIO_DATA__',encoded).replace('__STUDIO_VIEW__',js);a.output.write_text(out,encoding='utf-8');
    if a.data:a.data.write_text(json.dumps(d,ensure_ascii=False,indent=2,sort_keys=True)+'\n',encoding='utf-8')
    print(json.dumps({'cases':len(d['cases']),'prepared_previews':d['prepared_previews'],'goal_subsets':len(d['cases'])*8,'bundle':d['bundle'],'html_sha256':hashlib.sha256(a.output.read_bytes()).hexdigest()},indent=2))
if __name__=='__main__':main()
