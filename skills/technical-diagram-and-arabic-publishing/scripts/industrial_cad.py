"""Parametric educational machinery. Optional CadQuery/OCP/Inkscape backend.
Geometry illustrative, not dimensions for manufacture. No external asset fetching.
Model families: grain filling/capping/inspection, and roller inspection conveyor.
"""
from pathlib import Path
import math,re,json,subprocess,shutil,hashlib,xml.etree.ElementTree as ET
from text_fit import place_labels
NS='http://www.w3.org/2000/svg';S='{'+NS+'}';ET.register_namespace('',NS)

def build_station(length=360,rollers=8,family='filling'):
    import cadquery as cq
    if not isinstance(length,(int,float)) or not math.isfinite(length) or not 300<=length<=600 or type(rollers)!=int or not 6<=rollers<=14 or family not in ('filling','inspection'):raise ValueError('supported family, length 300..600, roller count 6..14')
    if length/(rollers-1)<22:raise ValueError('roller pitch too small for illustrative geometry')
    C={};A={};L={}
    def box(l,w,h,x,y,z):return cq.Solid.makeBox(l,w,h,cq.Vector(x,y,z))
    def cyl(r,l,x,y,z,axis=(0,0,1)):return cq.Solid.makeCylinder(r,l,cq.Vector(x,y,z),cq.Vector(*axis))
    def add(k,parts,anchor,label):
        if k in C:raise ValueError('duplicate component')
        C[k]=cq.Compound.makeCompound(parts);A[k]=anchor;L[k]=label
    # Two independently driven conveyor zones, with rigid supports and end rollers.
    split=length*.43
    ranges=[(0,split-3),(split+3,length)]
    for j,(start,end) in enumerate(ranges,1):
        n=max(3,round(rollers*(end-start)/length));xs=[start+12+(end-start-24)*i/(n-1) for i in range(n)]
        add('frame'+str(j),[box(end-start,6,10,start,y,56) for y in (0,62)]+[box(8,8,56,x,y,0) for x in (start+6,end-14) for y in (0,60)]+[box(14,14,3,x-3,y-3,0) for x in (start+6,end-14) for y in (0,60)]+[box(end-start-20,4,5,start+10,1,24),box(end-start-20,4,5,start+10,63,24)],(start+20,0,60),'هيكل الناقل')
        for i,x in enumerate(xs):add(f'roller{j}_{i}',[cyl(6,56,x,6,65,(0,1,0)),cyl(2,68,x,0,65,(0,1,0))],(x,34,71),'أسطوانة نقل')
        add('belt'+str(j),[box(end-start-20,55,2,start+10,6.5,71)],(start+22,10,73),'بساط النقل')
        x=end-12
        body=[cyl(10,20,x,-30,65,(0,1,0)),cyl(7,5,x,-35,65,(0,1,0)),cyl(3,10,x,-10,65,(0,1,0)),box(14,14,7,x-7,-25,75),box(18,19,3,x-9,-29,52)]
        body += [cyl(11.5,1.7,x,-28+k*3.7,65,(0,1,0)) for k in range(5)]
        add('M'+str(j),body,(x,-35,67),'محرك الناقل')
    def gantry(k,x,h=132):
        add(k,[box(7,7,h-73,x-3.5,0,73),box(7,7,h-73,x-3.5,61,73),box(9,68,8,x-4.5,0,h)],(x,0,h+8),'إطار المحطة')
    def press(k,x):
        gantry('gantry_'+k,x,145);parts=[cyl(8,28,x,34,113),cyl(5,5,x,34,141),cyl(3,15,x,34,98),cyl(13,3,x,34,95),box(7,10,7,x-3.5,42,132)]
        add(k,parts,(x,34,140),'رافعة تثبيت الغطاء')
    if family=='filling':
        x=length*.28;gantry('hopper_frame',x,165)
        # Lofted hopper with open upper cavity, lower throat and valve/nozzle.
        def loft(w1,d1,w2,d2,z,h):return cq.Workplane('XY').workplane(offset=z).center(x,34).rect(w1,d1).workplane(offset=h).rect(w2,d2).loft(combine=True).val()
        outer=loft(20,20,64,54,147,47);inner=loft(15,15,60,50,151,44);shell=outer.cut(inner)
        add('H',[shell,box(64,3,3,x-32,7,194),box(64,3,3,x-32,58,194),box(3,54,3,x-32,7,194),box(3,54,3,x+29,7,194)],(x,8,194),'قادوس الحبوب')
        add('V',[cyl(10,7,x,34,140),cyl(5,26,x,34,114),box(13,10,8,x+7,29,139)],(x+18,29,145),'بوابة التعبئة')
        press('A',length*.57)
    else:press('A',length*.34)
    # Inspection area: independent presence, weight, closure and label indications.
    x=length*.73;gantry('inspection_frame',x,133)
    add('a',[box(32,47,3,x-16,10.5,73),box(12,13,8,x-6,-10,66)],(x,-7,74),'ملتقط الكتلة')
    add('p',[box(8,9,9,x-23,3,91),box(3,4,18,x-20,6,73)],(x-19,3,95),'ملتقط الحضور')
    add('b',[box(10,9,10,x-5,29,115),box(4,4,9,x-2,31,125)],(x,32,125),'ملتقط الغلق')
    add('c',[box(10,9,9,x+13,3,91),box(3,4,18,x+16,6,73)],(x+18,3,96),'ملتقط الملصق')
    x=length*.89
    add('B',[cyl(8,29,x,70,97,(0,1,0)),cyl(3,24,x,46,97,(0,1,0)),box(22,3,24,x-11,43,85),box(17,7,25,x-8.5,63,73)],(x,99,97),'رافعة الفرز')
    add('chute',[box(38,35,2,x-19,-35,68),box(2,35,7,x-19,-35,70),box(2,35,7,x+17,-35,70)],(x,-34,71),'مجرى الرفض')
    # Educational product geometry: cylindrical containers, separate lids after capping.
    positions=[length*.09,length*.28,length*.57,length*.73,length*.96] if family=='filling' else [length*.09,length*.35,length*.73,length*.96]
    for i,x in enumerate(positions):
        body=cyl(10,22,x,34,73).cut(cyl(8.8,21,x,34,75))
        pieces=[body,cyl(11,2,x,34,73)]
        if (family=='filling' and i>=2) or family=='inspection':pieces.extend([cyl(11.2,3,x,34,95),cyl(10,1,x,34,98)])
        add('jar'+str(i),pieces,(x,34,97),'عبوة')
    compound=cq.Compound.makeCompound(list(C.values()))
    if not compound.isValid() or not all(s.isValid() for s in C.values()):raise ValueError('CAD shape validity failed')
    return C,A,L,compound

