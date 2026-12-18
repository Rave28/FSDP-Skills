"""American distinctive gate shapes and lever-switch circuits for school exams.
Strict adapter for the existing flat canonical SVG verifier; not a general parser.
"""
import xml.etree.ElementTree as E
from logic_engine import SVG,el,text,KINDS,checked,build,verify,LogicError
from contact_ladder import draw_ladder,verify_ladder

def signature(e):return (e.tag,tuple(sorted(e.attrib.items())),e.text)
def tostring(r):return E.tostring(r,encoding='unicode')
def gate_parts(k,x,y,w,h,kind,n):
 r=E.Element('parts');mid=y+h//2;right=x+w;bottom=y+h
 if kind in ('AND','NAND'):
  d=f'M{x} {y} H{x+w*.48} A{w*.52} {mid-y} 0 0 1 {right} {mid} A{w*.52} {bottom-mid} 0 0 1 {x+w*.48} {bottom} H{x} Z'
 elif kind=='NOT': d=f'M{x} {y} L{right} {mid} L{x} {bottom} Z'
 else:
  # OR: concave input side and convex output sides. XOR adds a second input curve.
  left=x+(w*.12 if kind=='XOR' else 0);depth=w*.36
  d=f'M{left} {y} Q{x+w*.68} {y-h*.04} {right} {mid} Q{x+w*.68} {bottom+h*.04} {left} {bottom} Q{left+depth} {y+h/2} {left} {y} Z'
 el(r,'path',id=k+'-body',d=d,fill='#fff',stroke='#111',stroke_width=2,stroke_linejoin='round')
 if kind=='XOR':el(r,'path',id=k+'-extra-curve',d=f'M{x} {y} Q{x+w*.36} {y+h/2} {x} {bottom}',fill='none',stroke='#111',stroke_width=2)
 if kind in ('OR','NOR','XOR'):
  for i in range(n):
   py=y+round(h*(i+1)/(n+1));t=(py-y)/h;end=x+2*t*(1-t)*w*.36
   el(r,'line',id=k+'-lead'+str(i),x1=x,y1=py,x2=end,y2=py,stroke='#111',stroke_width=2)
 return list(r)
def convert(s,m,l):
 if not verify(s,m,l)['pass']:raise LogicError('base wiring not verified')
 r=E.fromstring(s);lookup={g['id']:g for g in m['gates']};children=list(r)
 for e in children:
  i=e.get('id','');k=i.removesuffix('-body')
  if i.endswith('-body') and k in lookup:
   j=list(r).index(e);r.remove(e);x,y,w,h,kind=l['bodies'][k]
   for t,p in enumerate(gate_parts(k,x,y,w,h,kind,len(lookup[k]['inputs']))):r.insert(j+t,p)
  elif i.endswith('-symbol') and i.removesuffix('-symbol') in lookup:r.remove(e)
 return tostring(r)
