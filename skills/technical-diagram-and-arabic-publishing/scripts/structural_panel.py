"""Illustrated educational view for the existing R08 filling station.
Distinct silhouettes and operator panel, not a CAD projection, electrical schematic,
or hardware selection. No inferred wiring, safety certification or changed logic.
"""
from pathlib import Path
import html,json,sys,xml.etree.ElementTree as ET
REQUIRED=('H','V','M1','M2','A','B','p','a','b','c')
PANEL_IDS=('start','stop','presence','reject','counter')
W,H=1120,820
INK='#25313a'; STEEL='#a0aab1'; LIGHT='#dfe4e6'; DARK='#697780'; BLUE='#528aa7'; BLUE2='#b8dce6'; GREEN='#4f8d82'; AMBER='#d9b366'
def esc(v): return html.escape(str(v),quote=True)
def group(s,**attrs):return '<g '+ ' '.join(f'{k.replace("_","-")}="{esc(v)}"' for k,v in attrs.items())+'>'+s+'</g>'
def rect(x,y,w,h,f='white',r=0,stroke=INK,sw=1.8):return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{f}" stroke="{stroke}" stroke-width="{sw}"/>'
def line(x,y,X,Y,stroke=INK,sw=2,dash=''):return f'<line x1="{x}" y1="{y}" x2="{X}" y2="{Y}" stroke="{stroke}" stroke-width="{sw}"'+(f' stroke-dasharray="{dash}"' if dash else '')+'/>'
def poly(pts,f='none',stroke=INK,sw=1.8):return '<polygon points="'+' '.join(f'{x},{y}' for x,y in pts)+f'" fill="{f}" stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round"/>'
def ellipse(x,y,rx,ry,f,sw=1.8):return f'<ellipse cx="{x}" cy="{y}" rx="{rx}" ry="{ry}" fill="{f}" stroke="{INK}" stroke-width="{sw}"/>'
def circle(x,y,r,f,sw=1.8):return ellipse(x,y,r,r,f,sw)
def path(d,f='none',stroke=INK,sw=2):return f'<path d="{d}" fill="{f}" stroke="{stroke}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"/>'
def txt(x,y,t,n=21,ar=False,bold=False,anchor='middle',color=INK):
 return f'<text x="{x}" y="{y}" font-family="'+('Noto Naskh Arabic' if ar else 'DejaVu Sans')+f'" font-size="{n}" fill="{color}" font-weight="{700 if bold else 400}" text-anchor="{anchor}"'+(' direction="rtl" unicode-bidi="embed"' if ar else '')+'>'+esc(t)+'</text>'
def box3(x,y,w,h,d=18,f=STEEL,top=LIGHT,side=DARK):
 return poly([(x,y),(x+d,y-d*.58),(x+w+d,y-d*.58),(x+w,y)],top)+poly([(x+w,y),(x+w+d,y-d*.58),(x+w+d,y+h-d*.58),(x+w,y+h)],side)+rect(x,y,w,h,f)
def tag(x,y,t,ax=None,ay=None):
 # Latin identifiers stay upright. Anchors are not signal wires.
 width=max(31,len(t)*15+12);s=''
 if ax is not None:s+=line(x,y+12,ax,ay,INK,1.4)+circle(ax,ay,2.6,INK,0)
 return s+rect(x-width/2,y-17,width,29,'white',4,INK,1.2)+txt(x,y+4,t,20,bold=True)
def arrow(x,y,X,Y,c=GREEN):
 import math
 a=math.atan2(Y-y,X-x);l=13;b=6
 return line(x,y,X,Y,c,3)+poly([(X,Y),(X-l*math.cos(a)+b*math.sin(a),Y-l*math.sin(a)-b*math.cos(a)),(X-l*math.cos(a)-b*math.sin(a),Y-l*math.sin(a)+b*math.cos(a))],c,c,1)
