"""Two faithful visual encodings of compatible binary-count transitions."""
import argparse,json,xml.etree.ElementTree as E
from pathlib import Path

def admit(d):
 n,b,a=d['total'],d['before_positive'],d['after_positive']
 if any(type(x) is not int for x in (n,b,a)) or not 1<=n<=40 or not 0<=b<=n or not 0<=a<=n:raise ValueError('admit integer counts 1..40 and 0..total')
 low=max(0,b+a-n);high=min(b,a)
 def mat(k):return [[k,b-k],[a-k,n-b-a+k]]
 return dict(total=n,before=b,after=a,minimum=b+a-2*high,maximum=b+a-2*low,cases=[dict(label='Least change',matrix=mat(high),changed=b+a-2*high),dict(label='Most change',matrix=mat(low),changed=b+a-2*low)])

def element(p,t,text=None,**attrs):
 e=E.SubElement(p,t,{k.replace('_','-'):str(v) for k,v in attrs.items()});e.text=None if text is None else str(text);return e

def root(title,desc,h):
 r=E.Element('svg',{'xmlns':'http://www.w3.org/2000/svg','viewBox':f'0 0 960 {h}','width':'960','height':str(h),'role':'img','aria-labelledby':'title desc'})
 element(r,'title',title,id='title');element(r,'desc',desc,id='desc');element(r,'rect',x=0,y=0,width=960,height=h,fill='#f8fafc');return r

def txt(r,x,y,s,size=17,weight='400',**kw):return element(r,'text',s,x=x,y=y,font_family='DejaVu Sans, sans-serif',font_size=size,font_weight=weight,fill='#14283d',**kw)
def line(r,x1,y1,x2,y2,**kw):return element(r,'line',x1=x1,y1=y1,x2=x2,y2=y2,**kw)
def desc(a):return f"Total {a['total']}. Positive count {a['before']} before and {a['after']} after. Sharp changed-count bounds range from {a['minimum']} to {a['maximum']}; admitted counts have step two. The diagrams are hypothetical matchings, not observed individual transitions."
def novice(a):
 # Explicit hypothetical same-slot alignment, no inferred real identifiers.
 rows=(a['total']+9)//10; h=230+rows*2*56
 r=root('Same totals, different stories',desc(a),h)
 txt(r,32,40,'Same totals, different stories',30,'700');txt(r,32,70,f"Positive count: {a['before']} before, {a['after']} after, out of {a['total']}",18)
 for i,c in enumerate(a['cases']):
  x=32+464*i;element(r,'rect',x=x,y=92,width=432,height=h-142,rx=10,fill='#ffffff',stroke='#d2dbe4')
  txt(r,x+20,124,c['label'],23,'700');txt(r,x+20,149,f"{c['changed']} of {a['total']} changed",18,'700')
  pairs=[]
  for before in range(2):
   for after in range(2):pairs.extend([(before==0,after==0)]*c['matrix'][before][after])
  for j,(b,z) in enumerate(pairs):
   px=x+34+(j%10)*39;py=184+(j//10)*112
   for k,val in enumerate((b,z)):
    cy=py+k*44;element(r,'circle',cx=px,cy=cy,r=13,fill='#176b72' if val else '#fff',stroke='#176b72',stroke_width=2)
    # Label uses symbols in addition to color.
    element(r,'text','+' if val else '-',x=px,y=cy+5,font_family='DejaVu Sans',font_size=16,font_weight='700',text_anchor='middle',fill='#fff' if val else '#14283d')
   line(r,px,py+14,px,py+30,stroke='#bd5b13' if b!=z else '#a7b5c2',stroke_width=3 if b!=z else 1)
 txt(r,32,h-27,'Top = before; bottom = after. Thick links mark changed status. Hypothetical pairings.',15)
 return r

def expert(a):
 r=root('Feasible transition tables',desc(a),430);txt(r,32,40,'Feasible transition tables',30,'700');txt(r,32,70,'Same margins, different joint counts. Rows: before. Columns: after.',18)
 for i,c in enumerate(a['cases']):
  x=32+i*464;mat=c['matrix'];element(r,'rect',x=x,y=94,width=432,height=284,rx=8,fill='#fff',stroke='#d2dbe4');txt(r,x+18,126,c['label'],22,'700')
  for j,label in enumerate(('After +','After -','Total')):txt(r,x+156+j*96,165,label,16,'600',text_anchor='middle')
  for j,label in enumerate(('Before +','Before -','Total')):txt(r,x+18,211+j*53,label,16,'600')
  table=[mat[0]+[a['before']],mat[1]+[a['total']-a['before']],[a['after'],a['total']-a['after'],a['total']]]
  for row in range(3):
   for col in range(3):
    xx=x+116+col*96;yy=181+row*53; changed=row<2 and col<2 and row!=col
    element(r,'rect',x=xx,y=yy,width=80,height=43,rx=4,fill='#f9e7d4' if changed else '#edf3f6',stroke='#bd5b13' if changed else '#d2dbe4');txt(r,xx+40,yy+28,str(table[row][col]),22,'700',text_anchor='middle')
  txt(r,x+18,360,f"Off-diagonal sum = {c['changed']}",18,'700')
 txt(r,32,410,'Outlined off-diagonal cells count changes. These are feasible examples, not measured transitions.',15)
 return r

def export(data,out):
 a=admit(data);out=Path(out);out.mkdir(parents=True,exist_ok=True)
 for n,r in [('paired-slots',novice(a)),('transition-matrices',expert(a))]:
  E.indent(r);(out/f'{n}.svg').write_bytes(E.tostring(r,encoding='utf-8',xml_declaration=True))
 (out/'text-equivalent.md').write_text('# Text equivalent\n\n'+desc(a)+'\n\n'+'\n\n'.join(f"{c['label']}: rows before positive/negative, columns after positive/negative, matrix {c['matrix']}, changed {c['changed']}." for c in a['cases'])+'\n')
 (out/'data.json').write_text(json.dumps(a,indent=2)+'\n');return a
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('input');p.add_argument('output');a=p.parse_args();print(json.dumps(export(json.loads(Path(a.input).read_text()),a.output),indent=2))
