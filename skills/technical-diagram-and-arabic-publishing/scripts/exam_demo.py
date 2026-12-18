"""Original 2AS technical exam demonstration, using the bounded TDAP V2 engines.
Not a claim of ministerial curriculum approval. Run in a separate output directory.
Teacher and student sources produced separately; do not give teacher archive to student.
"""
from pathlib import Path
from itertools import product
import json,re,math,html,sys,hashlib
from xml.etree import ElementTree as ET
from logic_engine import build,verify,simulate
from contact_ladder import draw_ladder,verify_ladder
from text_fit import measure,compose_fitted
from publishing import render_pdf,bind,outline_svg
from industrial_cad import generate
from axonometric import draw_exploded,verify_exploded
from compose_figure import audit

LOGIC={'inputs':['p','a','b','c'],'gates':[{'id':'t','kind':'AND','inputs':['b','c']},{'id':'u','kind':'OR','inputs':['a','t']},{'id':'S','kind':'AND','inputs':['p','u']}],'outputs':['S']}
CONTACTS=[[[('p',1)]],[[('a',1)],[('b',1),('c',1)]]]
MARKS=[4,2,3,3,3,3,2];TIMES=[12,8,12,15,20,25,13,15]
CSS='''@page{size:A4;margin:11mm 13mm 11mm}*{box-sizing:border-box}html,body{margin:0;padding:0}body{font-family:"Noto Naskh Arabic","Amiri",serif;direction:rtl;color:#111;font-size:12.1pt;line-height:1.43} .sheet{position:relative;min-height:270mm;padding-bottom:10mm;break-after:page}.sheet:last-child{break-after:auto}header{text-align:center;border-bottom:1.1pt solid #111;padding-bottom:2mm;margin-bottom:3mm;font-size:10.4pt;line-height:1.35}header strong{font-size:13pt}h1{font-size:17pt;margin:3mm 0 2mm;text-align:center;line-height:1.35}h2{font-size:13.6pt;margin:4mm 0 1.5mm;padding:1mm 0;border-bottom:.65pt solid #333;line-height:1.35}h3{font-size:12.6pt;margin:2mm 0 1mm}p{margin:1.3mm 0 2mm}table{border-collapse:collapse;width:100%;margin:1.5mm 0 3mm;font-size:11.1pt;break-inside:avoid}td,th{border:.6pt solid #444;padding:1.05mm 1.6mm;text-align:center;vertical-align:middle;line-height:1.3}th{background:#ededed;font-weight:700}.tech{direction:ltr;unicode-bidi:isolate;font-family:"DejaVu Sans",sans-serif;font-size:.92em;white-space:nowrap}.ltr{direction:ltr;unicode-bidi:isolate}.technical-figure{break-inside:avoid}.technical-figure>svg{position:absolute!important;max-width:none!important;margin:0!important}.technical-figure span{margin:0!important;padding:0!important}.vector{direction:ltr;margin:1mm auto;text-align:center;break-inside:avoid}.vector svg{display:block;width:100%;height:auto}.caption{font-size:10.2pt;text-align:center;line-height:1.35;margin:1mm 0 2mm}.note{border:1px solid #777;background:#f7f7f7;padding:2mm 3mm;font-size:10.8pt;line-height:1.45;margin:2mm 0}.q{margin:2.1mm 0 3.6mm}.score{display:inline-block;font-weight:bold;white-space:nowrap}.anshead{border-bottom:1px solid #777;font-size:11.5pt;padding:1mm 0 2mm}.mini{font-size:10.2pt}.linebox{height:7mm;border-bottom:.55pt solid #aaa}.footer{position:absolute;bottom:0;left:0;right:0;text-align:center;border-top:.65pt solid #555;padding-top:1.5mm;font-family:"DejaVu Sans",sans-serif;font-size:9pt;direction:ltr}.truth{width:112mm;margin:1mm auto 2mm;direction:ltr;font-family:"DejaVu Sans",sans-serif;font-size:10pt}.truth td,.truth th{padding:.8mm 2mm;line-height:1.1}.truth th:last-child{width:30%}.blank{border:.7pt solid #999;min-height:43mm;margin:1mm 0 2mm}.blank svg{width:100%;height:auto;display:block}.pair{display:flex;flex-direction:row;gap:4mm;align-items:start}.pair>div{flex:1;min-width:0}.left{text-align:left;direction:ltr}.kmap{direction:ltr;width:80mm;margin:0 auto;font-family:"DejaVu Sans",sans-serif;font-size:11pt}.kmap td,.kmap th{width:20%;height:9mm}.smalltable td{height:8mm}.thin td,.thin th{padding:.65mm 1mm}.flowlegend{font-size:10.5pt;line-height:1.4}.points{font-weight:bold;font-size:11pt}.overview-svg svg{max-height:125mm}.side-svg svg{max-height:94mm}.writing-large{min-height:60mm}.answer-diagram svg{height:61mm;width:100%}.answer-diagram{margin:1mm 0 2mm;border:.7pt solid #999}'''

