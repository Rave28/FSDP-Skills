"""Bounded local educational visual asset compositor. No network or arbitrary SVG scripts.
Verify declared metadata, paths, digests, role, label fit and physical fit; does not certify semantics/licensing.
"""
from pathlib import Path
from io import BytesIO
import hashlib, json, math, re, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageOps, features
from defusedxml import ElementTree as ET
import cairosvg

SVG_TAGS={'svg','title','desc','defs','linearGradient','radialGradient','stop','marker','pattern','g','path','ellipse','circle','rect','line','polyline','polygon','clipPath'}
ROLES={'learner','teacher','lesson'}
CLASSES={'clipart','schematic','documentary','exact'}
SVG_NS='http://www.w3.org/2000/svg'

def sha(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def local_file(root,name,expected):
    root=Path(root).resolve(); p=(root/name).resolve()
    if Path(name).is_absolute() or not p.is_relative_to(root) or not p.is_file(): raise ValueError('local path required')
    if p.stat().st_size>20_000_000: raise ValueError('file exceeds bounded renderer limit')
    if not isinstance(expected,str) or not re.fullmatch(r'[0-9a-f]{64}',expected) or sha(p)!=expected: raise ValueError('digest mismatch')
    return p

def inspect_svg(raw):
    if len(raw)>2_000_000: raise ValueError('SVG too large')
    root=ET.fromstring(raw)
    if root.tag!='{'+SVG_NS+'}svg': raise ValueError('SVG required')
    if 'viewBox' not in root.attrib: raise ValueError('explicit viewBox required')
    vb=[float(v) for v in root.attrib['viewBox'].split()]
    if len(vb)!=4 or not all(math.isfinite(v) for v in vb) or vb[0]!=0 or vb[1]!=0 or not(0<vb[2]<=10000 and 0<vb[3]<=10000): raise ValueError('unsupported canvas')
    for node in root.iter():
        if not node.tag.startswith('{'+SVG_NS+'}') or node.tag.split('}')[-1] not in SVG_TAGS: raise ValueError('unsupported SVG element')
        for k,v in node.attrib.items():
            key=k.split('}')[-1].lower()
            if key.startswith('on') or key in {'href','style','src'} or 'javascript:' in v.lower(): raise ValueError('active/external SVG attribute')
            if 'url(' in v.lower() and not re.fullmatch(r'url\(#[A-Za-z0-9_-]+\)',v): raise ValueError('external SVG reference')
    return tuple(vb[2:])

def fit_size(w,h,bw,bh):
    if not all(isinstance(n,(float,int)) and math.isfinite(n) and n>0 for n in [w,h,bw,bh]): raise ValueError('positive finite dimensions required')
    s=min(bw/w,bh/h);return max(1,round(w*s)),max(1,round(h*s))

def font_path():
    if not features.check('raqm'): raise RuntimeError('Arabic shaping engine unavailable')
    p=subprocess.check_output(['fc-match','-f','%{file}','Noto Naskh Arabic'],text=True).strip()
    if not Path(p).is_file(): raise RuntimeError('Arabic font unavailable')
    return p

def validate_record(record,role):
    if role not in ROLES or role not in record.get('allowed_roles',[]): raise ValueError('role denied')
    if record.get('class') not in CLASSES: raise ValueError('unknown visual class')
    for k in ('id','source','license','description_ar','semantic_scope'):
        if not isinstance(record.get(k),str) or not record[k].strip(): raise ValueError('missing '+k)
    if record['class']=='documentary' and (record.get('not_documentary') is not False or not record.get('source_locator')): raise ValueError('documentary provenance missing')
    if record['class'] in {'schematic','clipart'} and record.get('not_documentary') is not True: raise ValueError('illustrative status must be explicit')
    # Exact scale and circuits are handled by existing TDAP native routes, not this resize compositor.
    if record['class']=='exact': raise ValueError('use native exact-geometry / logic route')

def render_asset(root,record,role,width_px=1600,mono=False):
    validate_record(record,role)
    if not isinstance(width_px,int) or not 1<=width_px<=6000: raise ValueError('bounded width')
    p=local_file(root,record['file'],record['sha256']); w,h=record['canvas']
    if not all(isinstance(v,int) and 1<=v<=10000 for v in (w,h)) or w*h>24_000_000: raise ValueError('bounded source canvas')
    H=round(width_px*h/w)
    if not 1<=H<=6000 or width_px*H>24_000_000: raise ValueError('bounded raster canvas')
    if p.suffix.lower()=='.svg':
        if inspect_svg(p.read_bytes())!=(w,h): raise ValueError('canvas mismatch')
        im=Image.open(BytesIO(cairosvg.svg2png(bytestring=p.read_bytes(),output_width=width_px,output_height=H,unsafe=False))).convert('RGBA')
    elif p.suffix.lower() in {'.png','.jpg','.jpeg'}:
        with Image.open(p) as orig:
            if orig.width*orig.height>24_000_000: raise ValueError('source raster too large')
            orig=ImageOps.exif_transpose(orig)
            if orig.size!=(w,h): raise ValueError('canvas mismatch')
            if width_px>w or H>h: raise ValueError('refuse invented raster detail / upsampling')
            im=orig.convert('RGBA').resize((width_px,H),Image.Resampling.LANCZOS)
    else: raise ValueError('unsupported media')
    if record.get('label_file'):
        labels=json.loads(local_file(root,record['label_file'],record['label_sha256']).read_text())
        scale=width_px/w; d=ImageDraw.Draw(im); fp=font_path() if labels else None; boxes=[]
        for L in labels:
            x,y,bw,bh=L['box']; t=L['text']; size=L['font_size']; direction=L.get('direction','rtl')
            if not all(math.isfinite(v) for v in (x,y,bw,bh,size)) or x<0 or y<0 or min(bw,bh,size)<=0 or x+bw>w or y+bh>h: raise ValueError('label bounds')
            if direction not in ('rtl','ltr'): raise ValueError('label direction')
            if any(x<X+W and X<x+bw and y<Y+HH and Y<y+bh for X,Y,W,HH in boxes): raise ValueError('label box overlap')
            boxes.append((x,y,bw,bh)); f=ImageFont.truetype(fp,max(1,round(size*scale)))
            bounds=d.textbbox((0,0),t,font=f,direction=direction)
            tw,th=bounds[2]-bounds[0],bounds[3]-bounds[1]
            if tw>bw*scale-3 or th>bh*scale-3: raise ValueError('shaped label does not fit: '+t)
            pos=(round((x+bw/2)*scale-(bounds[2]+bounds[0])/2),round((y+bh/2)*scale-(bounds[3]+bounds[1])/2))
            d.text(pos,t,font=f,direction=direction,fill='#182933')
    if mono:
        # Explicit white print background, preserve contrast geometry. Do not auto-threshold away detail.
        bg=Image.new('RGBA',im.size,'white');bg.alpha_composite(im);return ImageOps.grayscale(bg.convert('RGB')).convert('RGB')
    return im

def compose_panel(root,items,role,canvas,mono=False):
    """Place assets by aspect-preserving contain, no crop, no implicit scaling of exact geometry.
    Each item {'record': ..., 'box': [x,y,w,h]}; boxes disjoint, in pixels. No layout inference.
    """
    W,H=canvas
    if not all(isinstance(v,int) and 1<=v<=6000 for v in (W,H)) or W*H>24_000_000: raise ValueError('bounded panel')
    panel=Image.new('RGBA',canvas,'white'); occupied=[]; receipts=[]
    for item in items:
        x,y,bw,bh=item['box'];r=item['record']
        if not all(isinstance(n,int) for n in (x,y,bw,bh)) or x<0 or y<0 or bw<=0 or bh<=0 or x+bw>W or y+bh>H: raise ValueError('panel bounds')
        if any(x<X+WW and X<x+bw and y<Y+HH and Y<y+bh for X,Y,WW,HH in occupied): raise ValueError('panel overlap')
        occupied.append((x,y,bw,bh));w,h=r['canvas'];pw,ph=fit_size(w,h,bw,bh)
        if Path(r['file']).suffix.lower()!='.svg' and pw>w: pw,ph=w,h
        img=render_asset(root,r,role,pw,mono=mono).convert('RGBA')
        # Rounding in two stages can differ by one pixel; shrink only if needed.
        if img.width>bw or img.height>bh:img.thumbnail((bw,bh),Image.Resampling.LANCZOS)
        px=x+(bw-img.width)//2;py=y+(bh-img.height)//2;panel.alpha_composite(img,(px,py))
        receipts.append({'id':r['id'],'sha256':r['sha256'],'box':[x,y,bw,bh],'actual':[px,py,img.width,img.height],'source':r['source'],'license':r['license']})
    return (ImageOps.grayscale(panel.convert('RGB')).convert('RGB') if mono else panel.convert('RGB')),receipts

if __name__=='__main__':
    import argparse
    a=argparse.ArgumentParser();a.add_argument('registry',type=Path);a.add_argument('out',type=Path);a.add_argument('--role',choices=sorted(ROLES),default='lesson');args=a.parse_args()
    args.out.mkdir(parents=True,exist_ok=True)
    registry=json.loads(args.registry.read_text())
    for r in registry['assets']:
        width=2000 if r['class']=='schematic' else 960
        if Path(r['file']).suffix.lower()!='.svg':width=min(width,r['canvas'][0])
        for mono in (False,True):
            im=render_asset(args.registry.parent,r,args.role,width,mono)
            im.save(args.out/(r['id']+('_mono' if mono else '_color')+'.png'))