def conveyor(x,y,w):
 # Perspective plate with rollers, underframe, and legs.
 s=poly([(x,y),(x+30,y-25),(x+w+30,y-25),(x+w,y)],'#bac5ca')
 for j in range(0,w-8,14):s+=line(x+j+6,y-2,x+j+36,y-24,'#86959e',.9)
 s+=box3(x,y,w,20,12,'#8e9ca4','#d4dadc','#64747e')
 for X in (x+22,x+w-33):
  s+=box3(X,y+20,15,72,9,'#99a6ad','#dfe4e6','#6a7982')+box3(X-8,y+92,31,5,10,'#b8c0c5','#e2e7e9','#81919a')
 s+=rect(x+22,y+61,w-55,8,'#93a1a9',1,INK,1.4)
 return s

def jar(x,y,filled=False,capped=False):
 # y is bottom, distinguish material and cap with outline and texture.
 s=ellipse(x,y+2,25,7,'#919da1',1)
 s+=path(f'M{x-20} {y-51} L{x-20} {y-7} Q{x} {y+6} {x+20} {y-7} L{x+20} {y-51} Z',BLUE2)
 if filled:
  s+=path(f'M{x-17} {y-36} L{x-17} {y-8} Q{x} {y+1} {x+17} {y-8} L{x+17} {y-36} Z',AMBER,INK,1)
  for i in range(4):s+=line(x-13,y-29+6*i,x+13,y-29+6*i,'#aa854b',.7)
 s+=ellipse(x,y-51,20,7,'#e9f5f7' if not filled else AMBER)
 s+=rect(x-19,y-33,38,18,'#eef2f0',2,INK,.8)+line(x-9,y-29,x+9,y-29,'#80919a',1)+line(x-9,y-25,x+6,y-25,'#80919a',1)
 if capped:s+=rect(x-22,y-59,44,10,'#d3b55c',2)+ellipse(x,y-59,22,6,'#e6ca78')
 return s

def motor(x,y):
 # horizontal shaft and cooling fins; x,y at front axis.
 s=box3(x-36,y+25,63,6,10,STEEL,LIGHT,DARK)
 s+=path(f'M{x} {y-27} L{x+39} {y-45} Q{x+62} {y-24} {x+39} {y+9} L{x} {y+27} Z',DARK)
 for k in range(1,6):
  X=x+k*6;s+=path(f'M{X} {y-27-k*2.5} Q{X+26} {y-10-k*2.5} {X} {y+27-k*2.5}', 'none', '#c2cbd0',2.3)
 s+=ellipse(x,y,24,28,'#aebbc2')+ellipse(x,y,15,18,'#7f919b')+ellipse(x,y,7,9,'#b8c4ca')
 s+=path(f'M{x-9} {y-6} L{x-29} {y+3} L{x-29} {y+16} L{x-9} {y+7} Z','#c6d0d5')+ellipse(x-29,y+9,6,7,'#dae0e2')
 s+=box3(x+9,y-44,22,11,7,'#899ba5','#b8c5cc','#647681')
 return s

def cylinder(x,y,vertical=True):
 # x,y: upper body origin (or right-end origin when horizontal), uniform geometry.
 s=box3(-19,-5,38,8,7,'#728995','#d6e2e5','#546b76')+rect(-16,3,32,53,'#8ea9b5',2)+ellipse(0,4,16,5,'#d9e5ea')
 for xx in (-10,10):s+=line(xx,10,xx,49,'#c8d8df',2)
 s+=rect(-19,53,38,8,'#647d88',2)+rect(-5,61,10,36,'#dce5e8',2)+ellipse(0,97,5,3,'#aab9c0')
 s+=box3(-15,97,30,7,7,'#99acb5','#e2e8e9','#647a85')
 s+=rect(-24,14,7,9,'#3d6579',1)+rect(-24,42,7,9,'#3d6579',1)
 return group(s,transform=f'translate({x} {y})'+('' if vertical else ' rotate(50)'))
