"""Compose trusted vector geometry with native HTML shaped labels for print.
Coordinates: untransformed SVG viewBox units, top-left label boxes.
Does not validate semantics, actual glyph direction, or text fit. Render and inspect.
"""
from html import escape
from xml.etree import ElementTree as ET
import re, math, json, argparse
from pathlib import Path
AR=re.compile(r'[\u0600-\u06ff\u0750-\u077f\u08a0-\u08ff\ufb50-\ufdff\ufe70-\ufeff]')
BIDI=re.compile(r'[\u202a-\u202e\u2066-\u2069\u200e\u200f\u061c]')
NS='http://www.w3.org/2000/svg'
ET.register_namespace('',NS)
class LabelError(ValueError):pass

def _root(svg):
    try:r=ET.fromstring(svg)
    except ET.ParseError as e:raise LabelError(str(e)) from e
    if r.tag!='{'+NS+'}svg': raise LabelError('SVG namespace required')
    try:x,y,w,h=map(float,r.attrib['viewBox'].split())
    except (KeyError,ValueError):raise LabelError('viewBox must contain four numbers')
    if x!=0 or y!=0 or not all(map(math.isfinite,(w,h))) or min(w,h)<=0:raise LabelError('positive zero-origin viewBox required')
    for e in r.iter():
        kind=e.tag.split('}')[-1]
        if kind in ('script','foreignObject','image','style','a'):raise LabelError('external/active or raster elements not accepted')
        if kind in ('text','tspan') and (AR.search(''.join(e.itertext())) or BIDI.search(''.join(e.itertext()))):raise LabelError('Arabic/bidi text belongs in HTML labels')
        for k,v in e.attrib.items():
            if k.lower().split('}')[-1].startswith('on') or (k.endswith('href') and not v.startswith('#')) or re.search(r'url\((?!\s*[\'\"]?#)',v):raise LabelError('nonlocal resource or active attribute')
    return r,w,h

def audit(svg,labels,width_mm):
    _,w,h=_root(svg)
    if not isinstance(width_mm,(int,float)) or not math.isfinite(width_mm) or width_mm<=0:raise LabelError('positive print width required')
    ids=set();rects=[]
    for l in labels:
        if not isinstance(l.get('id'),str) or not l['id'] or l['id'] in ids:raise LabelError('unique label id required')
        ids.add(l['id'])
        try:x,y,bw,bh=(float(l[k]) for k in ('x','y','w','h'))
        except (KeyError,ValueError,TypeError):raise LabelError('finite label box required')
        if not all(map(math.isfinite,(x,y,bw,bh))) or min(x,y)<0 or min(bw,bh)<=0 or x+bw>w+1e-7 or y+bh>h+1e-7:raise LabelError('label outside viewBox: '+l['id'])
        f=l.get('font_pt',10)
        if not isinstance(f,(int,float)) or not math.isfinite(f) or not 8<=f<=24:raise LabelError('font size 8..24 pt required')
        if l.get('align','center') not in ('center','left','right') or l.get('dir','rtl') not in ('rtl','ltr'):raise LabelError('explicit direction/alignment required')
        if not isinstance(l.get('segments'),list) or not l['segments']:raise LabelError('segments required')
        for s in l['segments']:
            t=s.get('text');d=s.get('dir')
            if not isinstance(t,str) or not t.strip() or d not in ('rtl','ltr') or BIDI.search(t) or '\n' in t:raise LabelError('single-line text and explicit direction required')
            if d=='ltr' and AR.search(t) or d=='rtl' and re.search(r'[A-Za-z0-9]',t):raise LabelError('split Arabic and technical tokens into separate directional segments')
        for old,ox,oy,ow,oh in rects:
            if max(x,ox)<min(x+bw,ox+ow)-1e-7 and max(y,oy)<min(y+bh,oy+oh)-1e-7:raise LabelError('overlapping label boxes: '+old+', '+l['id'])
        rects.append((l['id'],x,y,bw,bh))
    return {'viewbox':[w,h],'labels':len(labels),'width_mm':width_mm,'height_mm':h*width_mm/w,'scope':'declared boxes only; visual QA required'}

def compose(svg,labels,width_mm):
    m=audit(svg,labels,width_mm);r,w,h=_root(svg);scale=width_mm/w
    r.set('width',f'{width_mm:.4f}mm');r.set('height',f'{h*scale:.4f}mm');r.set('style','display:block;position:absolute;left:0;top:0;max-width:none;margin:0;font-family:DejaVu Sans,sans-serif')
    # Keep native Arabic shaping in HTML. Technical direction is never inherited from page RTL.
    out=[f'<div class="technical-figure" dir="ltr" style="position:relative;width:{width_mm:.4f}mm;height:{h*scale:.4f}mm;margin:2mm auto;break-inside:avoid;direction:ltr">',ET.tostring(r,encoding='unicode')]
    for l in labels:
        s=' '.join('<span style="display:inline-block;white-space:nowrap;unicode-bidi:isolate" dir="'+p['dir']+'">'+escape(p['text'])+'</span>' for p in l['segments'])
        x,y,bw,bh=[float(l[k])*scale for k in ('x','y','w','h')];f=l.get('font_pt',10)
        bg='background:#fff;' if l.get('background') else ''
        out.append(f'<div data-label="{escape(l["id"],quote=True)}" dir="{l.get("dir","rtl")}" style="position:absolute;left:{x:.4f}mm;top:{y:.4f}mm;width:{bw:.4f}mm;min-height:{bh:.4f}mm;box-sizing:border-box;display:block;text-align:{l.get("align","center")};font-family:Noto Naskh Arabic,Amiri,serif;font-size:{f}pt;line-height:1.18;{bg}">'+s+'</div>')
    return ''.join(out)+'</div>'

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('svg',type=Path);p.add_argument('labels',type=Path);p.add_argument('output',type=Path);p.add_argument('--width-mm',type=float,default=176);a=p.parse_args()
    svg=a.svg.read_text(encoding='utf-8');labels=json.loads(a.labels.read_text(encoding='utf-8'));a.output.write_text(compose(svg,labels,a.width_mm),encoding='utf-8');print(json.dumps(audit(svg,labels,a.width_mm),ensure_ascii=False))
