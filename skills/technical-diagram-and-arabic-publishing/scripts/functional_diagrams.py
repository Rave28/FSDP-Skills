"""Seed-station A-0 and A0 teacher diagram; keep source labels independent of geometry."""
from compose_figure import compose
from html import escape

def line(x1,y1,x2,y2,arrow=False):
    a=f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="#222" stroke-width="1.8"'+(' marker-end="url(#arr)"' if arrow else '')+'/>'
    return a

def rect(x,y,w,h):return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="white" stroke="#222" stroke-width="1.8"/>'
def txt(x,y,t,size=14):return f'<text x="{x}" y="{y}" text-anchor="middle" font-family="DejaVu Sans" font-size="{size}">{escape(t)}</text>'
def root(w,h,b):return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}"><defs><marker id="arr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0 L10 5 L0 10 Z" fill="#222"/></marker></defs>{b}</svg>'
def label(i,x,y,w,h,t,pt=10):return dict(id=i,x=x,y=y,w=w,h=h,font_pt=pt,segments=[dict(text=t,dir='rtl')])
def global_diagram():
    b=rect(270,108,310,100)+line(22,160,270,160,True)+line(580,160,830,160,True)+txt(550,198,'A-0',17)
    labels=[label('function',290,131,270,55,'فحص وفرز أكياس البذور',14),label('input',10,110,250,44,'أكياس بذور مغلقة',11),label('output',590,110,250,44,'أكياس مفروزة',11)]
    for x,t,ar in [(300,'W','الطاقة'),(383,'R','الضبط'),(466,'C','الأوامر'),(549,'E','الاستغلال')]:
        b+=line(x,67,x,108,True)+txt(x,25,t,17);labels.append(label(t,x-40,34,80,32,ar,9))
    for x,t,ar in [(345,'machine','المحطة الآلية'),(505,'worker','عامل')]:
        b+=line(x,242,x,208,True);labels.append(label(t,x-77,247,154,33,ar,11))
    return compose(root(850,282,b),labels,178)

def child_diagram(teacher=True):
    b='';labels=[];names=['قدّم','انقل','افحص','افرز'];devices=['M1','M2','A','B']
    for i in range(4):
        x=34+i*202;y=63;w=147
        b+=rect(x,y,w,68)+txt(x+w-18,y+59,'A'+str(i+1),12)+line(x+w/2,34,x+w/2,y,True)+txt(x+w/2,24,'W, C, E'+(', R' if i==2 else ''),12)+line(x+w/2,159,x+w/2,y+68,True)
        if teacher:labels.append(label('fn'+str(i),x+8,y+15,w-16,38,names[i],13));b+=txt(x+w/2,179,devices[i],14)
        else:b+=line(x+22,y+37,x+w-22,y+37)+line(x+30,179,x+w-30,179)
        if i==0:b+=line(4,98,x,98,True)
        if i<3:b+=line(x+w,98,x+202,98,True)+txt(x+w+27,88,'F'+str(i+1),12)
        else:b+=line(x+w,98,844,98,True)
    return compose(root(850,190,b),labels,178)