def sensor(x,y,kind):
 # Generic sensing bodies; no inference of a manufacturer's sensing technology.
 if kind=='a':return box3(x-31,y-8,62,7,13,'#91a0a7','#dce3e5','#687b84')+box3(x-13,y+2,26,17,7,BLUE,BLUE2,'#315e72')+line(x+13,y+17,x+35,y+25,'#365767',2)
 s=box3(x-3,y+12,6,31,4,'#98a4a9','#d9e2e5','#687a84')+box3(x-11,y-10,24,19,8,BLUE,BLUE2,'#356779')
 s+=ellipse(x+4,y,5,6,'#e6f1f1',1)+circle(x-5,y-4,2,'#e6cf74',.6)+path(f'M{x+10} {y+6} Q{x+24} {y+12} {x+19} {y+27}',stroke='#48606a',sw=1.5)
 return s

def panel(x=760,y=21):
 # Newly proposed operator face. C and p,S/counter from R08; controls not wired.
 s=box3(x,y,319,174,11,'#edf0f0','#e1e6e8','#a3afb4')
 s+=rect(x+7,y+7,305,160,'#fafbfa',6,'#385e70',2.2)+txt(x+159,y+31,'قمطرة التحكم',26,True,True)
 for i,(id,label,color) in enumerate((('start','تشغيل','#7ea995'),('stop','إيقاف','#bd7771'))):
  cx=x+42+i*82;cy=y+67;g=ellipse(cx,cy,15,15,'#a9b5b9')+circle(cx,cy,11,color)+txt(cx,y+101,label,19,True);s+=group(g,data_panel_control=id)
 for i,(id,code) in enumerate((('presence','p'),('reject','S'))):
  cx=x+207+i*68;cy=y+67;g=circle(cx,cy,11,'#dce4e5')+circle(cx,cy,7,'#f5f8f8',1)+txt(cx,y+98,code,19,bold=True);s+=group(g,data_panel_control=id)
 s+=txt(x+207,y+112,'حضور',15,True)+txt(x+275,y+112,'أمر رفض',15,True)
 s+=group(rect(x+23,y+117,90,35,'#283c46',3)+txt(x+68,y+141,'--',23,color='#eaf3ed')+txt(x+214,y+143,'عداد مستقل',20,True),data_panel_control='counter')
 s+=txt(x+159,y+199,'واجهة توضيحية دون توصيلات',19,True)
 return group(s,id='panel',data_status='illustrative-not-wiring')
def preactuator(x,y,kind,ids,label):
 # Discrete symbolic appearance, not pinout nor wiring. Label codes are source table data.
 s=''
 if kind=='contactor':
  s=box3(x-35,y-43,70,64,15,'#9cabb4','#dce5e7','#5d7481')
  for i in range(3):
   xx=x-22+i*22;s+=rect(xx-6,y-38,12,12,'#576a73',1)+circle(xx,y-32,3,'#d8dfdf',.8)+rect(xx-6,y+3,12,11,'#657983',1)+circle(xx,y+8,3,'#d8dfdf',.8)
  s+=rect(x-23,y-20,46,15,'#e6eeee',2)+rect(x-11,y-2,22,7,'#495f6a',1)
 elif kind=='relay':
  s=box3(x-27,y-39,54,60,14,'#b7ccd5','#e7eef0','#6f8d9b')+rect(x-18,y-25,36,25,'#d6e3e7',2)+path(f'M{x-11} {y-7} v-10 h22 v10','none','#708a98',2)
  for i in range(4):s+=rect(x-21+i*12,y+21,5,12,'#82949e',1)
 else:
  s=box3(x-45,y-19,90,36,15,'#a4b3b9','#dce4e5','#667c86')+box3(x-65,y-12,20,23,10,BLUE,BLUE2,'#365f73')+box3(x+45,y-12,20,23,10,BLUE,BLUE2,'#365f73')
  for xx in (-26,0,26):s+=ellipse(x+xx,y-24,7,4,'#566d78',1)
  s+=ellipse(x-13,y+17,6,3,'#627781',1)+ellipse(x+14,y+17,6,3,'#627781',1)
 s+=txt(x,y+55,ids,21,bold=True)+txt(x,y+80,label,21,True)
 return s