def T(s):return '<bdi dir="ltr" class="tech">'+html.escape(str(s))+'</bdi>'
def row(cells,head=False):return '<tr>'+''.join(('<th>' if head else '<td>')+str(c)+('</th>' if head else '</td>') for c in cells)+'</tr>'
def table(headers,rows,cls=''):return f'<table class="{cls}">'+row(headers,True)+''.join(row(r) for r in rows)+'</table>'
def section(t):return '<h2>'+t+'</h2>'
def q(n,s,marks):return f'<div class="q"><b>س{n} ـ </b>{s} <span class="score">({marks} ن)</span></div>'
def lines(n):return '<div class="linebox"></div>'*n
def sheet(body,i,total,role,title):
    top='الجمهورية الجزائرية الديمقراطية الشعبية<br>الثانوية: ................................................　 الموسم الدراسي: '+T('2026–2027')+'<br>السنة الثانية ثانوي ـ تقني رياضي / هندسة كهربائية<br><strong>'+title+'</strong>'
    return '<section class="sheet" data-audience="'+role+'"><header>'+top+'</header>'+body+f'<footer class="footer">{i} / {total}</footer></section>'
def doc(pages):return '<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><title>اختبار الهندسة الكهربائية</title><style>'+CSS+'</style></head><body>'+''.join(pages)+'</body></html>'
def svgroot(w,h,b):return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-label="Technical diagram">'+b+'</svg>'
def line(x,y,u,v,arrow=False,stroke=2):return f'<line x1="{x}" y1="{y}" x2="{u}" y2="{v}" stroke="#222" stroke-width="{stroke}"'+(' marker-end="url(#arr)"' if arrow else '')+'/>'
def path(d,arrow=False):return f'<path d="{d}" stroke="#222" stroke-width="2" fill="none"'+(' marker-end="url(#arr)"' if arrow else '')+'/>'
def label(x,y,s,size=18):return f'<text x="{x}" y="{y}" text-anchor="middle" font-family="DejaVu Sans" font-size="{size}" fill="#111">{html.escape(s)}</text>'
def rect(x,y,w,h,fill='white'):return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="#222" stroke-width="2"/>'
def defs():return '<defs><marker id="arr" markerWidth="7" markerHeight="7" refX="6" refY="3.5" orient="auto"><path d="M0 0 L7 3.5 L0 7 Z" fill="#222"/></marker></defs>'
def lab(id,x,y,w,h,s,pt=11):return dict(id=id,x=x,y=y,w=w,h=h,font_pt=pt,segments=[{'text':s,'dir':'rtl'}])
def context():
    b=defs()+rect(285,104,430,108,'#f6f6f6')+label(680,198,'A-0',19)+line(24,150,285,150,True)+line(715,150,980,150,True)+line(500,279,500,212,True)
    for i,k in enumerate('WRCE'):
        x=335+110*i;b+=line(x,62,x,104,True)+label(x,49,k,18)
    l=[lab('f',305,114,390,54,'تعبئة العبوات وغلقها وفرزها',12),lab('in',5,75,265,65,'عبوات فارغة وحبوب وأغطية',10.5),lab('out',730,75,265,65,'عبوات مفحوصة ومفروزة',10.5),lab('m',350,280,300,45,'المحطة الآلية والعامل',10.5)]
    return svgroot(1000,331,b),l

