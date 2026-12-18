"""Small reusable geometric scene builder for declared box/cylinder components.
No interpretation of text, no fabrication or safety claim. Optional trimesh and VTK.
"""
import math,re,json
from pathlib import Path

def checked_parts(spec):
    if spec.get('units')!='mm' or not isinstance(spec.get('parts'),list) or not 1<=len(spec['parts'])<=120:raise ValueError('bounded mm scene required')
    seen=set()
    def numbers(v,n,positive=False):return isinstance(v,list) and len(v)==n and all(type(x) in (int,float) and math.isfinite(x) and abs(x)<=10000 and (not positive or x>0) for x in v)
    for p in spec['parts']:
        ident=p.get('id','')
        if not isinstance(ident,str) or not re.fullmatch(r'[A-Za-z0-9_-]{1,60}',ident) or ident in seen:raise ValueError('component identity')
        seen.add(ident)
        if not numbers(p.get('position'),3) or not re.fullmatch(r'#[0-9a-fA-F]{6}',p.get('color','')):raise ValueError('component position/color')
        if p.get('shape')=='box':
            if not numbers(p.get('size'),3,True):raise ValueError('box sizes')
        elif p.get('shape')=='cylinder':
            if not numbers([p.get('radius'),p.get('height')],2,True) or p.get('axis') not in {'x','y','z'}:raise ValueError('cylinder sizes/axis')
        else:raise ValueError('unsupported primitive')
    return spec['parts']

def build_scene(spec):
    import trimesh
    scene=trimesh.Scene()
    for p in checked_parts(spec):
        if p['shape']=='box':mesh=trimesh.creation.box(extents=p['size'])
        else:
            mesh=trimesh.creation.cylinder(radius=p['radius'],height=p['height'],sections=24)
            if p['axis']!='z':mesh.apply_transform(trimesh.transformations.rotation_matrix(math.pi/2,[1,0,0] if p['axis']=='y' else [0,1,0]))
        mesh.apply_translation(p['position']);rgba=tuple(int(p['color'][i:i+2],16) for i in (1,3,5))+(255,);mesh.visual.face_colors=rgba
        if not mesh.is_watertight:raise ValueError('primitive mesh invalid')
        scene.add_geometry(mesh,node_name=p['id'],geom_name=p['id'])
    return scene

def export_glb(spec,out):
    """Source in mm; glTF coordinates in metres."""
    scene=build_scene(spec);scene.apply_scale(0.001);Path(out).write_bytes(scene.export(file_type="glb"))

def verify_scene(spec,glb):
    import trimesh,numpy as np
    want=build_scene(spec);actual=trimesh.load(glb,force='scene')
    if set(want.geometry)!=set(actual.geometry):raise ValueError('mesh component identities differ')
    # Actual world-space bounds for both; baked mesh identity plus graph transform.
    def bounds(s):
        ans={}
        for node in s.graph.nodes_geometry:
            mat,geo=s.graph[node];m=s.geometry[geo].copy();m.apply_transform(mat);ans[geo]=m.bounds
        return ans
    w,a=bounds(want),{k:v*1000 for k,v in bounds(actual).items()}
    if set(w)!=set(a) or not all(np.allclose(w[k],a[k],atol=1e-3,rtol=0) for k in w):raise ValueError('component bounds differ')
    return {'components':len(w),'bounds_mm':{k:v.tolist() for k,v in a.items()},'scope':'identities and world-space primitive bounds only, not manufacturing validation'}

def render_scene(spec,out,view,labels=(),size=(1500,950)):
    import numpy as np,vtk
    from vtk.util.numpy_support import vtk_to_numpy
    from PIL import Image,ImageDraw,ImageFont
    parts=checked_parts(spec); scene=build_scene(spec);camdir=np.asarray(view,dtype=float)
    if camdir.shape!=(3,) or not np.all(np.isfinite(camdir)) or np.linalg.norm(camdir)==0 or np.linalg.norm(camdir[:2])==0:raise ValueError('nonvertical finite camera direction required')
    camdir/=np.linalg.norm(camdir);W,H=size
    if type(W)!=int or type(H)!=int or not (400<=W<=3000 and 400<=H<=3000):raise ValueError('bounded raster')
    ren=vtk.vtkRenderer();ren.SetBackground(.96,.975,.98);win=vtk.vtkRenderWindow();win.SetOffScreenRendering(1);win.SetSize(W,H);win.SetMultiSamples(8);win.AddRenderer(ren)
    for p in parts:
        m=scene.geometry[p['id']];pts=vtk.vtkPoints();pts.SetNumberOfPoints(len(m.vertices))
        for i,v in enumerate(m.vertices):pts.SetPoint(i,*map(float,v))
        cells=vtk.vtkCellArray()
        for tri in m.faces:
            cells.InsertNextCell(3)
            for i in tri:cells.InsertCellPoint(int(i))
        pd=vtk.vtkPolyData();pd.SetPoints(pts);pd.SetPolys(cells);normal=vtk.vtkPolyDataNormals();normal.SetInputData(pd);normal.SetFeatureAngle(50);normal.ConsistencyOn();normal.SplittingOn();mp=vtk.vtkPolyDataMapper();mp.SetInputConnection(normal.GetOutputPort());actor=vtk.vtkActor();actor.SetMapper(mp);actor.GetProperty().SetColor(*(int(p['color'][i:i+2],16)/255 for i in (1,3,5)));actor.GetProperty().SetAmbient(.3);actor.GetProperty().SetDiffuse(.72);ren.AddActor(actor)
    center=scene.bounds.mean(0);d=float(np.linalg.norm(scene.extents));cam=ren.GetActiveCamera();cam.SetFocalPoint(*center);cam.SetPosition(*(center+camdir*d*3));cam.SetViewUp(0,0,1);cam.ParallelProjectionOn();cam.SetParallelScale(d*.62*max(1,H/W));ren.ResetCameraClippingRange();win.Render()
    f=vtk.vtkWindowToImageFilter();f.SetInput(win);f.ReadFrontBufferOff();f.Update();a=vtk_to_numpy(f.GetOutput().GetPointData().GetScalars()).reshape(H,W,3)[::-1].copy();im=Image.fromarray(a);dr=ImageDraw.Draw(im);font=ImageFont.truetype('DejaVuSans-Bold.ttf',28);anchors=[];used=[]
    for L in labels:
        ident=L['id'];part=next((p for p in parts if p['id']==ident),None)
        if not part:raise ValueError('label not bound to model')
        x,y=L['pixel'];text=L['text'];rr=26
        if not isinstance(text,str) or not re.fullmatch(r'[A-Za-z0-9]{1,3}',text) or not (rr<=x<=W-rr and rr<=y<=H-rr):raise ValueError('label bounds/text')
        if any(math.hypot(x-X,y-Y)<2*rr+8 for X,Y in used):raise ValueError('label overlap')
        used.append((x,y));ren.SetWorldPoint(*part['position'],1);ren.WorldToDisplay();px,py,_=ren.GetDisplayPoint();py=H-py;dr.line((px,py,x,y),fill='#304652',width=3);dr.ellipse((x-rr,y-rr,x+rr,y+rr),fill='white',outline='#304652',width=3);dr.text((x,y),text,fill='#304652',font=font,anchor='mm');anchors.append({'id':ident,'projected_center':[px,py],'label':[x,y]})
    out=Path(out);out.parent.mkdir(parents=True,exist_ok=True);im.save(out);win.Finalize();return {'image':str(out),'size':[W,H],'camera':list(map(float,camdir)),'anchors':anchors,'scope':'actual depth-buffered projection; inspect visibility, labels, geometry and meaning manually'}