def admit(m):
 if m.get('family')!='filling' or not set(REQUIRED)<=set(m.get('components',{})) or any(m['components'][k].get('valid') is not True for k in REQUIRED):raise ValueError('requires admitted R08 filling family and all studied CAD components')
def draw_filling(model):
 admit(model);b=rect(0,0,W,H,'white',0,'none',0)
 # Heading and panel: on the same structural figure, not in a separate annex.
 b+=txt(350,35,'هيكلة المحطة الآلية',31,True,True)+txt(350,64,'تعبئة عبوات الحبوب وغلقها وفرزها',23,True)
 b+=panel()
 # Four production zones. No geometry scale or external device reference is asserted.
 b+=conveyor(55,475,421)+conveyor(492,475,530)
 # Back frame and hopper. A real visible throat, open top and gate.
 b+=box3(244,319,15,134,11,STEEL,LIGHT,DARK)+box3(376,319,15,134,11,STEEL,LIGHT,DARK)+box3(238,315,153,10,14,STEEL,LIGHT,DARK)
 hopper=poly([(240,125),(273,103),(407,103),(374,125)],'#74878f')+poly([(250,128),(277,111),(396,111),(365,128)],'#b79a63')
 hopper+=poly([(240,125),(374,125),(343,202),(286,202)],'#aab6bd')+poly([(374,125),(407,103),(376,181),(343,202)],'#778d98')+line(246,134,369,134,'#dce5e8',2)
 for i in range(8):hopper+=ellipse(276+i*14,119,3,2,'#d4b478',.5)
 hopper+=tag(227,118,'H',254,141);b+=group(hopper,data_component='H',transform='translate(0 80)')
 gate=box3(285,202,58,17,14,'#889ba5','#d9e4e8','#5a7381')+box3(344,202,29,17,9,BLUE,BLUE2,'#375e71')+rect(302,219,25,38,'#9caeb8',2)+ellipse(314,257,12,4,'#647f8d')+tag(370,244,'V',352,214)
 for i in range(5):gate+=ellipse(314,268+i*11,3,4,AMBER,1)
 b+=group(gate,data_component='V',transform='translate(0 80)')
 # Main capping mechanism and inspection gantry.
 for x in (525,680):
  b+=box3(x-46,263,12,187,9,STEEL,LIGHT,DARK)+box3(x+42,263,12,187,9,STEEL,LIGHT,DARK)+box3(x-49,250,105,13,14,STEEL,LIGHT,DARK)
 b+=group(cylinder(525,270)+tag(578,294,'A',539,302),data_component='A')
 # Workpiece stages all on the conveyor: illustrated, not a claim of simultaneous timing.
 for x,filled,capped in [(132,False,False),(314,True,False),(525,True,False),(680,True,True),(872,True,True),(980,True,True)]:b+=jar(x,459,filled,capped)
 # Lid in the capping area, shown before the pressing stroke.
 b+=rect(503,381,44,8,'#d3b55c',2)+ellipse(525,381,22,5,'#e6ca78')
 # Weight platform under the object, generic sensor; others visibly distinct.
 b+=group(sensor(680,468,'a')+tag(693,525,'a',681,482),data_component='a')
 b+=group(sensor(610,407,'p')+tag(579,382,'p',613,404),data_component='p')
 b+=group(box3(675,263,8,76,6,STEEL,LIGHT,DARK)+box3(663,335,34,21,9,BLUE,BLUE2,'#315e72')+ellipse(680,356,8,4,'#e6f1f1',1)+tag(729,326,'b',695,345),data_component='b')
 b+=group(box3(744,423,6,28,4,STEEL,LIGHT,DARK)+box3(731,399,32,22,8,BLUE,BLUE2,'#315e72')+rect(733,404,9,12,'#d9edef',1)+tag(788,391,'c',753,408),data_component='c')
 # Actuator pushes toward the near side; chute in front. The straight path is review.
 b+=box3(926,374,24,75,11,STEEL,LIGHT,DARK)+group(cylinder(949,365,False)+tag(1000,341,'B',937,382),data_component='B')
 b+=poly([(833,460),(891,460),(914,538),(853,552)],'#b9c7cc')+poly([(833,460),(842,473),(863,548),(853,552)],'#738a95')+poly([(891,460),(899,455),(922,535),(914,538)],'#7c909b')
 b+=arrow(874,482,890,536,'#536873')+txt(890,579,'مجرى الرفض',23,True,True)
 b+=group(motor(458,508)+tag(415,570,'M1',453,514),data_component='M1')
 b+=group(motor(1000,508)+tag(1054,548,'M2',1004,514),data_component='M2')
 # Process flow is distinct from leaders. Stage headings explain what the reader sees.
 b+=arrow(62,607,1023,607)+txt(120,594,'عبوات فارغة',22,True)+txt(314,594,'التعبئة',22,True)+txt(532,594,'تثبيت الغطاء',22,True)+txt(690,594,'الفحص',22,True)+txt(1017,594,'المراجعة',22,True)
 # Form of preactuators, identified as a key; not an implied cabinet location.
 b+=line(30,628,1090,628,'#88969d',1.4)+txt(560,656,'أشكال المنفذات المتصدرة ـ دون توصيلات',24,True,True)
 b+=group(preactuator(245,711,'contactor','KM1 / KM2','ملامسان'),data_detail='KM1 KM2')
 b+=group(preactuator(545,711,'relay','KV','مرحل'),data_detail='KV')
 b+=group(preactuator(858,711,'valve','dA / dB','موزعان هوائيان'),data_detail='dA dB')
 # bottom labels end at y=791, within viewbox.
 return f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Educational structural view of R08 grain filling station">{b}</svg>'

