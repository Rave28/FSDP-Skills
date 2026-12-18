"""Lightweight 2:1 dimetric exploded prisms, independently checked against source.
Inspired by diagram-design's declared model and separate reprojection strategy.
Rectangular illustration only, not assembly/clearance analysis or CAD.
"""
import math,xml.etree.ElementTree as ET,itertools,json,argparse
from pathlib import Path
NS='http://www.w3.org/2000/svg';S='{'+NS+'}';ET.register_namespace('',NS)
FACES={'front':(1,2,6,5),'left':(2,3,7,6),'top':(4,5,6,7)}
COLORS={'front':'#c2c5c8','left':'#e0e2e3','top':'#f4f4f4'}
def admit(parts,gap):
    if not 2<=len(parts)<=8 or not math.isfinite(gap) or gap<=0:raise ValueError('2..8 parts and positive finite gap')
    ids=set();last=None
    for p in parts:
        if set(p)!={'id','label','x','y','z','w','d','h'} or p['id'] in ids or not p['label']:raise ValueError('bad part identity')
        ids.add(p['id']);v=[p[k] for k in ('x','y','z','w','d','h')]
        if not all(isinstance(i,(int,float)) and math.isfinite(i) for i in v) or min(v[3:])<=0:raise ValueError('invalid geometry')
        if last is not None and p['z']<last:raise ValueError('parts must be ordered, no overlap in assembled z')
        last=p['z']+p['h']
def vertices(p,z):
    x,y,w,d,h=(p[k] for k in ('x','y','w','d','h'));return [(x+i*w,y+j*d,z+k*h) for k in (0,1) for i,j in ((0,0),(1,0),(1,1),(0,1))]
def draw_exploded(parts,gap=25):
    admit(parts,gap);proj=lambda x,y,z:(x-y,(x+y)*.5-z)
    allpts=[proj(*v) for i,p in enumerate(parts) for v in vertices(p,p['z']+i*gap)];ox=20-min(x for x,y in allpts);oy=20-min(y for x,y in allpts);width=40+max(x for x,y in allpts)-min(x for x,y in allpts)+50;height=40+max(y for x,y in allpts)-min(y for x,y in allpts)
    root=ET.Element(S+'svg',{'viewBox':f'0 0 {width} {height}','role':'img','aria-label':'Exploded illustrative parts'});ET.SubElement(root,S+'title').text='Exploded parts'
    labels=[]
    for i,p in enumerate(parts):
        zz=p['z']+i*gap;pts=[(x+ox,y+oy) for x,y in (proj(*v) for v in vertices(p,zz))];g=ET.SubElement(root,S+'g',{'id':p['id']})
        for face,ids in FACES.items():ET.SubElement(g,S+'polygon',{'id':p['id']+'-'+face,'points':' '.join(f'{pts[j][0]:.6f},{pts[j][1]:.6f}' for j in ids),'fill':COLORS[face],'stroke':'#222','stroke-width':'1.1','stroke-linejoin':'round'})
        # Numbered leader, no Arabic in raw SVG. Preserve a separate bilingual label ledger.
        ax,ay=pts[5];tx=width-25;ET.SubElement(g,S+'line',{'x1':str(ax),'y1':str(ay),'x2':str(tx-8),'y2':str(ay),'stroke':'#333','stroke-width':'0.8'});t=ET.SubElement(g,S+'text',{'x':str(tx),'y':str(ay+4),'font-size':'11','font-family':'DejaVu Sans','text-anchor':'middle','fill':'#111'});t.text=str(i+1);labels.append({'number':i+1,'id':p['id'],'label':p['label']})
    return ET.tostring(root,encoding='unicode'),{'origin':[ox,oy],'gap':gap,'labels':labels,'viewBox':[0,0,width,height]}

def verify_exploded(svg,parts,meta):
    """Independent face equations (not the producer's vertex function)."""
    try:
        admit(parts,meta['gap']);r=ET.fromstring(svg);origin=meta['origin'];faces={e.get('id'):e for e in r.iter(S+'polygon')};expected=set()
        if r.tag!=S+'svg' or list(map(float,r.get('viewBox').split()))!=meta['viewBox'] or any(e.get('transform') or e.get('opacity') or e.get('display') or e.get('style') for e in r.iter()):raise ValueError('unsupported transformed/hidden geometry')
        for i,p in enumerate(parts):
            x,y,z,w,d,h=(p[k] for k in ('x','y','z','w','d','h'));z+=i*meta['gap'];X=origin[0]+x-y;Y=origin[1]+(x+y)/2-z
            expected_faces={'front':[(X+w,Y+w/2),(X+w-d,Y+(w+d)/2),(X+w-d,Y+(w+d)/2-h),(X+w,Y+w/2-h)],'left':[(X+w-d,Y+(w+d)/2),(X-d,Y+d/2),(X-d,Y+d/2-h),(X+w-d,Y+(w+d)/2-h)],'top':[(X,Y-h),(X+w,Y+w/2-h),(X+w-d,Y+(w+d)/2-h),(X-d,Y+d/2-h)]}
            for f,pts in expected_faces.items():
                key=p['id']+'-'+f;expected.add(key);e=faces[key];actual=[tuple(map(float,v.split(','))) for v in e.get('points').split()]
                if len(actual)!=4 or any(abs(a-b)>1e-5 for P,Q in zip(actual,pts) for a,b in zip(P,Q)) or e.get('fill')!=COLORS[f] or e.get('stroke')!='#222':raise ValueError('face mismatch: '+key)
                if any(not(0<=a<=meta['viewBox'][2] and 0<=b<=meta['viewBox'][3]) for a,b in actual):raise ValueError('face outside viewport')
        if set(faces)!=expected or len(list(r.iter(S+'polygon')))!=len(expected):raise ValueError('unexpected/missing face')
        return {'pass':True,'parts':len(parts),'faces':len(expected),'scope':'declared rectangular prism faces only; labels, occlusion and assembly not certified'}
    except (ValueError,KeyError,TypeError,ET.ParseError) as e:return {'pass':False,'errors':[str(e)]}
