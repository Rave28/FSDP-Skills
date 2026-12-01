"""Compile an editable low-risk paper-kit packet, not CAD or fabrication approval."""
import csv, hashlib, io, json, re, sys
from pathlib import Path
from xml.sax.saxutils import escape, quoteattr

def sha(x):
    return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=True,allow_nan=False).encode()).hexdigest()

def ident(x):
    if not isinstance(x,str) or not re.fullmatch(r'[A-Za-z0-9_-]{1,64}',x):raise ValueError('invalid ID')
    return x

def text(x):
    if not isinstance(x,str) or not x.strip() or len(x)>500 or any(ord(c)<32 for c in x):raise ValueError('nonempty single-line text required')
    return x

def integer(x):
    if type(x) is not int:raise ValueError('integer millimetres required')
    return x

def index(xs):
    out={}
    if not isinstance(xs,list) or len(xs)>200:raise ValueError('bounded row list required')
    for x in xs:
        i=ident(x['id'])
        if i in out:raise ValueError('duplicate ID '+i)
        out[i]=x
    return out

def subset(xs, universe):
    if not isinstance(xs,list) or len(xs)!=len(set(xs)) or not set(xs)<=set(universe):raise ValueError('invalid or repeated reference')
    return set(xs)

def compile_plan(d):
    ident(d['design_id']);ident(d['revision']);parts=index(d['parts']);steps=index(d['steps']);checks=index(d['checks'])
    if not parts or not checks:raise ValueError('empty kit or inspection menu')
    boxes=[]; hashes={}
    for i,p in parts.items():
        ident(p['revision']);text(p['material']);text(p['label'])
        x,y,w,h=map(integer,p['rect_mm'])
        if min(w,h)<20 or x<10 or y<30 or x+w>192 or y+h>255:raise ValueError('outside declared A4 print area or undersize part')
        # A positive-area overlap is not a printable layout; require 2 mm between cuts.
        for a,b,c,e in boxes:
            if not (x+w+2<=a or a+c+2<=x or y+h+2<=b or b+e+2<=y):raise ValueError('overlapping or insufficiently separated outlines')
        boxes.append((x,y,w,h))
        if 'datum_from_bottom_mm' in p:
            datum=integer(p['datum_from_bottom_mm'])
            if datum<7 or datum>h-12:raise ValueError('datum outside part')
        if 'graduation' in p:
            g=p['graduation'];zero,span,step=(integer(g[k]) for k in ('zero_from_bottom_mm','range_mm','step_mm'))
            if zero<7 or span<=0 or step<5 or span%step or zero+span>h-12 or w<30:raise ValueError('graduation outside printable part or invalid tick spacing')
        # Full part binding is deliberately conservative, including layout. A changed drawing
        # is not grounds for automatic reuse of a printed physical inspection.
        hashes[i]=sha(p)
    fit=d.get('fit_pairs',[]);seen=set()
    if not isinstance(fit,list) or len(fit)>200:raise ValueError('bounded fit pairs required')
    for f in fit:
        c,i=f['carrier'],f['insert']
        if c==i or c not in parts or i not in parts or (c,i) in seen or f['alignment']!='BOTTOM_ALIGNED':raise ValueError('invalid declared fit pair')
        seen.add((c,i));pc,pi=parts[c],parts[i]
        if pi['rect_mm'][2]>pc['rect_mm'][2] or pi['rect_mm'][3]>pc['rect_mm'][3] or pc.get('datum_from_bottom_mm')!=pi.get('graduation',{}).get('zero_from_bottom_mm') or 'datum_from_bottom_mm' not in pc:raise ValueError('nominal planar fit or datum alignment not established')
    installed=set(); traces=[]
    for sid,s in steps.items():
        i=s['part'];text(s['instruction']);a=subset(s['present'],parts);b=subset(s['absent'],parts)
        if i not in parts or a&b or not a<=installed or b&installed:raise ValueError('step guard not met: '+sid)
        if s['action']=='install' and i not in installed:installed.add(i)
        elif s['action']=='remove' and i in installed:installed.remove(i)
        else:raise ValueError('invalid state transition: '+sid)
        traces.append({'step':sid,'installed':sorted(installed)})
    if installed!=subset(d['goal'],parts):raise ValueError('goal not reached')
    check_out={}
    for i,c in checks.items():
        text(c['criterion']);deps=subset(c['depends_on'],parts)
        if not deps or not deps<=installed:raise ValueError('check has no installed dependencies')
        relevant_steps=[s for s in steps.values() if ({s['part']}|set(s['present'])|set(s['absent']))&deps]
        check_out[i]={'signature':sha({'check':c,'parts':{k:hashes[k] for k in sorted(deps)},'steps':relevant_steps,'fit_pairs':[f for f in fit if {f['carrier'],f['insert']}&deps]}),'depends_on':sorted(deps),'criterion':c['criterion']}
    return {'status':'DECLARED_LAYOUT_AND_SEQUENCE_CHECKED','design_id':d['design_id'],'revision':d['revision'],'design_sha256':sha(d),'part_signatures':hashes,'checks':check_out,'trace':traces,'nominal_fit_pairs':fit,'scope':'Declared integer-mm flat paper layout and serialized operations only. As-built fit, calibration and physical safety not established.'}