def check_figure(svg,model):
 """Structural presence check; not vision, topology, or shape recognition proof."""
 admit(model);r=ET.fromstring(svg);ids=[e.get('data-component') for e in r if e.get('data-component')];p=[e for e in r if e.get('id')=='panel'];parts=[e for e in r if e.get('data-detail')];missing=sorted(set(REQUIRED)-set(ids));controls=[e.get('data-panel-control') for e in p[0].iter() if e.get('data-panel-control')] if len(p)==1 else []
 errors=[]
 if missing or len(ids)!=len(set(ids)):errors.append('missing or duplicate studied components: '+str(missing))
 for e in r:
  if e.get('data-component') and not any(c.tag.rsplit('}',1)[-1] in ('path','rect','polygon','ellipse') for c in e.iter()):errors.append('empty component '+e.get('data-component'))
 if len(p)!=1 or p[0].get('data-status')!='illustrative-not-wiring' or set(controls)!=set(PANEL_IDS):errors.append('panel missing, empty or unqualified')
 if {e.get('data-detail') for e in parts}!={'KM1 KM2','KV','dA dB'}:errors.append('preactuator key incomplete')
 return {'pass':not errors,'errors':errors,'studied_components':ids,'panel_controls':controls,'scope':'presence/identity only; inspect actual shapes, labels and final print'}

def main(model_path,out):
 from publishing import outline_svg
 model=json.loads(Path(model_path).read_text());out=Path(out);out.mkdir(parents=True,exist_ok=True);s=draw_filling(model);checks=check_figure(s,model);assert checks['pass'],checks
 src=out/'structural-editable.svg';src.write_text(s,encoding='utf-8');proof=outline_svg(src,out/'structural-print.svg');checks['source_export']=proof
 (out/'structural-checks.json').write_text(json.dumps(checks,ensure_ascii=False,indent=2));return checks
if __name__=='__main__':main(sys.argv[1],sys.argv[2])