def verify_american(svg,m,l):
 try:
  checked(m);r=E.fromstring(svg);expected={};gateids={g['id'] for g in m['gates']}
  for g in m['gates']:
   k=g['id'];x,y,w,h,kind=l['bodies'][k]
   for e in gate_parts(k,x,y,w,h,kind,len(g['inputs'])):expected[e.get('id')]=signature(e)
  seen=set()
  for e in list(r):
   i=e.get('id')
   if i not in expected:continue
   if i in seen or signature(e)!=expected[i] or list(e):raise LogicError('incorrect American gate geometry: '+i)
   seen.add(i);j=list(r).index(e);r.remove(e)
   if i.endswith('-body'):
    k=i.removesuffix('-body');x,y,w,h,kind=l['bodies'][k];tmp=E.Element('tmp');el(tmp,'rect',id=i,x=x,y=y,width=w,height=h,fill='#fff',stroke='#111',stroke_width=2);text(tmp,k+'-symbol',x+w//2,y+h//2+7,KINDS[kind][0],24)
    for n,p in enumerate(tmp):r.insert(j+n,p)
  if seen!=set(expected):raise LogicError('missing distinctive symbol geometry')
  result=verify(tostring(r),m,l);result['symbol_family']='American distinctive shapes';return result
 except (ValueError,KeyError,TypeError,E.ParseError,AttributeError) as ex:return {'pass':False,'errors':[str(ex)]}
def american(m):
 s,l=build(m);s=convert(s,m,l);v=verify_american(s,m,l)
 if not v['pass']:raise LogicError(str(v))
 return s,l

def compact_demo(m):
 # The particular R08 function, not a generic router. The verifier checks real wire partition.
 if m!={'inputs':['p','a','b','c'],'gates':[{'id':'t','kind':'AND','inputs':['b','c']},{'id':'u','kind':'OR','inputs':['a','t']},{'id':'S','kind':'AND','inputs':['p','u']}],'outputs':['S']}:raise LogicError('compact fixture only for R08')
 bodies={'t':[170,134,84,90,'AND'],'u':[360,84,84,66,'OR'],'S':[550,35,84,66,'AND']}
 ports={'in:p':[40,57],'in:a':[40,106],'in:b':[40,164],'in:c':[40,194],'t:i0':[170,164],'t:i1':[170,194],'t:o':[254,179],'u:i0':[360,106],'u:i1':[360,128],'u:o':[444,117],'S:i0':[550,57],'S:i1':[550,79],'S:o':[634,68],'out:S':[700,68]}
 r=E.Element(SVG+'svg',{'viewBox':'0 0 720 245','role':'img','aria-label':'American gate schematic'});el(r,'title').text='S = p(a + bc)'
 for points in [[(40,57),(550,57)],[(40,106),(360,106)],[(40,164),(170,164)],[(40,194),(170,194)],[(254,179),(305,179),(305,128),(360,128)],[(444,117),(495,117),(495,79),(550,79)],[(634,68),(700,68)]]:
  for a,b in zip(points,points[1:]):el(r,'line',x1=a[0],y1=a[1],x2=b[0],y2=b[1],stroke='#111',stroke_width=2)
 for a in m['inputs']:
  x,y=ports['in:'+a];text(r,a+'-label',x,y-10,a)
 for k,(x,y,w,h,kind) in bodies.items():el(r,'rect',id=k+'-body',x=x,y=y,width=w,height=h,fill='#fff',stroke='#111',stroke_width=2);text(r,k+'-symbol',x+w//2,y+h//2+7,KINDS[kind][0],24)
 text(r,'out-S-label',695,58,'S');l={'ports':ports,'bodies':bodies,'viewBox':[0,0,720,245]};s=convert(tostring(r),m,l)
 if not verify_american(s,m,l)['pass']:raise LogicError('compact wiring rejected')
 return s,l

def switch_parts(k,a,b,active):
 r=E.Element('parts');x,y=a;u,v=b
 # Closed in the unactuated state iff active==0; open arm angled above the fixed contact.
 el(r,'circle',id=k+'-terminal0',cx=x,cy=y,r=2.6,fill='#fff',stroke='#111',stroke_width=2)
 el(r,'circle',id=k+'-terminal1',cx=u,cy=v,r=2.6,fill='#fff',stroke='#111',stroke_width=2)
 el(r,'line',id=k+'-blade',x1=x+2.6,y1=y,x2=u-2.6,y2=v if active==0 else v-15,stroke='#111',stroke_width=2)
 return list(r)
def blade_switches(blocks):
 s,m=draw_ladder(blocks);r=E.fromstring(s)
 for k,a,b,name,active in m['contacts']:
  bars=[e for e in r if e.get('id','') in (k+'-bar0',k+'-bar1',k+'-slash')];j=list(r).index(bars[0])
  for e in bars:r.remove(e)
  for i,e in enumerate(switch_parts(k,a,b,active)):r.insert(j+i,e)
 return tostring(r)
def verify_switches(s,blocks):
 try:
  original,m=draw_ladder(blocks);expected=E.fromstring(blade_switches(blocks));r=E.fromstring(s)
  names={e.get('id') for e in expected if any(e.get('id','').endswith(v) for v in ('-terminal0','-terminal1','-blade'))}
  exp={e.get('id'):signature(e) for e in expected if e.get('id') in names};seen=set();base=E.fromstring(original)
  for e in list(r):
   k=e.get('id')
   if k not in names:continue
   if k in seen or signature(e)!=exp[k] or list(e):raise ValueError('incorrect switch lever or terminal: '+k)
   seen.add(k);r.remove(e)
  if seen!=names:raise ValueError('missing lever switch symbol')
  for e in base:
   if any(e.get('id','').endswith(v) for v in ('-bar0','-bar1','-slash')):r.append(e)
  v=verify_ladder(tostring(r),blocks);v['symbol_family']='lever switches';return v
 except (ValueError,TypeError,KeyError,E.ParseError,AttributeError) as e:return {'pass':False,'errors':[str(e)]}
