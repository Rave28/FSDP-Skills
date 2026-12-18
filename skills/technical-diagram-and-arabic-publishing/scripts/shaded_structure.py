"""Detailed educational shaded CAD view for the admitted R08 filling family.
Optional CadQuery + VTK (offscreen). Preserves source element IDs; extra visual
surface details are illustrative. No manufacturing or real wiring claim.
"""
import base64,json,math,hashlib,io
from pathlib import Path
from xml.etree import ElementTree as ET
from structural_panel import admit,REQUIRED,PANEL_IDS,group,rect,line,txt,ellipse,circle,path,poly,arrow,preactuator,tag,panel
from industrial_cad import build_station

def render_machine(out):
 import cadquery as cq
 import vtk
 from PIL import Image,ImageChops
 from vtk.util.numpy_support import vtk_to_numpy
 import numpy as np
 out=Path(out);out.mkdir(parents=True,exist_ok=True)
 C,A,L,_=build_station(360,8,'filling')
 # Generic surface details are restricted to known source assemblies. No new
 # controls, sensors, function, actual pinout, or specific technology assumed.
 def box(l,w,h,x,y,z):return cq.Solid.makeBox(l,w,h,cq.Vector(x,y,z))
 def cyl(r,l,x,y,z,axis=(0,0,1)):return cq.Solid.makeCylinder(r,l,cq.Vector(x,y,z),cq.Vector(*axis))
 pieces=[]
 def add(k,s,color):pieces.append((k,s,color))
 steel=(.66,.71,.74);dark=(.27,.32,.36);blue=(.26,.47,.58);silver=(.83,.85,.85);cream=(.95,.92,.80);gold=(.72,.51,.22)
 for k,s in C.items():
  if k.startswith('jar'):continue
  col=steel
  if k.startswith('belt'):col=(.33,.38,.41)
  elif k.startswith('roller'):col=silver
  elif k in ('M1','M2'):col=(.37,.46,.52)
  elif k in ('p','a','b','c'):col=blue
  elif k in ('A','B'):col=(.58,.68,.73)
  elif k=='V':col=(.47,.57,.61)
  elif k=='H':col=(.79,.81,.80)
  elif k=='chute':col=(.56,.64,.67)
  add(k,s,col)
 # Bolted frame feet and mounting plates. Drawn as surface detail, not hardware specs.
 for start,end in [(0,360*.43-3),(360*.43+3,360)]:
  for x in (start+6,end-14):
   for y in (0,60):
    for dx,dy in ((-1,-1),(10,10)):
     add('frame-detail',cyl(1.2,1.1,x+dx,y+dy,3),dark)
  for x in (start+18,end-22):
   for y in (0,62):add('frame-detail',cyl(1.5,.7,x,y,61,(0,-1,0)),dark)
 # Fine belt ribs and end-roller side bearing covers (do not imply actual material).
 for j,(start,end) in enumerate([(0,360*.43-3),(360*.43+3,360)],1):
  for x in np.arange(start+14,end-10,5.0):add('belt'+str(j),box(.48,54,.19,float(x),7,73),(.44,.49,.50))
  for x in (start+12,end-12):
   add('frame-detail',cyl(5,2,x,-2,65,(0,1,0)),steel);add('frame-detail',cyl(2.5,2.4,x,-3,65,(0,1,0)),dark)
 # More visible terminal boxes, end covers and longitudinal cooling ribs on each motor.
 for k,x in [('M1',360*.43-15),('M2',348)]:
  for i in range(10):
   ang=2*math.pi*i/10
   # narrow cooling strips running along the housing, placed on its perimeter
   y=-29;X=x+10.0*math.cos(ang);Z=65+10.0*math.sin(ang)
   add(k,box(1.3,18,1.2,X-.65,y,Z-.6),(.62,.68,.71))
  add(k,cyl(8.0,1.0,x,-36,65,(0,1,0)),silver);add(k,cyl(4,1.5,x,-37,65,(0,1,0)),dark)
  add(k,box(14,12,2,x-7,-25,82),dark)
  for dx in (-5,5):add(k,cyl(1,1,x+dx,-19,84),silver)
 # Cylinder rods and end caps highlighted separately; no added actuator.
 x=360*.57
 add('A',cyl(3.15,15,x,34,98),silver)
 for dx,dy in ((-6,-6),(-6,6),(6,-6),(6,6)):add('A',cyl(1.1,27,x+dx,34+dy,113),dark)
 x=360*.89
 add('B',cyl(3.1,23,x,46,97,(0,1,0)),silver)
 for dx,dz in ((-6,-6),(-6,6),(6,-6),(6,6)):add('B',cyl(1.1,27,x+dx,71,97+dz,(0,1,0)),dark)
 # Sensor faces highlight observed target locations, not a manufacturer-specific sensor type.
 x=360*.73
 add('p',box(4,1,4,x-22,12,93),(.13,.24,.29))
 add('b',box(6,6,1,x-3,30,114),(.15,.26,.32))
 add('c',box(5,1,5,x+15,12,93),(.13,.24,.29))
 add('a',box(14,34,.25,x-7,16,76),(.80,.83,.84));add('a',box(12,1.5,7,x-6,-11,67),blue)
 # Stage-specific workpieces. The source says labels are already applied.
 for i,x in enumerate([360*.09,360*.28,360*.57,360*.73,360*.96]):
  key='jar'+str(i);body=cyl(10,22,x,34,73).cut(cyl(8.8,21,x,34,75));add(key,body,(.38,.71,.76));add(key,cyl(10.2,1.5,x,34,73),(.45,.70,.73))
  if i>=1:add(key,cyl(8.6,18,x,34,75),gold)
  # A band around the bottle, contrast by outline/brightness, not colour alone.
  add(key,cyl(10.2,8,x,34,80).cut(cyl(9.95,8,x,34,80)),cream)
  if i>=2:
   add(key,cyl(11.3,3,x,34,95),(.85,.65,.22));add(key,cyl(10.8,1,x,34,98),(.94,.76,.35))
   for j in range(24):
    ang=2*math.pi*j/24;add(key,cyl(.32,2.9,x+11.05*math.cos(ang),34+11.05*math.sin(ang),95.1),(.51,.37,.14))
 # Grain surface in open hopper, slightly below rim; avoid new function.
 x=360*.28;add('H',box(53,42,.3,x-26.5,13,189),gold)
 for i in range(16):
  xx=x-24+(i%8)*6.5;yy=18+(i//8)*20
  add('H',cq.Solid.makeSphere(1.25,cq.Vector(xx,yy,189.2)),(.87,.69,.37))
 # Rendering: smooth tessellated faces and true feature edges, not triangulation edges.
 ren=vtk.vtkRenderer();ren.SetBackground(1,1,1);ren.AutomaticLightCreationOff()
 win=vtk.vtkRenderWindow();win.SetOffScreenRendering(1);win.SetMultiSamples(8);win.SetSize(2400,1450);win.AddRenderer(ren)
 for k,s,col in pieces:
  verts,tri=s.tessellate(.38,.15)
  pts=vtk.vtkPoints();pts.SetNumberOfPoints(len(verts))
  for i,v in enumerate(verts):pts.SetPoint(i,v.x,v.y,v.z)
  cells=vtk.vtkCellArray()
  for ids in tri:cells.InsertNextCell(3);[cells.InsertCellPoint(int(j)) for j in ids]
  pd=vtk.vtkPolyData();pd.SetPoints(pts);pd.SetPolys(cells)
  clean=vtk.vtkCleanPolyData();clean.SetInputData(pd);clean.SetTolerance(1e-6)
  normals=vtk.vtkPolyDataNormals();normals.SetInputConnection(clean.GetOutputPort());normals.SetFeatureAngle(38);normals.ConsistencyOn();normals.SplittingOn()
  mp=vtk.vtkPolyDataMapper();mp.SetInputConnection(normals.GetOutputPort());act=vtk.vtkActor();act.SetMapper(mp);pr=act.GetProperty();pr.SetColor(*col);pr.SetAmbient(.32);pr.SetDiffuse(.71);pr.SetSpecular(.19);pr.SetSpecularPower(24);ren.AddActor(act)
  # Only salient edges, not tiny details or triangulation.
  if k not in ('frame-detail',) and len(verts)>12:
   fe=vtk.vtkFeatureEdges();fe.SetInputConnection(clean.GetOutputPort());fe.BoundaryEdgesOn();fe.FeatureEdgesOn();fe.SetFeatureAngle(42);fe.ManifoldEdgesOff();fe.NonManifoldEdgesOff();fe.ColoringOff()
   em=vtk.vtkPolyDataMapper();em.SetInputConnection(fe.GetOutputPort());ea=vtk.vtkActor();ea.SetMapper(em);ea.GetProperty().SetColor(.16,.19,.21);ea.GetProperty().SetLineWidth(.85);ren.AddActor(ea)
 ren.ResetCamera();cam=ren.GetActiveCamera();center=(180,25,98);cam.SetFocalPoint(*center);cam.SetPosition(180+450,25-950,98+470);cam.SetViewUp(0,0,1);cam.ParallelProjectionOn();cam.SetParallelScale(153);ren.ResetCameraClippingRange()
 for position,intensity in [((-250,-450,650),.85),((420,200,450),.35)]:
  light=vtk.vtkLight();light.SetLightTypeToSceneLight();light.SetPosition(*position);light.SetFocalPoint(*center);light.SetIntensity(intensity);ren.AddLight(light)
 win.Render();f=vtk.vtkWindowToImageFilter();f.SetInput(win);f.SetInputBufferTypeToRGB();f.ReadFrontBufferOff();f.Update();img=f.GetOutput();w,h,_=img.GetDimensions();arr=vtk_to_numpy(img.GetPointData().GetScalars()).reshape(h,w,3)[::-1].copy();im=Image.fromarray(arr);bbox=ImageChops.difference(im,Image.new('RGB',im.size,'white')).getbbox()
 if not bbox:raise RuntimeError('empty render')
 pad=24;bx,by,br,bb=bbox;crop=(max(0,bx-pad),max(0,by-pad),min(w,br+pad),min(h,bb+pad));im=im.crop(crop);im.save(out/'machine-cad.png')
 pts={}
 for k in REQUIRED+('chute',):
  ren.SetWorldPoint(*( (360*.73,-11,70) if k=='a' else A[k]),1);ren.WorldToDisplay();px,py,_=ren.GetDisplayPoint();pts[k]=[px-crop[0],h-py-crop[1]]
 win.Finalize()
 (out/'machine-projection.json').write_text(json.dumps({'size':list(im.size),'anchors':pts,'source_family':'filling','render_parts':len(pieces),'camera':'orthographic (450,-950,470)','scope':'illustrative CAD surface rendering, no new functional components'},indent=2))
 return im.size,pts

def admit_r08(model):
 admit(model)
 original=json.loads((Path(__file__).resolve().parents[1]/'assets/r08-filling-model.json').read_text())
 if any(model.get(k)!=original.get(k) for k in ('family','length','rollers_requested','components')):raise ValueError('shaded example is bound to the exact R08 component geometry; author a new scene for other systems')

def draw_sheet(model,out):
 admit_r08(model);out=Path(out);size,pts=render_machine(out);W,H=1400,1060
 # Preserve original drawing topology; render in an overview, panel + separate shapes key.
 img64=base64.b64encode((out/'machine-cad.png').read_bytes()).decode();x0=35;y0=105;rw=1330;rh=rw*size[1]/size[0]
 # If needed, fit the drawing into its allocated height, without stretching.
 if rh>685:rh=685;rw=rh*size[0]/size[1];x0=(W-rw)/2
 body=rect(0,0,W,H,'white',0,'none',0)+txt(405,42,'هيكلة المحطة الآلية',35,True,True)+txt(405,78,'تعبئة عبوات الحبوب وغلقها وفرزها',27,True)
 body+=f'<image x="{x0}" y="{y0}" width="{rw}" height="{rh}" href="data:image/png;base64,{img64}" preserveAspectRatio="xMidYMid meet"/>'
 body+=group(panel(0,0),transform='translate(1000 18) scale(1.13)')
 # Labels outside the visible machine; anchors mapped from actual CAD camera.
 P={k:(x0+v[0]*rw/size[0],y0+v[1]*rh/size[1]) for k,v in pts.items()}
 # For each component use individually selected clear positions (fixed authored family).
 positions={'H':(-100,-15),'V':(-115,5),'A':(-35,-70),'B':(85,-66),'p':(-5,-55),'a':(-55,62),'b':(70,-58),'c':(95,8),'M1':(-65,65),'M2':(140,38)}
 # Render each code with a leader terminating on model projection; no wires implied.
 for k in REQUIRED:
  px,py=P[k];dx,dy=positions[k];lx,ly=px+dx,py+dy
  body+=group(tag(lx,ly,k,px,py),data_component=k)
 px,py=P['chute'];lx,ly=px-24,py+108;body+=line(px,py,lx,ly-16,'#25313a',1.6)+circle(px,py,2.6,'#25313a',0)+rect(lx-75,ly-24,150,33,'white',3,'none',0)+txt(lx,ly,'مجرى الرفض',23,True,True)
 body+=arrow(80,843,1320,843,'#426f66')+txt(130,824,'عبوات فارغة',23,True)+txt(405,824,'التعبئة',23,True)+txt(650,824,'تثبيت الغطاء',23,True)+txt(880,824,'الفحص',23,True)+txt(1260,824,'المراجعة',23,True)
 body+=line(45,865,1355,865,'#71828a',1.3)+txt(700,895,'أشكال المنفذات المتصدرة ـ دون توصيلات',25,True,True)
 for x,kind,ids,label in [(270,'contactor','KM1 / KM2','ملامسان'),(700,'relay','KV','مرحل'),(1130,'valve','dA / dB','موزعان هوائيان')]:body+=group(preactuator(x,970,kind,ids,label),data_detail={'KM1 / KM2':'KM1 KM2','KV':'KV','dA / dB':'dA dB'}[ids])
 # Footer outside component diagram is intentionally minimal. Keep text editable;
 # Chromium is the admitted print route for self-contained authored SVG.
 svg=f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Shaded structural view of R08 station with operator panel">{body}</svg>'
 (out/'structural.svg').write_text(svg,encoding='utf-8');return {'anchors':P,'image_rect':[x0,y0,rw,rh],'components':list(REQUIRED),'panel_status':'illustrative-not-wiring'}
def check_shaded(svg,model,png_bytes):
 import hashlib
 try:
  admit_r08(model);r=ET.fromstring(svg)
  ns='{http://www.w3.org/2000/svg}';items=list(r.iter());ids=[e.get('data-component') for e in items if e.get('data-component')]
  panels=[e for e in items if e.get('id')=='panel'];details=[e.get('data-detail') for e in items if e.get('data-detail')];images=[e for e in items if e.tag==ns+'image']
  if sorted(ids)!=sorted(REQUIRED):raise ValueError('studied component callouts missing or duplicated')
  if len(panels)!=1 or panels[0].get('data-status')!='illustrative-not-wiring':raise ValueError('qualified operator panel missing')
  if sorted(e.get('data-panel-control') for e in panels[0].iter() if e.get('data-panel-control'))!=sorted(PANEL_IDS):raise ValueError('panel controls incomplete')
  if set(details)!={'KM1 KM2','KV','dA dB'} or len(details)!=3:raise ValueError('actuator key incomplete')
  if len(images)!=1 or images[0].get('href')!='data:image/png;base64,'+base64.b64encode(png_bytes).decode():raise ValueError('missing or stale embedded CAD rendering')
  if not png_bytes.startswith(b'\x89PNG\r\n\x1a\n'):raise ValueError('not a PNG')
  for e in items:
   if e.tag.rsplit('}',1)[-1] in ('script','foreignObject','a'):raise ValueError('unexpected active element')
   if any(k.lower().startswith('on') for k in e.attrib):raise ValueError('event attribute')
  return {'pass':True,'render_sha256':hashlib.sha256(png_bytes).hexdigest(),'components':ids,'scope':'asset binding and component/panel presence only; visual review required'}
 except (ValueError,KeyError,TypeError,ET.ParseError,AttributeError) as e:return {'pass':False,'errors':[str(e)]}

if __name__=='__main__':
 import sys
 print(draw_sheet(json.loads(Path(sys.argv[1]).read_text()),Path(sys.argv[2])))
