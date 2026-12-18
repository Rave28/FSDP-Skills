"""R19 visual route adapter. Local inputs only; explicit purpose and provenance.
Does not authenticate licenses, judge pedagogy, or infer facts from pixels.
"""
from pathlib import Path
import math, re, json, hashlib
from visual_assets18 import local_file, render_asset, compose_panel
KINDS={'generated','documentary','schematic','clipart','exact','model3d'}
PURPOSES={'context','observation','explanation','measurement','topology','spatial'}
ALLOWED={'context':{'generated','clipart','schematic','documentary','model3d'},'observation':{'documentary'},'explanation':{'schematic','clipart','generated','documentary','model3d'},'measurement':{'exact'},'topology':{'exact'},'spatial':{'model3d','schematic'}}

def admit(root,record,role,purpose,visible_caption):
    k=record.get('kind')
    if k not in KINDS or purpose not in PURPOSES or k not in ALLOWED[purpose]:raise ValueError('representation does not establish purpose')
    if role not in {'learner','teacher','lesson'} or role not in record.get('allowed_roles',[]):raise ValueError('role denied')
    for key in ('id','source','license','semantic_scope'):
        if not isinstance(record.get(key),str) or not record[key].strip():raise ValueError('missing '+key)
    if not isinstance(visible_caption,str) or not visible_caption.strip():raise ValueError('visible caption required')
    if k=='documentary':
        if record.get('not_documentary') is not False or not record.get('source_locator'):raise ValueError('observed source evidence missing')
    elif record.get('not_documentary') is not True:raise ValueError('non-documentary provenance required')
    p=local_file(root,record['file'],record['sha256'])
    if 'master' in record:
        local_file(root,record['master'],record.get('master_sha256'))
    return {'id':record['id'],'kind':k,'purpose':purpose,'role':role,'file':str(p),'sha256':record['sha256'],'visible_caption':visible_caption,'semantic_review':'REQUIRED'}

def render_local(root,record,role,purpose,caption,*,width_px,printed_width_mm,mono=False,min_dpi=150):
    receipt=admit(root,record,role,purpose,caption)
    if record['kind'] in {'exact','model3d'}:raise ValueError('native vector or 3D route required')
    if not isinstance(printed_width_mm,(int,float)) or not math.isfinite(printed_width_mm) or printed_width_mm<=0:raise ValueError('invalid print size')
    if not isinstance(min_dpi,(int,float)) or not math.isfinite(min_dpi) or min_dpi<=0:raise ValueError('invalid DPI threshold')
    r=dict(record);r['class']='clipart' if r['kind']=='generated' else r['kind'];r.setdefault('description_ar',r['semantic_scope'])
    im=render_asset(root,r,role,width_px,mono)
    dpi=im.width*25.4/printed_width_mm
    if dpi+1e-9<min_dpi:raise ValueError('insufficient effective print resolution; recompose at smaller physical width or recover source')
    receipt.update({'pixels':list(im.size),'width_mm':printed_width_mm,'effective_dpi':dpi,'mono':mono})
    return im,receipt

def exact_print_route(root,record,role,caption,*,purpose,source_width_mm,placement_width_mm):
    rec=admit(root,record,role,purpose,caption)
    if record['kind']!='exact' or Path(rec['file']).suffix.lower()!='.svg':raise ValueError('native SVG required')
    for x in (source_width_mm,placement_width_mm):
        if not isinstance(x,(float,int)) or not math.isfinite(x) or x<=0:raise ValueError('positive physical width required')
    if purpose=='measurement' and abs(source_width_mm-placement_width_mm)>1e-7:raise ValueError('measurement scale changed')
    rec.update({'source_width_mm':source_width_mm,'placement_width_mm':placement_width_mm,'pdf_readback_required':purpose=='measurement'})
    return rec

def measure_unique_vector(pdf,page_index,stroke_rgb,*,vertical=True,color_tol=.002):
    """Read a unique line by its declared color and orientation; no length-based selection.
    Use only on author-controlled vector PDF. Reject ambiguity; caller checks intended length separately.
    """
    import fitz
    lines=[]
    with fitz.open(pdf) as doc:
        for dr in doc[page_index].get_drawings():
            col=dr.get('color')
            if not col or len(col)!=3 or max(abs(a-b) for a,b in zip(col,stroke_rgb))>color_tol:continue
            for it in dr['items']:
                if it[0]!='l':continue
                a,b=it[1:3];dx=b.x-a.x;dy=b.y-a.y
                if (abs(dx)<.02 if vertical else abs(dy)<.02) and math.hypot(dx,dy)>.1:lines.append((a,b))
    if len(lines)!=1:raise ValueError('measurement vector not uniquely identified')
    a,b=lines[0];return {'length_mm':math.hypot(b.x-a.x,b.y-a.y)*25.4/72,'a_pt':list(a),'b_pt':list(b),'pdf_sha256':hashlib.sha256(Path(pdf).read_bytes()).hexdigest(),'page_index':page_index}
