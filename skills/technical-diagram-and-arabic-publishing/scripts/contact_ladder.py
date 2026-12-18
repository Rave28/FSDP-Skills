"""Ideal pedagogical series-of-parallel contact groups and lamp. No mains/relay sizing.
Actual flat SVG conductor lines + visible contact symbols are checked and evaluated.
"""
from collections import defaultdict
from itertools import product,combinations
from xml.etree import ElementTree as E
from logic_engine import SVG,NS,on,cross,el,text

def draw_ladder(blocks):
    # blocks[series][parallel][series contacts] = [name, closed_when_1]
    if not 1<=len(blocks)<=4:raise ValueError('1..4 blocks')
    for b in blocks:
        if not 1<=len(b)<=3 or any(not 1<=len(row)<=3 for row in b):raise ValueError('bounded branches and contacts')
        for row in b:
            for name,active in row:
                if not name.isascii() or not name.isalnum() or active not in (0,1):raise ValueError('bad contact')
    w=142+sum(108+105*max(map(len,b)) for b in blocks);h=235;mid=118;r=E.Element(SVG+'svg',{'viewBox':f'0 0 {w} {h}','role':'img','aria-label':'Ideal contact circuit'});E.SubElement(r,SVG+'title').text='Ideal contact circuit'
    contacts=[];segments=[];junc=set();x=42
    def wire(a,b):
        if a!=b:el(r,'line',x1=a[0],y1=a[1],x2=b[0],y2=b[1],stroke='#111',stroke_width=2);segments.append((a,b))
    text(r,'supply',22,33,'+');wire((22,mid),(42,mid));wire((22,42),(22,mid));start=(22,42)
    for k,b in enumerate(blocks):
        right=x+90+105*max(map(len,b));ys=[mid+(i-(len(b)-1)/2)*62 for i in range(len(b))]
        lo,hi=min(ys+[mid]),max(ys+[mid]);wire((x,lo),(x,hi));wire((right,lo),(right,hi))
        if len(b)>1:
            if lo<mid<hi:junc.add((x,mid));junc.add((right,mid))
            for yy in ys[1:-1]:junc.add((x,yy));junc.add((right,yy))
        for i,row in enumerate(b):
            yy=ys[i];last=x
            for j,(name,active) in enumerate(row):
                xx=x+45+105*j;a=(xx,yy);c=(xx+24,yy);key=f'c{k}-{i}-{j}';wire((last,yy),a);contacts.append((key,a,c,name,active));last=c[0]
            wire((last,yy),(right,yy))
        x=right+18;wire((right,mid),(x,mid))
    lamp_center=(x+28,mid);left=(x+10,mid);right=(x+46,mid);wire((x,mid),left);wire(right,(w-22,mid));wire((w-22,mid),(w-22,42));end=(w-22,42)
    for x,y in sorted(junc):el(r,'circle',cx=x,cy=y,r=3,fill='#111')
    for key,a,b,name,active in contacts:
        for i,pt in enumerate((a,b)):
            el(r,'line',id=f'{key}-bar{i}',x1=pt[0],y1=pt[1]-12,x2=pt[0],y2=pt[1]+12,stroke='#111',stroke_width=2)
        if active==0:el(r,'line',id=key+'-slash',x1=a[0]-4,y1=a[1]+16,x2=b[0]+4,y2=b[1]-16,stroke='#111',stroke_width=2)
        text(r,key+'-label',(a[0]+b[0])/2,a[1]-18,name,19)
    cx,cy=lamp_center;el(r,'circle',id='lamp',cx=cx,cy=cy,r=18,fill='white',stroke='#111',stroke_width=2)
    for i,dy in enumerate((-1,1)):el(r,'line',id='lamp-x'+str(i),x1=cx-12,y1=cy+dy*12,x2=cx+12,y2=cy-dy*12,stroke='#111',stroke_width=2)
    text(r,'out',cx,cy-25,'S');text(r,'return',w-22,33,'0 V')
    return E.tostring(r,encoding='unicode'),{'contacts':contacts,'start':start,'end':end,'lamp_ports':[left,right],'junctions':sorted(junc),'viewBox':[0,0,w,h]}

def verify_ladder(svg,blocks):
    """The expected symbol placement comes from the bounded renderer; actual conductive path is recomputed from SVG lines.
    Reordered or transformed third-party SVG is out of scope; all canonical symbols and lines must remain visible.
    """
    try:
        ideal,m=draw_ladder(blocks);base=E.fromstring(ideal);r=E.fromstring(svg)
        def key(e):return e.tag,tuple(sorted(e.attrib.items())),e.text
        # compare symbols and all junction markings, not merely metadata.
        def sym(e):return e.get('id') is not None or e.tag==SVG+'circle' or e.tag==SVG+'title'
        if r.attrib!=base.attrib or sorted([str(key(e)) for e in r if sym(e)])!=sorted([str(key(e)) for e in base if sym(e)]):raise ValueError('symbol, polarity or junction changed')
        ss=[]
        for e in r:
            if sym(e):continue
            if e.tag!=SVG+'line' or set(e.attrib)!={'x1','y1','x2','y2','stroke','stroke-width'} or e.get('stroke')!='#111' or e.get('stroke-width')!='2':raise ValueError('unsupported conductor')
            a=(float(e.get('x1')),float(e.get('y1')));b=(float(e.get('x2')),float(e.get('y2')))
            if a==b or a[0]!=b[0] and a[1]!=b[1]:raise ValueError('nonorthogonal conductor')
            ss.append((a,b))
        # expected exact wire geometry for this bounded layout guards shorts/decorative extra wires.
        base_ss=[((float(e.get('x1')),float(e.get('y1'))),(float(e.get('x2')),float(e.get('y2')))) for e in base if e.tag==SVG+'line' and e.get('id') is None]
        if sorted(ss)!=sorted(base_ss):raise ValueError('conductor geometry mismatch')
        names=sorted({c[3] for c in m['contacts']});results=[]
        for bits in product((0,1),repeat=len(names)):
            d=dict(zip(names,bits));edges=ss+[(a,b) for _,a,b,n,active in m['contacts'] if d[n]==active]+[tuple(m['lamp_ports'])]
            par=list(range(len(edges)))
            def f(i):
                while i!=par[i]:i=par[i]
                return i
            for i,j in combinations(range(len(edges)),2):
                if set(edges[i])&set(edges[j]) or any(on(p,edges[i]) and on(p,edges[j]) for p in m['junctions']):par[f(i)]=f(j)
            lhs={f(i) for i,s in enumerate(edges) if on(m['start'],s)};rhs={f(i) for i,s in enumerate(edges) if on(m['end'],s)};actual=int(bool(lhs&rhs));expected=int(all(any(all(d[n]==a for n,a in row) for row in block) for block in blocks));results.append({'bits':d,'actual':actual,'expected':expected})
        return {'pass':all(x['actual']==x['expected'] for x in results),'cases':results,'scope':'canonical ideal contacts, visible conductor geometry and simulated connectivity; no physical electrical safety'}
    except (ValueError,KeyError,TypeError,E.ParseError) as e:return {'pass':False,'errors':[str(e)]}
