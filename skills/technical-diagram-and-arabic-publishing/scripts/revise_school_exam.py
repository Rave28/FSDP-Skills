"""Selective R08 educational demo revision. Trusted locally authored inputs only.
Does not change system function, marks, or unrelated questions. No solution in
student source. Export then inspect at actual A4 size.
"""
import argparse,json,re
from pathlib import Path
from exam_demo import LOGIC,CONTACTS
from exam_symbols import compact_demo,verify_american,blade_switches,verify_switches
from shaded_structure import check_shaded,draw_sheet
from publishing import render_pdf,sha

def once(s,old,new):
 if s.count(old)!=1:raise ValueError('source anchor missing or ambiguous: '+old[:60])
 return s.replace(old,new,1)
def isolate_supply_label(s):
 # SVG text inherits the HTML document RTL direction unless explicitly isolated.
 old='<text x="955" y="28" text-anchor="middle" font-family="DejaVu Sans" font-size="19" fill="#111">0 V</text>'
 return once(s,old,old.replace('<text ','<text direction="ltr" unicode-bidi="embed" ',1))
def replace_svg(s,pattern,new):
 hits=list(re.finditer(pattern,s,flags=re.S))
 if len(hits)!=1:raise ValueError('expected a single revision-bound SVG target')
 m=hits[0];return s[:m.start()]+new+s[m.end():]
def sections(s):return re.findall(r'<section class="sheet".*?</section>',s,re.S)
def main(student,teacher,out,model_path,existing_scene=False):
 student=Path(student);teacher=Path(teacher);out=Path(out);out.mkdir(parents=True,exist_ok=True);model=json.loads(Path(model_path).read_text())
 if not existing_scene:draw_sheet(model,out)
 fig=(out/'structural.svg').read_text();check=check_shaded(fig,model,(out/'machine-cad.png').read_bytes());assert check['pass'],check
 logic,layout=compact_demo(LOGIC);switches=blade_switches(CONTACTS);lv=verify_american(logic,LOGIC,layout);sv=verify_switches(switches,CONTACTS);assert lv['pass'] and sv['pass']
 for t in sv['cases']:
  d=t['bits'];assert t['actual']==int(d['p'] and (d['a'] or d['b'] and d['c']))
 s0=student.read_text();t0=teacher.read_text();assert len(sections(s0))==7 and len(sections(t0))==3
 s=replace_svg(s0,r'<div class="vector overview-svg">\s*<svg.*?</svg></div>','<div class="vector overview-svg">'+fig+'</div>')
 # Qualify the physical illustration rather than imply new hardware or assessed control signals.
 old='الأشكال تقريبية؛ لا تعيّن تقنية ملتقط أو مرجعا تجاريا. واجهة القمطرة مقترحة للعرض ولا تضيف شرط تشغيل إلى الدراسة.'
 if old in s:s=once(s,old,'الأشكال توضيحية غير مقياسية؛ قمطرة التحكم مقترحة للعرض، ولا تضيف شرط تشغيل إلى الدراسة.')
 else:raise ValueError('use the admitted V2.1 student source')
 s=once(s,'بوابات تختارها، ثم بمخطط كهربائي مثالي بالمسّاسات','بوابات بالنظام الأمريكي، ثم بمخطط كهربائي مثالي بالقاطعات')
 s=once(s,'ج6 ـ المخطط المنطقي</h2>','ج6 ـ المخطط المنطقي بالنظام الأمريكي</h2>')
 s=once(s,'ج6 ـ المخطط الكهربائي بالمسّاسات','ج6 ـ المخطط الكهربائي بالقاطعات')
 s=isolate_supply_label(s)
 s=once(s,'.overview-svg svg{max-height:125mm}', '.overview-svg svg{max-height:144mm}')
 t=replace_svg(t0,r'<div class="vector "><svg[^>]*aria-label="Combinational logic schematic".*?</svg></div>','<div class="vector">'+logic+'</div>')
 t=replace_svg(t,r'<div class="vector "><svg[^>]*aria-label="Ideal contact circuit".*?</svg></div>','<div class="vector">'+switches+'</div>')
 t=once(t,'بوابات منطقية: خطوط متعامدة','بوابات بالنظام الأمريكي: خطوط متعامدة');t=once(t,'للمسّاس','للقاطع')
 assert len(sections(s))==7 and len(sections(t))==3
 assert all(a==b for i,(a,b) in enumerate(zip(sections(s0),sections(s)),1) if i not in (2,4,7))
 assert sections(t0)[:2]==sections(t)[:2]
 from bs4 import BeautifulSoup
 dom=BeautifulSoup(s,'html.parser');assert all(not r.find_all('td')[-1].get_text(strip=True) for r in dom.select('.truth tr')[1:]);assert all(not c.get_text(strip=True) for r in dom.select('.kmap tr')[1:] for c in r.find_all('td')[1:]);assert 'S = pa' not in dom.get_text(' ',strip=True) and '11010' not in dom.get_text(' ',strip=True)
 for name,body in [('exam',s),('correction',t)]:
  (out/(name+'.html')).write_text(body,encoding='utf-8');render_pdf(out/(name+'.html'),out/(name+'-rerendered.pdf'))
 # Standalone page, landscape A4; composed SVG contains embedded CAD raster.
 page='<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><style>@page{size:A4 landscape;margin:7mm}html,body{margin:0;padding:0}svg{display:block;width:100%;height:192mm;margin:0 auto}</style></head><body>'+fig+'</body></html>'
 (out/'structural-a4.html').write_text(page,encoding='utf-8');render_pdf(out/'structural-a4.html',out/'structural-a4.pdf')
 (out/'logic-american.svg').write_text(logic);(out/'switches.svg').write_text(switches)
 (out/'checks.json').write_text(json.dumps({'logic':lv,'switches':sv,'structural':check,'changed_student_pages':[2,4,7],'changed_teacher_pages':[3],'original_student_html_sha256':sha(student),'original_teacher_html_sha256':sha(teacher)},indent=2,ensure_ascii=False))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('student',type=Path);p.add_argument('teacher',type=Path);p.add_argument('out',type=Path);p.add_argument('--model',type=Path,default=Path(__file__).resolve().parents[1]/'assets/r08-filling-model.json');p.add_argument('--existing-scene',action='store_true');a=p.parse_args();main(a.student,a.teacher,a.out,a.model,a.existing_scene)
