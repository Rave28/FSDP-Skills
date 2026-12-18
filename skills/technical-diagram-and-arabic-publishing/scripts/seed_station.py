"""Original editable vector schematic of the TEA seed-bag station.
An explanatory axonometric drawing, not dimensional CAD or installation drawing.
Reuse the primitives, not the fixed placements, for other systems.
"""
from pathlib import Path
import json, sys
from html import escape
from compose_figure import compose, audit
W,H=1000,585
parts=[]
INK='#252525'
def p(x,y,z):return (x+.62*y,480-.42*y-z)
def xy(q):return ','.join(f'{v:.1f}' for v in q)
def poly(pts,fill='#fff',stroke=INK,sw=1.5):parts.append(f'<polygon points="{" ".join(xy(q) for q in pts)}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round"/>')
def line(a,b,sw=1.6,stroke=INK,dash=''):
    parts.append(f'<line x1="{a[0]:.1f}" y1="{a[1]:.1f}" x2="{b[0]:.1f}" y2="{b[1]:.1f}" stroke="{stroke}" stroke-width="{sw}"'+(f' stroke-dasharray="{dash}"' if dash else '')+' stroke-linecap="round"/>')
def path(d,fill='none',stroke=INK,sw=1.5):parts.append(f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round" stroke-linecap="round"/>')
def ell(q,rx,ry,fill='#eee',sw=1.5):parts.append(f'<ellipse cx="{q[0]:.1f}" cy="{q[1]:.1f}" rx="{rx}" ry="{ry}" fill="{fill}" stroke="{INK}" stroke-width="{sw}"/>')
def rect(x,y,w,h,fill='#fff',rx=0):parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{INK}" stroke-width="1.4"/>')
def box(x,y,z,l,d,h,front='#d7d7d7',top='#f4f4f4',side='#a7a7a7'):
    # Visible rear-facing top, front face and right end face.
    a,b,c,e=[p(*v) for v in [(x,y,z),(x+l,y,z),(x+l,y+d,z),(x,y,z+h)]]
    f,g,k=[p(*v) for v in [(x+l,y,z+h),(x+l,y+d,z+h),(x,y+d,z+h)]]
    poly([b,c,g,f],side);poly([a,b,f,e],front);poly([e,f,g,k],top)
def tag(x,y,t):
    w=max(26,11*len(t)+8);rect(x-w/2,y-11,w,22,'white',4)
    parts.append(f'<text x="{x}" y="{y+6}" text-anchor="middle" font-family="DejaVu Sans" font-weight="bold" font-size="16">{escape(t)}</text>')
def arrow(a,b,sw=3):
    from math import hypot
    line(a,b,sw);dx=b[0]-a[0];dy=b[1]-a[1];n=hypot(dx,dy);ux=dx/n;uy=dy/n
    poly([b,(b[0]-13*ux+6*uy,b[1]-13*uy-6*ux),(b[0]-13*ux-6*uy,b[1]-13*uy+6*ux)],INK,INK,1)
def lead(points):
    for a,b in zip(points,points[1:]):line(a,b,1.2,'#555')
    q=points[-1];ell(q,2.6,2.6,'#333',.8)
def bag(x,y,z,l=82,d=65,h=75):
    a,b=p(x,y,z),p(x+l,y,z);c,e=p(x+6,y,z+h),p(x+l-6,y,z+h);f,g=p(x+l-6,y+d,z+h),p(x+6,y+d,z+h);q=p(x+l,y+d,z)
    poly([b,q,f,e],'#c7c7c7');poly([a,b,e,c],'#f2f2f2');poly([c,e,f,g],'#ddd')
    line(p(x+6,y,z+h-7),p(x+l-6,y,z+h-7),1.3)
    line(p(x+5,y,z+9),p(x+l-5,y,z+9),1.1,'#777')
    poly([p(x+20,y,z+19),p(x+l-20,y,z+19),p(x+l-20,y,z+47),p(x+20,y,z+47)],'white','#666',1)
    line(p(x+25,y,z+40),p(x+l-25,y,z+40),1,'#777');line(p(x+25,y,z+34),p(x+l-25,y,z+34),1,'#777')
def motor(x,y,z,ident):
    q=p(x,y,z);u,v=q
    # Body along x, end bell, cooling fins, terminal box and mounting foot.
    rect(u-9,v+20,85,9,'#a1a1a1',2);rect(u,v-19,66,42,'#b4b4b4',9)
    ell((u+66,v+2),11,21,'#d8d8d8');ell((u+66,v+2),5,11,'#a5a5a5')
    for k in range(8,62,9):line((u+k,v-16),(u+k,v+18),2,'#777')
    rect(u+19,v-29,27,12,'#d5d5d5',2);line((u+77,v+2),(u+96,v+2),5)
    tag(u+29,v+41,ident)
def cylinder_vertical(x,y,z,ident):
    u,v=p(x,y,z);rect(u-20,v-52,40,58,'#c6c6c6',3);rect(u-24,v-57,48,9,'#a5a5a5',1);rect(u-24,v+1,48,9,'#aaa',1)
    for k in [-15,15]:line((u+k,v-46),(u+k,v),1.2,'#777')
    rect(u-6,v+10,12,33,'#efefef',1);rect(u-32,v+43,64,7,'#bdbdbd',1);tag(u-39,v-25,ident)
    rect(u+22,v-12,13,14,'#eee',2);tag(u+53,v-8,'s1')
def sensor(x,y,z,ident,tag_dx=0,tag_dy=-23):
    q=p(x,y,z);u,v=q
    rect(u-9,v-9,18,18,'#b1b1b1',2);ell((u,v),4,4,'white',1);tag(u+tag_dx,v+tag_dy,ident)
# Frame and cross-bracing below deck.
for x in [105,345,555,795]:
    for y in [15,132]:box(x,y,10,14,14,100,'#b9b9b9','#ddd','#888')
    for y in [15,132]:box(x-7,y-5,3,29,24,7,'#aaa','#ddd','#888')
    line(p(x+7,15,40),p(x+7,132,40),4,'#7d7d7d')
for x in [105,345,555]:
    line(p(x,15,40),p(x+240,15,40),5,'#888');line(p(x,15,44),p(x+175,15,99),2.5,'#777')
# Belt deck: rear rail, front rail and side rollers.
box(76,0,93,760,148,27,'#a9a9a9','#d9d9d9','#888')
poly([p(91,12,124),p(815,12,124),p(815,136,124),p(91,136,124)],'#e4e4e4')
for x in range(105,815,46):line(p(x,12,124),p(x,136,124),.8,'#b3b3b3')
box(76,0,119,760,10,9,'#a9a9a9','#ededed','#8c8c8c');box(76,138,119,760,10,9,'#a9a9a9','#ededed','#8c8c8c')
for x in [94,190,286,382,478,574,670,766,824]:ell(p(x,-1,107),8,8,'#f1f1f1',1.2)
# Feed magazine, stack of bags, lower roller-driven feeding zone.
for x in [99,205]:
    for y in [33,126]:box(x,y,124,9,9,223,'#bdbdbd','#eee','#919191')
for z in [130,147,164,181,198,215,232,249,266,283]:
    box(112,38,z,88,77,12,'#e6e6e6','#f7f7f7','#bbb')
box(90,25,348,130,10,10,'#bbb','#eee','#888');box(90,124,348,130,10,10,'#bbb','#eee','#888')
# Motorized feed roller and conveyor drive: visible shafts/coupling.
motor(96,-15,139,'M1');line(p(190,-15,139),p(202,27,139),3)
motor(201,-43,66,'M2');line(p(296,-43,66),p(312,0,105),5,'#777');ell(p(312,0,105),7,7,'#bcbcbc')
bag(270,35,126);arrow(p(237,120,134),p(295,120,134),2.2)
# Presence sensor on bracket near entry.
box(340,-4,125,9,15,64,'#b9b9b9','#eee','#888');sensor(345,-2,184,'p',-18,-23)
# Inspection gantry with actual upright profiles and bolted feet.
for x in [385,600]:
    for y in [5,133]:box(x,y,127,13,13,180,'#bbb','#eee','#888')
    box(x,5,307,13,141,13,'#b8b8b8','#efefef','#8c8c8c')
box(385,71,307,228,21,14,'#b8b8b8','#ededed','#909090')
# Weighing platform under bag, inspection cylinder A on crossbeam.
box(425,27,126,123,101,7,'#888','#d8d8d8','#aaa')
bag(444,40,133,86,68,80)
cylinder_vertical(477,72,275,'A')
# Mass sensor on side of platform; closure inspection head and label reader.
sensor(427,17,137,'a',-22,28)
box(560,113,223,26,24,23,'#aaa','#eee','#888');sensor(561,108,234,'b',21,-23)
line(p(561,108,231),p(526,75,210),1.1,'#666','5 4')
box(568,8,170,14,18,54,'#aaa','#eee','#888');sensor(567,0,189,'c',19,30)
line(p(567,0,189),p(530,40,178),1.1,'#666','5 4')
# Sorting cylinder B mounted behind belt; rod across belt, no power circuit implied.
box(663,137,125,92,20,40,'#aaa','#ddd','#888');box(686,133,165,50,73,26,'#bbb','#eee','#999')
line(p(711,136,179),p(711,62,179),9,'#aaa');line(p(711,136,179),p(711,62,179),2,'#555')
box(680,54,151,62,9,55,'#b9b9b9','#ddd','#aaa');tag(*p(706,174,207),'B');sensor(737,141,187,'s2',26,-23)
bag(671,14,126,77,63,67)
# Reject chute slopes toward foreground, with guides and terminal bin.
q=[p(656,0,126),p(760,0,126),p(760,-103,43),p(656,-103,43)]
poly(q,'#d0d0d0');poly([q[0],q[3],p(656,-103,61),p(656,0,144)],'#aeaeae');poly([q[1],q[2],p(760,-103,61),p(760,0,144)],'#aeaeae')
arrow(p(708,-15,121),p(708,-87,58),2.5)
box(644,-143,5,128,51,31,'#bcbcbc','#e7e7e7','#939393')
# Exit remains manual review, not automatic acceptance.
bag(765,45,126,60,58,61)
arrow(p(810,98,134),p(891,98,134),3)
# Leader lines to outside Arabic captions.
lead([(176,68),(176,96),p(172,65,348)])
lead([(489,68),(489,104),p(490,71,321)])
lead([(793,68),(793,108),p(711,174,193)])
lead([(683,529),(683,511),p(708,-123,36)])
lead([(913,178),(960,178),(960,305),p(891,98,134)])
svg=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}">'+''.join(parts)+'</svg>'
def label(i,x,y,w,h,t):return dict(id=i,x=x,y=y,w=w,h=h,font_pt=11,segments=[dict(text=t,dir='rtl')])
labels=[label('feed',63,20,226,39,'مخزن وتقديم الأكياس'),label('inspection',375,20,230,39,'مركز التثبيت والفحص'),label('sorting',685,20,215,39,'آلية توجيه الأكياس'),label('exit',810,135,184,39,'مراجعة يدوية'),label('reject',565,537,236,35,'مسار الرفض')]
if __name__=='__main__':
    out=Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=True)
    (out/'seed-station.svg').write_text(svg,encoding='utf-8');(out/'seed-station.labels.json').write_text(json.dumps(labels,ensure_ascii=False,indent=2),encoding='utf-8');(out/'seed-station.html').write_text(compose(svg,labels,178),encoding='utf-8');print(audit(svg,labels,178))