def projected_svg(shape,anchors,out,vec=(1,-3,1.9),marks=(),width=1000):
    from cadquery.occ_impl.exporters.svg import getSVG
    from OCP.gp import gp_Ax2,gp_Pnt,gp_Dir
    out=Path(out);exe=shutil.which('inkscape')
    if not exe:raise RuntimeError('Inkscape required for measured CAD bounds')
    raw=getSVG(shape,dict(width=1000,height=520,marginLeft=20,marginTop=20,projectionDir=vec,showAxes=False,showHidden=False,strokeWidth=.5,strokeColor=(28,28,28)))
    r=ET.fromstring(raw)
    for e in r.iter():
        if '}' not in e.tag:e.tag=S+e.tag
    tr=list(r)[0].get('transform');num=r'([-+0-9.eE]+)';m=re.fullmatch(r'\s*scale\('+num+r'\s*,\s*'+num+r'\)\s*translate\('+num+r'\s*,\s*'+num+r'\)\s*',tr)
    if not m:raise ValueError('unexpected CadQuery transform; check version')
    sx,sy,tx,ty=map(float,m.groups());a=gp_Ax2(gp_Pnt(),gp_Dir(*vec));U=a.XDirection();V=a.YDirection();u,v=sx*U.Z(),sy*V.Z();ang=-math.pi/2-math.atan2(v,u);co,si=math.cos(ang),math.sin(ang)
    assert abs(co*u-si*v)<1e-7 and si*u+co*v<0
    # Measure painted vector geometry after orientation, then crop with a margin.
    w,h=map(float,(r.get('width'),r.get('height')));corn=[(co*x-si*y,si*x+co*y) for x,y in ((0,0),(w,0),(0,h),(w,h))];mnx,mny=min(x for x,y in corn),min(y for x,y in corn);W,H=max(x for x,y in corn)-mnx,max(y for x,y in corn)-mny
    g=ET.Element(S+'g',{'id':'cad-projection','transform':f'translate({-mnx} {-mny}) rotate({math.degrees(ang)})'})
    for e in list(r):r.remove(e);g.append(e)
    r.append(g);r.attrib.update(width=str(W),height=str(H),viewBox=f'0 0 {W} {H}')
    temp=out.with_suffix('.oriented.svg');ET.ElementTree(r).write(temp,encoding='utf-8',xml_declaration=True)
    lines=subprocess.check_output([exe,'--query-all',str(temp)],text=True,stderr=subprocess.DEVNULL,timeout=60);_,bx,by,bw,bh=next(v.split(',') for v in lines.splitlines() if v.startswith('cad-projection,'));bx,by,bw,bh=map(float,(bx,by,bw,bh));temp.unlink();scale=(width-70)/bw; margin=35;ht=bh*scale+2*margin
    r.remove(g);wrap=ET.SubElement(r,S+'g',{'transform':f'translate({margin} {margin}) scale({scale}) translate({-bx} {-by})'});wrap.append(g);r.attrib.update(width=str(width),height=str(ht),viewBox=f'0 0 {width} {ht}',role='img',**{'aria-label':'Illustrative industrial system, vector projection'})
    title=ET.Element(S+'title');title.text='Parametric industrial station';r.insert(0,title)
    def project(p):
        X=sx*(sum(p[i]*z for i,z in enumerate((U.X(),U.Y(),U.Z())))+tx);Y=sy*(sum(p[i]*z for i,z in enumerate((V.X(),V.Y(),V.Z())))+ty)
        return ((co*X-si*Y-mnx-bx)*scale+margin,(si*X+co*Y-mny-by)*scale+margin)
    pts={k:list(project(p)) for k,p in anchors.items()};labels=[]
    for n,k in enumerate(marks,1):
        x,y=pts[k];candidates=[[x+dx-16,y+dy-13] for dx,dy in ((0,-28),(30,-25),(-30,-25),(32,0),(-32,0),(0,28),(60,-30),(-60,-30),(60,0),(-60,0))];labels.append({'id':k,'w':32,'h':26,'candidates':candidates})
    placed=place_labels(labels,width,ht,gap=5) if labels else {}
    for k in marks:
        x,y=pts[k];xx,yy=placed[k];cx,cy=xx+16,yy+13
        ET.SubElement(r,S+'line',{'x1':str(x),'y1':str(y),'x2':str(cx),'y2':str(cy),'stroke':'#111','stroke-width':'1.8'});ET.SubElement(r,S+'circle',{'cx':str(x),'cy':str(y),'r':'2.6','fill':'#111'});ET.SubElement(r,S+'rect',{'x':str(xx),'y':str(yy),'width':'32','height':'26','rx':'3','fill':'white','stroke':'#111','stroke-width':'1.1'});t=ET.SubElement(r,S+'text',{'x':str(cx),'y':str(cy+6),'font-family':'DejaVu Sans','font-size':'17','text-anchor':'middle','fill':'#111'});t.text=k
    ET.ElementTree(r).write(out,encoding='utf-8',xml_declaration=True)
    return {'viewBox':[0,0,width,ht],'world_up':[co*u-si*v,si*u+co*v],'camera':list(vec),'projected_anchors':pts,'marked':list(marks),'placements':placed,'scope':'CAD hidden-line vector export, model anchors; visibility and callouts require visual review'}

