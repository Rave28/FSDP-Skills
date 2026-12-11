"""Consume a verified source-bound case once, generate three distinct local outputs,
and bind actual checked output bytes to a new workspace projection.
The caller must admit the source case using build_cognitive_case.py first.
"""
import argparse, copy, hashlib, json
from pathlib import Path
from cognitive_workspace import digest, fact_ref, claim_ref, project, plan, radar


def read(p):return json.loads(p.read_text(encoding='utf-8'))
def dump(p,v):p.write_text(json.dumps(v,ensure_ascii=False,sort_keys=True,indent=2)+'\n',encoding='utf-8')
def sha(b):return hashlib.sha256(b).hexdigest()
def need(x,m):
    if not x:raise ValueError(m)

def produce(source_dir,out):
    out.mkdir(parents=True,exist_ok=True)
    s=read(source_dir/'workspace.json'); source=read(source_dir/'source_map.json'); cases=read(source_dir/'scenarios.json'); returns=read(source_dir/'return_preview.json'); checks=read(source_dir/'recheck.json')
    initial=plan(s,['design','handoff','evidence'],11)
    need(initial['full_within_budget'] and initial['minimum_full_cost']==11,'unexpected initial plan')
    expected=read(source_dir/'delivery_oracle.json');need(all(initial[k]==v for k,v in expected.items()),'source-bound plan mismatch')
    src_pin=digest(source)
    common={'schema':1,'source_map':source,'source_map_sha256':src_pin,'initial_workspace_sha256':digest(s),'initial_plan':initial,'claim_projection':project(s),
            'scenario_comparison':{k:{'minimum_full_cost':v['plan']['minimum_full_cost'],'maximal_goals':[m['goals'] for m in v['plan']['maximal_within_budget']],
                                      'held_claims':sorted(i for i,c in v['projection'].items() if c['status']=='HOLD'),'supported_claims':sorted(i for i,c in v['projection'].items() if c['status']=='SUPPORTED')} for k,v in cases.items()},
            'branch_return_status':{x['id']:x['status'] for x in returns['candidates']},'preview_recheck':checks,
            'boundaries':'Local model and exact bytes only. Effort costs illustrative; no click/render authentication, no deployment or transfer.'}
    dump(out/'COMMON_KNOWLEDGE_MAP.json',common); common_sha=sha((out/'COMMON_KNOWLEDGE_MAP.json').read_bytes()); pin_line=f'`COMMON_KNOWLEDGE_MAP.json` SHA-256: `{common_sha}`'
    pp=source['model_result']; cost=common['initial_plan']; sc=common['scenario_comparison']
    rows='\n'.join(f"| `{k}` | {v['minimum_full_cost'] if v['minimum_full_cost'] is not None else 'غير ممكن ضمن المسارات المعروضة'} | {', '.join(v['held_claims']) or '—'} |" for k,v in sc.items())
    design=f'''# AID V2.10+EDAR.1 — التصميم الوظيفي المتكامل FDL-05

{pin_line}

## الهدف
تحويل AID من واجهة لاختيار الأوامر إلى مساحة عمل تُدار بالمخرجات والمعرفة والتبعيات، مع المحافظة على الوظائف السابقة. النطاق مرشح محلي قابل لإعادة التشغيل، لا تثبيت ولا نشر ولا دمج PR #147. الهيكل ليس محرك تنفيذ ذاتي ولا آلية لإثبات حقيقة ادعاءات المستخدم.

## التنقيح المعماري
الوحدة المشتركة هي «مساحة معرفة محددة الهوية»: مشروع، مساحة، هدف، فرع، سجل حقائق مراجعة، نتائج بعقود، مجموعات دعم، آثار معلقة إن وُجدت، مسارات عمليات مشتركة، وقواعد فرص. لا نخلط قبول البيانات مع صحة معناها أو إذن تنفيذها. يستعمل المالك المختص أدواته ومصادره الفعلية.

| الوظيفة | الإضافة المحلية الفعلية | الحد |
|---|---|---|
| Outcome Compiler | استعمال النواة الأصلية حرفيًا؛ تصفية المسارات بالأدلة والآثار، تكلفة العمل المتبقي، بدائل قصوى بالاحتواء | لا استنتاج تلقائي لكفاية المسارات أو لتوفر القدرات |
| Living Answer | نتيجة بعقد وقيمة، مع بدائل دعم منطقية؛ إظهار الشواهد الحية والمتضررة والتبعيات | الشواهد وعقود الدلالة يراجعها مالك المجال |
| Cognitive Opportunity Radar | قواعد مصدر/هدف، تعيين مخرج جديد أو نقص معلومة، تجنب إعادة المخرج المثبت | لا مراقبة خلفية أو بحث عبر مشاريع بغير إذن |
| Counterfactual Workspace | تفريع مستقل مضبوط ببصمة الأساس؛ معاينة أثر الفرضية؛ ترشيح نتائج قابلة للرجوع دون دمج تلقائي | الفروع الافتراضية ليست ملاحظات فعلية |
| Knowledge-to-Action Bridge | فحص مقدمة المصدر وشروط الهدف وتعيين فعل معرفي محدد، ثم استعمال نتيجته في التخطيط والمخرجات | لا إثبات النقل الدلالي بواسطة اسم أو بصمة |

## الدلالة الرياضية
لكل نتيجة مجموعة بدائل دعم؛ البديل اقتران مراجع دقيقة، والنتيجة تبقى مدعومة إذا بقي بديل واحد كاملًا صالحًا. رسم تبعيات النتائج لا دوري. بالإجراء الاستقرائي على الترتيب الطوبولوجي تكون النتيجة المدعومة هي التي لها شاهد معلن ناجح، لا التي يبدو نصها معقولًا. هوية النتيجة الدلالية مستقلة عن هوية إيصال الشاهد؛ يمكن تبديل الشاهد دون الادعاء بأن الإيصال القديم تغير.

للمخرجات المختارة نبحث عن اتحاد مسار واحد لكل مخرج داخل لوحة عمليات واحدة مؤهلة، والتكلفة مجموع العمليات الفريدة غير المستبقاة. لأن التكاليف غير سالبة، يكفي تعداد اتحادات المسارات؛ التعداد المستقل لمجموعات العمليات يوافق الحد الأدنى. لا يضمن التوافق الثنائي الإمكان الجماعي؛ لا تُفترض الأهلية المشتركة خارج اللوحة المقدمة. عند عدم كفاية الميزانية نعطي كل بديل أقصى بالاحتواء بدل اختيار أولوية مخترعة.

المعاينة مرتبطة بعقود الأهداف والعمليات ومسارات الشواهد والكلفة المتبقية، لا باسم زر أو بصمة مساحة كاملة. إعادة الفحص ترفض التغير المؤثر وتقبل بقاء هذه العقود. الاستلام المقارن مع نسخة معاينة متوقعة شرط مستقل عن الأهلية، ولا يثبت الضغط الفعلي.

## تطبيق على مخرجات FDL-05 الحقيقية
حُققت ملفات الأساس V2.9 وعددها {source['baseline_members']}، ونموذج المترجم، وإيصال NATIVE-02. الحساب الأول المعاد: عمل منفصل **{pp['separate_cost']}**؛ دمج المسارات الفردية الأرخص **{pp['best_union_of_individual_minima']}**؛ مسار مشترك **{pp['minimum_full_cost']}**. الهدف الجديد يجمع مذكرة التصميم، مذكرة الاستئناف، ومراجعة الأدلة. عملية جرد الأساس مستبقاة فعليًا. في القائمة المعلنة لهذا المثال، الحد المشترك المتبقي **{cost['minimum_full_cost']}**، مقابل **{cost['best_union_of_individual_minima']}** لأفضل اتحاد للمسارات الفردية الأرخص. هذه وحدات افتراضية، لا وقت أو توكنات أو تكلفة مالية مقاسة. الحل المباشر القوي مع نفس الأدلة يستطيع بلوغ القيمة نفسها.

| الحالة | أقل كلفة لجميع الأهداف | النتائج المعلقة |
|---|---:|---|
{rows}

سحب شاهد حسابي واحد يحفظ النتيجة عبر الشاهد الآخر؛ ليس الشاهدان دليلين تجريبيين مستقلين، فهما يعالجان نفس نموذج الإدخال. تغيير النموذج يحجب النتيجة التابعة حتى تجديد الإثبات، لكنه لا يحجب مراجعة إيصال التفاعل المستقل. تغيير اللغة لا يغير عقد خطة الإنتاج المصرح به هنا (توليد النص النهائي بلغته يبقى واجبًا مستقلًا).

## استكشاف الفروع والنقل
في فرع اللغة الفرنسية، الملاحظة المحمولة عن عدم إثبات المنشأ مرشحة للمراجعة لأن شاهدها الأصلي ما زال صالحًا في الفرع الرئيسي. نتيجة اللغة الخاصة بالفرع لا تعبر لأن شاهدها الافتراضي ليس شاهدًا في الأصل. لا تُدمج الفروع ولا تنقل الأذونات. عرض الفرع يحفظ النتائج القديمة، ويبين ما تغير وما بقي.

## تجربة الاستخدام
واجهة واحدة تعرض المخرجات، الشواهد، الفرص، ومعاينة الفرع. المستخدم يحدد النتيجة أو الفرضية لا صيغة برومبت جديدة. العرض المحلي يستهلك الإسقاطات التي ولدها المحرك؛ ليس مبرمجًا ليخترع حقائق أو يبدل حالة خارجية. يمكن إعادة الفحص من JSON في سطر الأوامر. تستعمل المحادثة أدواتها الأصلية عندما تكون متاحة، وإلا تقدم نصًا مكافئًا. النتيجة المباشرة البسيطة لا تستدعي فتح لوحة.

## البرهان الوظيفي وحدوده
هذه المذكرة ومذكرة الاستئناف ومراجعة الأدلة مخرجات فعلية مولدة من خريطة واحدة. بعد التوليد تُفحص بايتاتها وشروط ربطها بالمصدر. ذلك يثبت اتصال المكونات في التنفيذ المحلي؛ لا يثبت أن المستخدم أسرع، أو أن المنصة تعرض واجهة سليمة، أو أن الذكاء الاصطناعي صار أقوى. لا إعادة للمتصفح المحجوب سابقًا ولا ادعاء CI جديد.
'''
    reentry=f'''# START NEXT — AID FDL-05 / V2.10+EDAR.1 local candidate

{pin_line}

## الحالة والحدود
المهمة هي تطوير AID عمليًا، مع المحافظة على السلسلة V2.9+EDAR.1 والرصيد التاريخي. موافقة المالك على الابتكارات الخمسة تسمح بتصميمها وتطوير نسخ محلية منها؛ لا تشمل التثبيت أو الدمج أو نشرًا خارجيًا أو عبور حدود حسابات أخرى. لا تُستأنف دراسات محمية ولا PR #147. القواعد الأصلية للمهارة ومصادرها موروثة دون إبطال.

## الهويات التي يجب الحفاظ عليها
- FDL04 cumulative V2: `{source['base_archive']}`.
- V2.9 candidate skill.zip: `{source['baseline_skill']}`.
- Outcome Compiler exploratory ZIP: `{source['prototype']}`.
- Native02 recorded receipt: `{source['native02_receipt']}`. Exact text `{source['native02_request']}`; origin/rendering unknown.
- Current common knowledge map: `{common_sha}`. Bind final V2.10 package by its manifest; do not infer installation or repo truth.

## العمل المحلي المنجز وكيفية استعماله
توجد النواة `scripts/cognitive_workspace.py`، ومترجم المسارات `scripts/aid_outcome_compiler.py`، ودليل `references/cognitive-studio.md`. يقدّم سجل `workspace.json` قبل الاستهلاك و`workspace_after.json` بعد إنشاء الوثائق المحلية؛ إن تغير شاهد أو هدف فاعمل بإسقاط جديد. افصل الفرع الافتراضي عن الحالة الفعلية. يمكن للمستقبل استعمال `/studio` بصفتها طلبًا محادثيًا لا أمرًا مثبتًا، أو الأدوات المحلية على السجل المصرح به.

مثال إعادة الاستفادة: اختر نتيجة مدعومة، اختر فعلًا ذا معنى عليها، استعمل الخريطة دون إعادة قراءة كل الأرشيف، وارجع فقط إلى الشواهد الناقصة. قبل قبول نتيجة من فرع، قارن العقد والشواهد في الأصل؛ لا تستورد الفرضيات أو الأذونات.

## المرحلة التالية المشروطة
لا يلزم تكرار NATIVE-01/02 أو صناعة إيصالات جديدة كهدف في ذاته. إذا توفرت مهمة فعلية جديدة ذات مخرجات متعددة أو نتائج تتغير شروطها، طبّق الاستوديو عليها واختر مقارنة مباشرة عادلة مع نفس المصادر والأهداف. إذا توافرت واجهة مأذونة وملاحظة فعلية جديدة، يمكن اختبار العرض والاستعمال؛ العائق الإداري السابق محفوظ ولا يُتجاوز. لا تثبّت المهارة ولا تدمجها دون إذن خاص. لا تعد هذا الملف وحده إثبات تسليم إلى حساب آخر.
'''
    review=f'''# مراجعة الأدلة — FDL-05

{pin_line}

## ما تم التحقق منه محليًا
- سلامة وسلاسل بصمات حزم FDL04 V2 وV1 والمرشح V2.9 ({source['baseline_members']} ملفًا)، ومطابقة أعضاء النموذج الأولي لقائمة SHA-256.
- نص NATIVE-02 المعاد بناؤه من العقد يطابق النص المحفوظ في هذه المحادثة وإيصالها: `{source['native02_request']}`. حالة النموذج `{s['claims']['receipt_scope']['value']['local_model']}`. قيمة `route=native-action` ومعلومات الاختيارات جزء من الرسالة المستلمة؛ ليست رصدًا مستقلاً لحالة الجهاز أو إثباتًا لنقرة بعينها.
- إعادة الحساب بالمترجم الأصلي وتعداد مجموعات العمليات: {pp['minimum_full_cost']} مقابل {pp['best_union_of_individual_minima']} و{pp['separate_cost']} في المثال الأصلي، و{cost['minimum_full_cost']} مقابل {cost['best_union_of_individual_minima']} في القائمة الجديدة بعد استبقاء جرد الأساس. الوحدات معلنة افتراضيًا.
- الاختبارات الشرطية: فقد شاهد واحد يبقي النتيجة؛ فقد كل الشواهد يعلقها؛ تغيير المصدر يعطل المخرجات التابعة فقط؛ نتائج الاستكشاف لا تُقبل في الأصل إلا بعد صلاحية الشواهد فيه. إعادة الفحص المحلي للطلب تفصل تطابق النص عن قبول الخطة وعن التنفيذ.

## حدود الاستنتاج
| طبقة | الحالة |
|---|---|
| سلامة الملفات والحسابات المحلية | متحققة في النطاق المعين |
| استلام محتوى الطلب السابق | متحقق من الرسالة والإيصال، لا منشأ UI |
| عرض واجهة المستخدم، DOM وAX | غير مرصود؛ رفض المتصفح سابقًا محفوظ |
| إتاحة القدرات والأذونات الخارجية | لا يقررها هذا المثال |
| تثبيت المهارة أو CI أو الدمج | غير منفذة في هذه المرحلة |
| قياس أداء المستخدم أو وفورات حقيقية أو تحسن استدلال النموذج | غير مثبت |

## نتيجة النقل المعرفي
قاعدة الاشتراك ليست مجرد إزالة تكرار بعد اختيار المسارات الفردية؛ بل اختيار العملية وفق منفعتها لمجموعة أهداف. وقاعدة حفظ النتيجة ليست حفظ الإيصال القديم بعد تغير البيانات؛ بل التحقق من بديل دعم ما زال يثبت نفس عقد النتيجة. تحولت هاتان القاعدتان إلى تخطيط وإسقاط وعودة انتقائية في مساحة واحدة. لا دليل على جدة عالمية أو تفوق معرفي تجريبي، ولا حاجة لادعاء ذلك لإثبات الوظيفة المحلية.
'''
    for name,txt in [('DESIGN_AR.md',design),('REENTRY.md',reentry),('EVIDENCE_REVIEW_AR.md',review)]:
        (out/name).write_text(txt,encoding='utf-8')
    # Read actual output bytes back. Check exact common binding, distinct artifacts, key preserved assertions.
    members={}
    for name in ('COMMON_KNOWLEDGE_MAP.json','DESIGN_AR.md','REENTRY.md','EVIDENCE_REVIEW_AR.md'):
        b=(out/name).read_bytes();need(b,'empty artifact');members[name]={'sha256':sha(b),'bytes':len(b)}
        if name.endswith('.md'):need(common_sha in b.decode('utf-8'),'common source map not bound: '+name)
    need(len({v['sha256'] for v in members.values()})==4,'distinct artifacts')
    need(read(out/'COMMON_KNOWLEDGE_MAP.json')['source_map']==source,'source map equality')
    need(source['native02_request'] in (out/'EVIDENCE_REVIEW_AR.md').read_text(encoding='utf-8'),'receipt link')
    need(source['baseline_skill'] in (out/'REENTRY.md').read_text(encoding='utf-8'),'candidate link')
    receipt={'schema':1,'common_map_sha256':common_sha,'artifacts':members,'checks':['readback bytes','common map pin','source map equality','distinct documents','receipt/candidate anchor'],
             'status':'LOCAL_OUTPUTS_VERIFIED','limitations':'No remote transfer, install, live UI proof or measured efficiency.'}
    dump(out/'LOCAL_CONSUMPTION_RECEIPT.json',receipt)
    # Update a separate actual projection using the read-back evidence. Old workspace and previews remain immutable.
    after=copy.deepcopy(s); af=after['facts']; ac=after['claims']
    af['local_consumption']= {'value':receipt,'source':'produce_cognitive_deliverables.py: actual readback of output files','revision':sha((out/'LOCAL_CONSUMPTION_RECEIPT.json').read_bytes()),'kind':'local_observation','status':'admitted'}
    fr=fact_ref(after,'local_consumption')
    ac['shared_map_consumed']={'contract':'shared map consumed by distinct checked local artifacts','value':{'files':['DESIGN_AR.md','REENTRY.md'],'map':common_sha},'supports':[[fr,claim_ref(after,'joint_delivery_model')]],'level':'reviewed'}
    ac['scope_note_consumed']={'contract':'bounded receipt scope used in reviewer artifact','value':members['EVIDENCE_REVIEW_AR.md']['sha256'],'supports':[[fr,claim_ref(after,'receipt_scope')]],'level':'reviewed'}
    op=after['planning']['operations']
    # Output reuse is bound to actual language/source/consumer inputs; fresh work may still be planned.
    for k in ('shared_map','write_design','write_handoff'):
        op[k]['retention_dependencies']=[fact_ref(after,'language'),claim_ref(after,'joint_delivery_model')]
    op['write_review']['retention_dependencies']=[fact_ref(after,'language'),claim_ref(after,'receipt_scope'),fact_ref(after,'baseline')]
    for k in ('shared_map','receipt_review','write_design','write_handoff','write_review'):
        inputs=copy.deepcopy([*op[k]['requires'],*op[k].get('retention_dependencies',[])]); key='done_'+k
        ac[key]={'contract':{'operation':k,'contract':op[k]['contract'],'inputs':inputs},'value':'completed','supports':[[*inputs,fr]],'level':'reviewed'}
        op[k]['retain']=claim_ref(after,key)
    post=plan(after,['design','handoff','evidence'],0);need(post['minimum_full_cost']==0 and post['full_within_budget'],'remaining plan after actual local outputs')
    after_radar=radar(after,['design','handoff','evidence']);need({r['id']:r['status'] for r in after_radar}['shared-delivery-map']=='ALREADY_SUPPORTED','opportunity consumed');need({r['id']:r['status'] for r in after_radar}['ui-assessment']=='TARGET_PREMISE_MISSING','unresolved UI remains')
    dump(out/'workspace_after.json',after);dump(out/'plan_after.json',post);dump(out/'radar_after.json',after_radar)
    return {'receipt':receipt,'post_plan':post,'post_radar':after_radar,'workspace_after_sha256':digest(after)}

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('source_case',type=Path);p.add_argument('outdir',type=Path);a=p.parse_args();r=produce(a.source_case,a.outdir);print(json.dumps({'outputs':r['receipt']['artifacts'],'remaining_model_cost':r['post_plan']['minimum_full_cost'],'radar':{v['id']:v['status'] for v in r['post_radar']},'after_workspace_sha256':r['workspace_after_sha256']},ensure_ascii=False,indent=2))
