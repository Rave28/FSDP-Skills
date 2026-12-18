"""Measure shaped labels in a local Chromium render, not by character count.
Generated trusted geometry only; network requests denied. Actual final PDF still needs visual QA.
"""
import json,argparse,shutil
from pathlib import Path
from compose_figure import compose,audit

def compose_fitted(svg,labels,width_mm=178):
    return compose(svg,labels,width_mm).replace("line-height:1.18;", "line-height:1.7;padding-top:3px;")

def measure(svg,labels,width_mm=178,chromium=None):
    from playwright.sync_api import sync_playwright
    audit(svg,labels,width_mm);html='<!doctype html><meta charset="utf-8">'+compose_fitted(svg,labels,width_mm)
    exe=chromium or shutil.which('chromium') or shutil.which('chromium-browser')
    if not exe:raise RuntimeError('Local Chromium unavailable; do not claim text fit')
    with sync_playwright() as p:
        b=p.chromium.launch(executable_path=exe,headless=True,args=['--no-sandbox']);page=b.new_page(viewport={'width':1600,'height':1800});page.route('**/*',lambda route:route.abort());page.set_content(html,wait_until='load');page.evaluate('document.fonts.ready');
        sizes=page.evaluate('''(spec) => { const svg=document.querySelector('.technical-figure>svg'), box=svg.getBoundingClientRect(),scale=box.width/svg.viewBox.baseVal.width;
        return Array.from(document.querySelectorAll('[data-label]')).map(e=>{const s=spec.find(x=>x.id===e.dataset.label);const base=e.getBoundingClientRect();const allowed={left:base.left,right:base.left+s.w*scale,top:base.top,bottom:base.top+s.h*scale};const r=document.createRange();r.selectNodeContents(e);const rects=Array.from(r.getClientRects()).filter(x=>x.width>0&&x.height>0); const bounds=rects.length?{left:Math.min(...rects.map(x=>x.left)),right:Math.max(...rects.map(x=>x.right)),top:Math.min(...rects.map(x=>x.top)),bottom:Math.max(...rects.map(x=>x.bottom))}:null;
        return {id:e.dataset.label,allowed,bounds,overflow:!bounds||bounds.left<allowed.left-.8||bounds.right>allowed.right+.8||bounds.top<allowed.top-.8||bounds.bottom>allowed.bottom+.8,font:getComputedStyle(e).fontFamily};});}''',labels);version=b.version;b.close()
    return {'pass':not any(x['overflow'] for x in sizes),'engine':version,'labels':sizes,'scope':'shaped DOM ranges, isolated trusted composition; inspect final export for glyph direction and clipping'}

def place_labels(labels,width,height,obstacles=(),gap=0):
    """Finite candidate-box packing. Coordinates and physical measured sizes supplied.
    Complete search for the offered finite set; no font shrinking or hidden omissions.
    """
    def coll(a,b):x,y,w,h=a;u,v,W,H=b;return x<u+W+gap and u<x+w+gap and y<v+H+gap and v<y+h+gap
    if len(labels)>15 or any(len(l['candidates'])>20 for l in labels):raise ValueError('bounded placement exceeds supported size')
    if len({l['id'] for l in labels})!=len(labels):raise ValueError('duplicate label IDs')
    opts=[]
    for l in labels:
        w,h=l['w'],l['h'];cand=[(x,y,w,h) for x,y in l['candidates'] if w>0 and h>0 and x>=0 and y>=0 and x+w<=width and y+h<=height and not any(coll((x,y,w,h),o) for o in obstacles)]
        opts.append((l['id'],cand))
    opts.sort(key=lambda v:len(v[1]));chosen={}
    def rec(i):
        if i==len(opts):return True
        key,cs=opts[i]
        for r in cs:
            if not any(coll(r,t) for t in chosen.values()):
                chosen[key]=r
                if rec(i+1):return True
                del chosen[key]
        return False
    if not rec(0):raise ValueError('no simultaneous placement in offered candidates; expand canvas or split view')
    return {k:list(v[:2]) for k,v in chosen.items()}
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('svg',type=Path);p.add_argument('labels',type=Path);p.add_argument('--width-mm',type=float,default=178);a=p.parse_args();r=measure(a.svg.read_text(),json.loads(a.labels.read_text()),a.width_mm);print(json.dumps(r,ensure_ascii=False,indent=2));raise SystemExit(0 if r['pass'] else 1)