def generate(out,length=360,rollers=8,family='filling'):
    import cadquery as cq
    out=Path(out);out.mkdir(parents=True,exist_ok=True);C,A,L,sh=build_station(length,rollers,family)
    marks=['M1','M2']+(['H','V'] if family=='filling' else [])+['A','B','p','a','b','c']
    iso=projected_svg(sh,A,out/'station-iso.svg',marks=marks)
    side=projected_svg(sh,A,out/'station-side.svg',vec=(0,-1,.08),marks=['M1','M2']+(['H','V'] if family=='filling' else [])+['A','B'])
    cq.exporters.export(sh,str(out/'station.step'))
    rec={'family':family,'length':length,'rollers_requested':rollers,'roller_components':sum(k.startswith('roller') for k in C),'components':{k:{'label':L[k],'anchor':A[k],'valid':s.isValid()} for k,s in C.items()},'iso':iso,'side':side,'geometry_valid':sh.isValid(),'scope':'illustrative parameter family; no manufacturing tolerances, clearance or safety certification'}
    (out/'station.json').write_text(json.dumps(rec,ensure_ascii=False,indent=2));return rec
if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser();p.add_argument('out',type=Path);p.add_argument('--length',type=float,default=360);p.add_argument('--rollers',type=int,default=8);p.add_argument('--family',choices=['filling','inspection'],default='filling');a=p.parse_args();r=generate(a.out,a.length,a.rollers,a.family);print(r['family'],len(r['components']),r['geometry_valid'])