def functional(teacher):
    b=defs();l=[];xs=[75,305,535,765];yy=122;w=168;h=74
    # Material input to A1; separate grain/lid input branches enter left edges lower than F1/F2.
    b+=line(8,146,xs[0],146,True)+line(xs[-1]+w,146,990,146,True)+label(23,134,'F0',15)+label(970,134,'F4',15)
    for i,x in enumerate(xs):
        b+=rect(x,yy,w,h,'#f8f8f8')+label(x+w-25,yy+h-8,'A'+str(i+1),15)+line(x+w/2,55,x+w/2,yy,True)+line(x+w/2,250,x+w/2,yy+h,True)
        if i<3:b+=line(x+w,146,xs[i+1],146,True)+label((x+w+xs[i+1])/2,137,'F'+str(i+1),14)
        if teacher:
            l.append(lab('a'+str(i),x+5,yy+3,w-10,46,['قدّم العبوات','املأ العبوات','ثبّت الأغطية','افحص وافرز'][i],10.5))
            b+=label(x+w/2,272,['M1','V','A','M2 + B'][i],16)
        else:
            b+=line(x+13,yy+37,x+w-13,yy+37,False,1)+line(x+18,272,x+w-18,272,False,1)
    # Common controls, explicit branches; arrows are functional, not electrical.
    b+=line(159,55,849,55,False,1.5)+label(500,40,'W   R   C   E',18)
    # External material lanes, entering lower left faces, below main process path.
    b+=path('M 10 219 H 150 Q 159 207 168 219 H 280 V 177 H 305',True)+label(125,211,'G',16)
    b+=path('M 10 234 H 150 Q 159 222 168 234 H 380 Q 389 222 398 234 H 510 V 177 H 535',True)+label(430,225,'L',16)
    return svgroot(1000,287,b),l

def composed(pair,measurements,key):
    s,l=pair;m=measure(s,l,178);measurements[key]=m
    if not m['pass']:raise ValueError('label fit failed: '+key+' '+str(m))
    return compose_fitted(s,l,178)
def truth(teacher):
    rr=[]
    for bits in product((0,1),repeat=4):p,a,b,c=bits;rr.append([str(v) for v in bits]+[str(int(p and (a or b and c))) if teacher else '&nbsp;'])
    return table(['p','a','b','c','S'],rr,'truth')
def kmap(teacher):
    gray=[(0,0),(0,1),(1,1),(1,0)];rr=[]
    for p,a in gray:rr.append(['<b>'+str(p)+str(a)+'</b>']+[str(int(p and (a or b and c))) if teacher else '&nbsp;' for b,c in gray])
    return table(['pa / bc','00','01','11','10'],rr,'kmap')
def kmap_solution():
    gray=[(0,0),(0,1),(1,1),(1,0)];b='';x0,y0,c=90,42,47
    b+=label(48,29,'pa / bc',13)
    for i,(p,a) in enumerate(gray):
        b+=label(x0-24,y0+c*i+29,f'{p}{a}',16)
        for j,(bb,cc) in enumerate(gray):
            if i==0:b+=label(x0+c*j+23,y0-13,f'{bb}{cc}',16)
            b+=rect(x0+c*j,y0+c*i,c,c)+label(x0+c*j+23,y0+c*i+30,str(int(p and (a or bb and cc))),18)
    b+='<rect x="93" y="139" width="182" height="41" rx="9" fill="none" stroke="#111" stroke-width="2.8"/>'
    b+='<rect x="188" y="141" width="39" height="86" rx="8" fill="none" stroke="#111" stroke-width="2.8" stroke-dasharray="6 4"/>'
    return '<div class="vector" style="width:75mm">'+svgroot(320,245,b)+'</div>'
def blank_logic():
    b='';
    for i,k in enumerate('pabc'):
        x=55+55*i;b+=label(x,21,k,20)+line(x,35,x,227,False,1.5)
    b+=line(860,118,973,118,False,1.5)+label(960,105,'S',20)
    return svgroot(1000,245,b)
def blank_contacts():
    b=label(36,28,'+',19)+label(955,28,'0 V',19)+line(36,40,36,180)+line(955,40,955,180)+line(955,118,875,118)+f'<circle cx="855" cy="118" r="20" stroke="#222" fill="white" stroke-width="2"/>'+line(841,104,869,132)+line(841,132,869,104)+line(835,118,800,118)+label(855,85,'S',18)
    return svgroot(1000,210,b)
def strip_xml(s):return re.sub(r'<\?xml[^>]*\?>','',s).strip()
def vector(svg,cls=''):return '<div class="vector '+cls+'">'+strip_xml(svg)+'</div>'