def revision_diff(a,b):
    x,y=compile_plan(a),compile_plan(b)
    if x['design_id']!=y['design_id']:raise ValueError('different design identity')
    if x['revision']==y['revision'] and x['design_sha256']!=y['design_sha256']:raise ValueError('design revision reused')
    pa,pb=index(a['parts']),index(b['parts'])
    for k in pa.keys()&pb.keys():
        if pa[k]!=pb[k] and pa[k]['revision']==pb[k]['revision']:raise ValueError('part revision reused: '+k)
    changed=sorted(k for k in pb if x['part_signatures'].get(k)!=y['part_signatures'][k])
    re=sorted(k for k in y['checks'] if x['checks'].get(k)!=y['checks'][k])
    return {'from_revision':a['revision'],'to_revision':b['revision'],'changed_parts':changed,'removed_parts':sorted(pa.keys()-pb.keys()),'reinspect':re,'removed_checks':sorted(x['checks'].keys()-y['checks'].keys()),'retainable_checks':sorted(y['checks'].keys()-set(re)),'qualification':'Retainability is conditional on complete dependencies, unchanged as-built serial/configuration, valid evidence and physical review; not automatic acceptance.'}

def svg(d):
    # mm-native SVG, not a promise about the scale of a printer or material.
    rows=['<svg xmlns="http://www.w3.org/2000/svg" width="210mm" height="297mm" viewBox="0 0 210 297">','<rect width="210" height="297" fill="white"/>','<g font-family="DejaVu Sans, sans-serif" fill="#172b36">',f'<text x="12" y="12" font-size="6" font-weight="bold">Paper observation kit | {escape(d["revision"])}</text>','<text x="12" y="20" font-size="3.2">SYNTHETIC MOCKUP - not a calibrated instrument or field installation</text>','<text x="12" y="25" font-size="3.2">Print actual size. Check both 100 mm references and each part before use.</text>']
    for p in d['parts']:
        x,y,w,h=p['rect_mm'];label=escape(p['label']);i=p['id'];rev=p['revision']
        rows += [f'<g id={quoteattr(i)} data-part-revision={quoteattr(rev)}>',f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#f4f7f8" stroke="#172b36" stroke-width="0.25"/>',f'<text x="{x+2}" y="{y+5}" font-size="3" font-weight="bold">{escape(i)} / {escape(rev)}</text>',f'<text x="{x+2}" y="{y+9}" font-size="2.6">{w} x {h} mm</text>']
        if 'graduation' in p:
            g=p['graduation'];bottom=y+h-g['zero_from_bottom_mm'];span=g['range_mm'];step=g['step_mm'];xx=x+7
            rows.append(f'<path d="M{xx} {bottom}V{bottom-span}" fill="none" stroke="#172b36" stroke-width="0.3"/>')
            for t in range(0,span+1,step):
                yy=bottom-t;rows.extend([f'<line x1="{xx}" y1="{yy}" x2="{xx+5}" y2="{yy}" stroke="#172b36" stroke-width="0.25" data-tick-mm="{t}"/>',f'<text x="{xx+7}" y="{yy+1}" font-size="2.7">{t}</text>'])
        else:
            # Use title in a wrapped line, leave large blank area for writable ID/reference.
            rows.append(f'<text x="{x+2}" y="{y+15}" font-size="3">{label}</text>')
        if 'datum_from_bottom_mm' in p:
            yy=y+h-p['datum_from_bottom_mm'];rows.extend([f'<line x1="{x+2}" x2="{x+w-2}" y1="{yy}" y2="{yy}" stroke="#47745a" stroke-dasharray="1 1" stroke-width="0.4" data-datum-from-bottom-mm="{p["datum_from_bottom_mm"]}"/>',f'<text x="{x+2}" y="{yy-2}" font-size="2.7">ZERO DATUM</text>'])
        rows.append('</g>')
    rows+=['<text x="12" y="271" font-size="3.4" font-weight="bold">Print verification: endpoints must be 100 mm apart</text>','<path d="M15 278H115M15 274V282M115 274V282" stroke="#172b36" stroke-width="0.4" fill="none" id="print-reference"/>','<text x="15" y="287" font-size="3">0</text><text x="108" y="287" font-size="3">100 mm</text>', '<path d="M198 155V255M194 155H202M194 255H202" stroke="#172b36" stroke-width="0.4" fill="none" id="print-reference-y"/>','<text transform="translate(204 205) rotate(-90)" text-anchor="middle" font-size="3">100 mm</text>','</g></svg>']
    return '\n'.join(rows)+'\n'

def csv_text(header,rows):
    f=io.StringIO(newline='');w=csv.writer(f,lineterminator='\n');w.writerow(header);w.writerows(rows);return f.getvalue()

def write_packet(d,out):
    m=compile_plan(d);out=Path(out);out.mkdir(parents=True,exist_ok=False)
    files={'design.json':json.dumps(d,indent=2,sort_keys=True)+'\n','design_manifest.json':json.dumps(m,indent=2,sort_keys=True)+'\n','template.svg':svg(d),'PARTS.csv':csv_text(['part_id','revision','material','width_mm','height_mm','signature'],[[p['id'],p['revision'],p['material'],p['rect_mm'][2],p['rect_mm'][3],m['part_signatures'][p['id']]] for p in d['parts']]),'INSPECTION.csv':csv_text(['check_id','signature','criterion','as_built_serial','observed_at','evidence_locator','result'],[[k,v['signature'],v['criterion'],'','','',''] for k,v in m['checks'].items()]),'ASSEMBLY.md':'# '+d['design_id']+' / '+d['revision']+'\n\nSYNTHETIC low-risk tabletop paper mockup only. Not fabricated or calibrated. Use ordinary paper and removable craft clips; no field installation. Print actual size, measure both reference axes and inspect material/fit/datum before making a claim. If fit or scale fails, stop and revise. Do not use the template as a physical standard.\n\n'+'\n'.join(f'{i}. {s["instruction"]} ({s["id"]}; {s["part"]})' for i,s in enumerate(d['steps'],1))+'\n\nComplete INSPECTION.csv using actual evidence. After component, seating, material or procedure change, compare configurations and repeat affected checks.\n'}
    for k,v in files.items():(out/k).write_text(v,encoding='utf-8')
    return m

if __name__=='__main__':
    if len(sys.argv)!=4:raise SystemExit('build_packet.py build PLAN.json OUTDIR | diff OLD.json NEW.json')
    a=json.loads(Path(sys.argv[2]).read_text());r=write_packet(a,sys.argv[3]) if sys.argv[1]=='build' else revision_diff(a,json.loads(Path(sys.argv[3]).read_text())) if sys.argv[1]=='diff' else None
    if r is None:raise SystemExit('unknown mode')
    print(json.dumps(r,indent=2,sort_keys=True))