def main(out,existing_cad=False):
    out=Path(out);out.mkdir(parents=True,exist_ok=True);cad=out/'filling';cad.mkdir(exist_ok=True)
    if not existing_cad:generate(cad)
    iso=cad.joinpath('station-iso.svg').read_text();side=cad.joinpath('station-side.svg').read_text();model=json.loads(cad.joinpath('station.json').read_text());assert all(k in model['components'] for k in ['M1','M2','A','B','V','H','p','a','b','c'])
    measures={};ctx=composed(context(),measures,'A-0');ast=composed(functional(False),measures,'A0_student');ate=composed(functional(True),measures,'A0_teacher')
    logic,layout=build(LOGIC);lv=verify(logic,LOGIC,layout);assert lv['pass'],lv
    contacts,cmeta=draw_ladder(CONTACTS);cv=verify_ladder(contacts,CONTACTS);assert cv['pass'],cv
    for p,a,b,c in product((0,1),repeat=4):
        env=dict(p=p,a=a,b=b,c=c);target=int(p and (a or b and c));assert simulate(LOGIC,env)['S']==target;assert next(x['actual'] for x in cv['cases'] if x['bits']==env)==target
    assert sum(MARKS)==20 and sum(TIMES)==120
    assert (format(19,'05b'),format(19,'X'),''.join(format(int(d),'04b') for d in str(19)),format(19^(19>>1),'05b'))==('10011','13','00011001','11010')
    faults=[list(v) for v in product((0,1),repeat=4) if v[0] and v[2] and v[3]]
    (out/'logic.svg').write_text(logic);(out/'contacts.svg').write_text(contacts);(out/'logic_model.json').write_text(json.dumps(LOGIC,indent=2));(out/'logic_layout.json').write_text(json.dumps(layout,indent=2));(out/'contacts_model.json').write_text(json.dumps(CONTACTS));
    (out/'checks.json').write_text(json.dumps({'measurements':measures,'logic':lv,'contacts':cv,'independent_oracle_cases':16,'marks':MARKS,'time_minutes':TIMES,'fault_discriminators':faults},ensure_ascii=False,indent=2))
    p1='<div class="pair"><div><b>المدة: ساعتان</b></div><div class="left">20 / 20</div></div><h1>محطة آلية لتعبئة عبوات الحبوب وغلقها وفرزها</h1><div class="note">موضوع تجريبي مؤلف. العرض التقني في الوثائق 1 إلى 3، العمل المطلوب في الصفحة 4، ووثائق الإجابة الثلاث في الصفحات 5 إلى 7. سلّم وثائق الإجابة الثلاث، واستعمل ورقة إضافية للحساب عند الحاجة.</div>'+section('I ـ دفتر الشروط')+'<h3>هدف التأليه</h3><p>تعبئة عبوات فارغة سبق لصق الملصقات عليها بالحبوب، ثم تثبيت الأغطية وفحص العبوات وفرزها نحو مسار المراجعة أو الرفض.</p><h3>مبدأ التشغيل</h3><p>يقدّم الناقل الأول الذي يقوده المحرك '+T('M1')+' العبوات الفارغة إلى القادوس '+T('H')+'، فتفتح بوابة التعبئة '+T('V')+' لملء العبوة. يواصل الناقل الثاني الذي يقوده '+T('M2')+' نقل العبوات. يضع العامل الأغطية في موضعها، وتثبتها الرافعة '+T('A')+'، ثم تمر العبوة بمركز الفحص. يوجه الدافع '+T('B')+' العبوة إلى مجرى الرفض عندما يصدر أمر الرفض، وإلا تتابع إلى المراجعة اليدوية.</p><p>الحبوب والأغطية والعبوات مواد العمل الداخلة. لا ندرس تعاقب الأشغولات أو دارات القدرة والحماية، بل ندرس الوظائف والمنطق التوافقي المثالي.</p>'+section('II ـ التحليل الوظيفي الشامل')+ctx+'<div class="caption">الوثيقة 1 ـ النشاط '+T('A-0')+'؛ الطاقة '+T('W')+'، الضبط '+T('R')+'، أوامر التشغيل '+T('C')+'، تعليمات الاستغلال '+T('E')+'.</div><div class="note">المحطة التعليمية رسم توضيحي غير مقياسي. لا يُستخدم الموضوع لتنفيذ دارة أو آلة حقيقية.</div>'
    p2=section('III ـ المناولة الهيكلية')+vector(iso,'overview-svg')+'<p class="caption">الوثيقة 2 ـ منظور مجسم للمحطة. حركة العبوات من اليسار إلى اليمين؛ مجرى الرفض أمام الدافع '+T('B')+'. الرموز تشير إلى مكونات حقيقية في النموذج الهندسي التعليمي.</p>'+section('IV ـ الاختيارات التكنولوجية')+table(['الأشغولة','المنفذات','المنفذات المتصدرة','الملتقطات'],[['تقديم العبوات',T('M1')+' محرك',T('KM1')+' ملامس','—'],['التعبئة',T('V')+' بوابة كهرومغناطيسية',T('KV')+' مرحل','—'],['تثبيت الغطاء',T('A')+' رافعة ثنائية المفعول',T('dA')+' موزع 5/2','—'],['الفحص والفرز',T('M2')+' محرك؛ '+T('B')+' رافعة ثنائية المفعول',T('KM2')+'؛ '+T('dB')+' موزع 5/2',T('p, a, b, c')]],'thin')+'<p class="mini">المكونات المتصدرة ودارات القدرة غير ممثلة في المنظر الصناعي؛ يحدد الجدول وظائفها فقط. الرمز '+T('H')+' هو القادوس وليس مدخلا منطقيا.</p>'
    p3=section('V ـ الدراسة المنطقية والترميز')+vector(side,'side-svg')+'<p class="caption">الوثيقة 3 ـ منظر جانبي من النموذج الهندسي نفسه (للقراءة فقط، دون أبعاد تصنيع).</p>'+table(['الرمز','القيمة 1','القيمة 0'],[[T('p'),'وجود عبوة','لا توجد عبوة'],[T('a'),'كتلة أقل من الحد','كتلة غير ناقصة'],[T('b'),'خلل في تثبيت الغطاء','لا خلل'],[T('c'),'ملصق غير مقروء','ملصق مقروء']],'thin')+'<p><b>شرط الرفض:</b> يجب وجود عبوة. عندئذ تُرفض إذا كانت كتلتها ناقصة، أو إذا اجتمع خلل الغطاء مع عدم قابلية الملصق للقراءة. وفي الحالات الأخرى لا يصدر أمر الرفض '+T('S')+'. جميع التركيبات الست عشرة للمداخل ممكنة في النموذج المدرسي.</p><p><b>العداد:</b> أظهر عداد مستقل عدد العبوات المرفوضة '+T('19')+' بالعشري. لا ندرس دارة العد.</p><p><b>ملاحظة العطل:</b> في محاكاة الدالة، عند '+T('(p,a,b,c)=(1,1,0,0)')+' شوهد '+T('S=0')+'. ندرس فرضيتين فقط: الملتقط '+T('a')+' يرسل دائما 0، أو أن خرج الدارة مثبت على 0. سائر العناصر سليمة.</p><div class="note">ترتيب المداخل: '+T('p,a,b,c')+'، حيث '+T('p')+' الأعلى وزنا. ترتيب كارنو على المحورين '+T('00,01,11,10')+'.</div>'
    p4=section('الجزء الأول ـ التحليل الوظيفي والتكنولوجي (6 نقاط)')+q(1,'أكمل الوظائف الأربع ووسائل الإنجاز الرئيسة لكل وظيفة في النشاط '+T('A0')+' على وثيقة الإجابة 01. استعمل الوثيقتين 1 و2.',4)+q(2,'باستغلال الوثيقتين 2 و3، عيّن المنفذ المسؤول عن توجيه العبوة إلى مجرى الرفض، والعنصر الذي يقوده؛ ثم فسّر لماذا لا تكفي معرفة حالة محرك النقل لمعرفة وجود عبوة في مركز الفحص.',2)+section('الجزء الثاني ـ أنظمة التعداد (3 نقاط)')+q(3,'حوّل العدد العشري '+T('19')+' إلى الثنائي الطبيعي (5 بتات)، وGray (5 بتات)، وBCD، والسداسي عشر. وضح الطريقة.',3)+section('الجزء الثالث ـ المنطق التوافقي (9 نقاط)')+q(4,'أكمل جدول الحقيقة للمخرج '+T('S')+' في وثيقة الإجابة 02، انطلاقا من شرط التشغيل.',3)+q(5,'انقل القيم إلى جدول كارنو في وثيقة الإجابة 02، ثم أنجز التجميعات واستخرج عبارة مبسطة على شكل مجموع جداءات.',3)+q(6,'مثّل الدالة بمخطط منطقي من بوابات تختارها، ثم بمخطط كهربائي مثالي بالمسّاسات، حيث يمثل المصباح '+T('S')+' أمر الرفض. أظهر الوصلات بوضوح على وثيقة الإجابة 03.',3)+section('الجزء الرابع ـ التحقق والتشخيص (نقطتان)')+q(7,'علّل توافق الملاحظة في الوثيقة 3 مع الفرضيتين. اقترح حالة اختبار أخرى تفصل بينهما، واذكر المخرج المتوقع في كل فرضية على وثيقة الإجابة 03.',2)+'<div class="note">جميع الأسئلة إلزامية. تقبل الطرق المكافئة. أظهر خطوات الحساب والتجميع والتوصيلات. خصص وقتا لمراجعة إجاباتك.</div><p style="text-align:center;font-weight:bold">بالتوفيق</p>'
    ident='<div class="anshead">الاسم واللقب: ...................................................　 القسم: ............</div>'
    p5=ident+section('ج1 ـ التحليل التنازلي')+ast+'<p class="flowlegend">'+T('F0')+' عبوات فارغة؛ '+T('G')+' حبوب؛ '+T('L')+' أغطية؛ '+T('F1')+' عبوات مقدمة؛ '+T('F2')+' عبوات معبأة؛ '+T('F3')+' عبوات مغلقة؛ '+T('F4')+' عبوات مفحوصة ومفروزة.</p>'+section('ج2 ـ الاختيارات التكنولوجية')+table(['منفذ الفرز','العنصر القائد'],[['&nbsp;','&nbsp;']],'smalltable')+lines(1)+section('ج3 ـ التحويلات العددية')+table([T('BIN'),T('GRAY'),T('BCD'),T('HEX')],[['&nbsp;']*4],'smalltable')+lines(4)+section('مساحة إضافية للتعليل والحساب')+lines(3)
    p6=ident+section('ج4 ـ جدول الحقيقة')+truth(False)+section('ج5 ـ جدول كارنو والعبارة المبسطة')+kmap(False)+lines(3)
    p7=ident+section('ج6 ـ المخطط المنطقي')+'<div class="answer-diagram">'+blank_logic()+'</div>'+section('ج6 ـ المخطط الكهربائي بالمسّاسات')+'<div class="answer-diagram">'+blank_contacts()+'</div>'+section('ج7 ـ تشخيص العطل وحالة الاختبار الفاصلة')+lines(6)
    k1='<h1>التصحيح النموذجي وسلم التنقيط</h1><div class="note">العلامة 20 نقطة. تقبل التمثيلات والطرق المكافئة. إذا أخطأ التلميذ في قيمة وسيطة، تقيّم الطريقة اللاحقة بصورة مستقلة عند الاقتضاء، دون منح نقطة المطابقة التقنية لنتيجة خاطئة.</div>'+section('ج1 ـ التحليل التنازلي (4 ن)')+ate+'<p class="mini">0.5 ن لكل وظيفة صحيحة + 0.5 ن لوسيلة الإنجاز المناسبة؛ في الوظيفة الرابعة: 0.25 ن للمحرك و0.25 ن للدافع (أو وصفهما الوظيفي المطابق).</p>'+section('ج2 ـ الاختيارات التكنولوجية (2 ن)')+'<p>المنفذ '+T('B')+' (0.5 ن)، يقوده الموزع '+T('dB')+' (0.5 ن). دوران المحرك يدل على النقل ولا يثبت وجود عبوة في مركز الفحص؛ الملتقط '+T('p')+' هو الذي يقدم معلومة الحضور (1 ن).</p>'+section('ج3 ـ التحويلات العددية (3 ن)')+table(['النظام','الطريقة المختصرة','الناتج'],[['ثنائي',T('19=16+2+1'),T('10011')],['Gray',T('10011 XOR 01001'),T('11010')],['BCD','ترميز 1 ثم 9 على أربع بتات لكل رقم',T('0001 1001')],['سداسي عشر',T('19=1×16+3'),T('13')]])+'<p>0.25 ن للطريقة و0.5 ن للنتيجة لكل تحويل؛ تقبل الطرق المكافئة.</p>'
    k2=section('ج4 ـ جدول الحقيقة (3 ن)')+truth(True)+'<p class="mini">يُحتسب عدد قيم الخرج الصحيحة مضروبا في '+T('3/16')+'، ثم يطبق التقريب وفق سلم المؤسسة.</p>'+section('ج5 ـ جدول كارنو والتبسيط (3 ن)')+kmap_solution()+'<p>التجميع الأول: الصف '+T('pa=11')+' بأكمله (أربع خانات). التجميع الثاني: خانتا العمود '+T('bc=11')+' في الصفين '+T('11,10')+'؛ يجوز التداخل.</p><p class="left" style="font-size:14pt;font-weight:bold">S = pa + pbc = p(a + bc)</p><p>1 ن للقيم، 1 ن للتجميعات، 1 ن للعبارة المكافئة المبسطة.</p>'
    k3=section('ج6 ـ المخططان المنطقي والكهربائي (3 ن)')+vector(logic)+'<p class="caption">بوابات منطقية: خطوط متعامدة؛ النقطة السوداء اتصال، والتقاطع دون نقطة غير متصل.</p><p class="mini">1.5 ن: 0.5 ن لجداء '+T('bc')+'، 0.5 ن للجمع مع '+T('a')+'، 0.5 ن لشرط '+T('p')+' والمخرج الصحيح.</p>'+vector(contacts)+'<p class="mini">1.5 ن: 0.5 ن للمسّاس '+T('p')+' المشترك، 0.5 ن للفرع '+T('a')+' المتوازي مع الفرع التسلسلي '+T('bc')+'، 0.5 ن لغلق الدارة بالمصباح. تقبل الدارات المثالية المكافئة.</p>'+section('ج7 ـ تشخيص العطل (2 ن)')+'<p>الملاحظة تتوافق مع الفرضية الأولى لأن تثبيت '+T('a=0')+' يعطي '+T('(1,0,0,0)')+' في الدارة، ومع الثانية لأن '+T('S')+' ثابت على 0 (0.5 ن لكل تفسير).</p><p>مثال حالة فاصلة: '+T('(1,0,1,1)')+' أو '+T('(1,1,1,1)')+'. في الفرضية الأولى يكون '+T('S=1')+' لاجتماع العيبين، وفي الثانية '+T('S=0')+' (0.5 ن للحالة، 0.5 ن للتنبؤين).</p>'+table(['التحليل','التعداد','المنطق','التشخيص','المجموع'],[['6','3','9','2','20']])+'<p class="mini">التشخيص منطقي افتراضي، لا اختبار مادي لدارة صناعية.</p>'
    stu=[p1,p2,p3,p4,p5,p6,p7];key=[k1,k2,k3]
    sttitles=['اختبار الفصل الأول في مادة التكنولوجيا','العرض التقني ـ الوثيقة 2','العرض التقني ـ الوثيقة 3','العمل المطلوب','وثيقة الإجابة 01 ـ تملأ وتسلّم','وثيقة الإجابة 02 ـ تملأ وتسلّم','وثيقة الإجابة 03 ـ تملأ وتسلّم'];ktitles=['التصحيح النموذجي ـ 01','التصحيح النموذجي ـ 02','التصحيح النموذجي ـ 03']
    (out/'exam.html').write_text(doc([sheet(x,i+1,7,'student',sttitles[i]) for i,x in enumerate(stu)]),encoding='utf-8');(out/'correction.html').write_text(doc([sheet(x,i+1,3,'teacher',ktitles[i]) for i,x in enumerate(key)]),encoding='utf-8')
    from bs4 import BeautifulSoup
    ss=(out/'exam.html').read_text();dom=BeautifulSoup(ss,'html.parser');visible=dom.get_text(' ',strip=True)
    assert 'S = pa' not in visible and '11010' not in visible and not dom.select('[data-audience="teacher"], [id="c0-0-0-bar"]')
    assert all(not r.find_all('td')[-1].get_text(strip=True) for r in dom.select('.truth tr')[1:])
    assert all(not c.get_text(strip=True) for r in dom.select('.kmap tr')[1:] for c in r.find_all('td')[1:])
    bindings={n:render_pdf(out/(n+'.html'),out/(n+'.pdf')) for n in ['exam','correction']};(out/'bindings.json').write_text(json.dumps(bindings,indent=2));return measures
if __name__=='__main__':
    import argparse;p=argparse.ArgumentParser();p.add_argument('out',type=Path);p.add_argument('--existing-cad',action='store_true');a=p.parse_args();main(a.out,a.existing_cad)
