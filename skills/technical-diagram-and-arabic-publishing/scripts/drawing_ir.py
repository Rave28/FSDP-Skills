"""Revision-bound typed view registry for TDAP. One system identity, separate view contracts.
This registry binds bytes and declared coverage; it is not a universal semantic verifier.
"""
import json,hashlib,re,xml.etree.ElementTree as ET
from pathlib import Path,PurePosixPath
from collections import Counter

def digest(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def inside(root,rel):
    if not isinstance(rel,str) or PurePosixPath(rel).is_absolute() or '..' in PurePosixPath(rel).parts or '\\' in rel:raise ValueError('unsafe relative path')
    root=Path(root).resolve();p=(root/rel).resolve()
    if not p.is_relative_to(root) or not p.is_file():raise ValueError('missing or outside root: '+rel)
    return p

def create(root,system_file,views):
    root=Path(root);s=inside(root,system_file);system=json.loads(s.read_text());known={x['id'] for x in system['components']}
    if len(known)!=len(system['components']):raise ValueError('duplicate component IDs')
    reg={'schema':'tdap-drawing-ir/2.0','system_id':system['system_id'],'source_revision_sha256':digest(s),'system_file':system_file,'views':[]}
    for v in views:
        if not set(v['component_ids'])<=known:raise ValueError('unknown component ID')
        entry=dict(v);entry['file_sha256']=digest(inside(root,v['file']));reg['views'].append(entry)
    validate(root,reg);return reg

def validate(root,reg):
    if reg['schema']!='tdap-drawing-ir/2.0':raise ValueError('unsupported registry')
    p=inside(root,reg['system_file']);s=json.loads(p.read_text());known={x['id'] for x in s['components']}
    if reg['system_id']!=s['system_id'] or reg['source_revision_sha256']!=digest(p) or len(known)!=len(s['components']):raise ValueError('stale source identity or duplicate IDs')
    ids=[];paths=[]
    for v in reg['views']:
        ids.append(v['id']);paths.append(v['file'])
        if v['kind'] not in ('industrial','side','functional','logic','contacts','exam','correction','exploded','label-proof','import') or v['audience'] not in ('student','teacher','public','developer'):raise ValueError('invalid view type/audience')
        if v['kind'] in ('correction','logic','contacts') and v.get('solution') and v['audience'] in ('student','public'):raise ValueError('solution view exposed to student/public')
        if v['kind']=='exam' and v['audience']!='student':raise ValueError('exam audience mismatch')
        if v['kind']=='correction' and v['audience']!='teacher':raise ValueError('correction audience mismatch')
        if len(set(v['component_ids']))!=len(v['component_ids']) or not set(v['component_ids'])<=known:raise ValueError('invalid component coverage')
        if digest(inside(root,v['file']))!=v['file_sha256']:raise ValueError('stale view bytes: '+v['id'])
    if len(set(ids))!=len(ids) or len(set(paths))!=len(paths):raise ValueError('duplicate view identity/path')
    return {'pass':True,'views':len(ids),'components':len(known),'scope':'byte binding, declared identity/coverage/audience; actual visibility/semantic equivalence requires view checks'}

# Small read-only import subset; deliberately does not render arbitrary Draw.io content.
def import_drawio(data):
    if isinstance(data,str):data=data.encode()
    if len(data)>1000000 or re.search(br'<!\s*(DOCTYPE|ENTITY)',data,re.I):raise ValueError('XML size/DTD refused')
    root=ET.fromstring(data)
    if root.tag=='mxfile':
        ds=root.findall('diagram')
        if len(ds)!=1 or len(ds[0])!=1 or ds[0][0].tag!='mxGraphModel':raise ValueError('only single-page uncompressed XML; compressed/multiple pages not silently discarded')
        root=ds[0][0]
    if root.tag!='mxGraphModel':raise ValueError('expected mxGraphModel')
    base=root.find('root')
    if base is None or any(e.tag!='mxCell' for e in base):raise ValueError('unsupported object/group wrappers')
    nodes=[];edges=[];ids=set()
    for cell in base:
        ident=cell.get('id')
        if not ident or ident in ids:raise ValueError('duplicate/missing cell ID')
        ids.add(ident);val=cell.get('value','')
        if '<' in val or '>' in val:raise ValueError('HTML labels unsupported; preserve manually or use a richer extractor')
        if cell.get('vertex')=='1':
            if cell.get('parent')!='1' or cell.get('style','').find('group')>=0:raise ValueError('nested containers unsupported')
            nodes.append({'id':ident,'label':val})
        elif cell.get('edge')=='1':
            if cell.get('parent')!='1':raise ValueError('nested edge unsupported')
            if 'endArrow=none' in cell.get('style','') or 'startArrow=' in cell.get('style','') and 'startArrow=none' not in cell.get('style',''):raise ValueError('unsupported edge direction')
            edges.append({'id':ident,'source':cell.get('source'),'target':cell.get('target'),'label':val})
        elif ident not in ('0','1'):raise ValueError('unclassified cell')
    if not nodes or any(e['source'] not in {n['id'] for n in nodes} or e['target'] not in {n['id'] for n in nodes} for e in edges):raise ValueError('edge without admitted endpoints')
    return {'source_sha256':hashlib.sha256(data).hexdigest(),'nodes':nodes,'edges':edges,'fidelity':{'preserved':['node IDs','plain labels','edge IDs','directed endpoint relationships'],'omitted':['style','absolute geometry'],'scope':'single-page uncompressed flat directed graph; not conversion of engineering symbols or electrical nets'}}

def redraw_chain(imported,width_mm=178):
    """Original orthogonal redraw for a directed simple chain, not arbitrary imported graph.
    Preserve every node and edge label; use native shaped HTML labels; refuse unsupported shape.
    """
    from html import escape
    from compose_figure import compose
    from text_fit import compose_fitted,measure
    nodes={n['id']:n['label'] for n in imported['nodes']};edges=imported['edges'];inc=Counter(e['target'] for e in edges);out=Counter(e['source'] for e in edges)
    roots=[k for k in nodes if inc[k]==0]
    if len(roots)!=1 or len(edges)!=len(nodes)-1 or len(nodes)>4 or any(v>1 for v in list(inc.values())+list(out.values())):raise ValueError('redraw supports 1..4-node simple chain only')
    order=[];labels=[];k=roots[0]
    while k not in order:
        order.append(k);e=next((e for e in edges if e['source']==k),None)
        if e is None:break
        k=e['target']
    if set(order)!=set(nodes):raise ValueError('disconnected/cyclic graph')
    # Put opaque labels outside connector strokes. Support only plain single-direction Arabic or Latin labels.
    def one(id,x,y,w,h,text):
        import re
        if not text.strip():return
        arabic=bool(re.search('[\u0600-\u06ff]',text))
        if arabic and re.search('[A-Za-z0-9]',text):raise ValueError('mixed imported label requires explicit segment declaration')
        labels.append({'id':id,'x':x,'y':y,'w':w,'h':h,'font_pt':11,'dir':'rtl' if arabic else 'ltr','segments':[{'dir':'rtl' if arabic else 'ltr','text':text}]})
    W=1000;H=122;gap=58;bw=(W-44-gap*(len(order)-1))/len(order);b='<defs><marker id="flow_arrow" markerWidth="7" markerHeight="7" refX="6" refY="3.5" orient="auto"><path d="M0 0 L7 3.5 L0 7 Z" fill="#111"/></marker></defs>'
    for i,k in enumerate(order):
        x=22+i*(bw+gap);b+=f'<rect x="{x}" y="47" width="{bw}" height="65" fill="#f4f4f4" stroke="#111" stroke-width="2"/>';one('node-'+k,x+4,52,bw-8,53,nodes[k])
        if i<len(order)-1:
            e=next(e for e in edges if e['source']==k);b+=f'<line x1="{x+bw}" y1="79" x2="{x+bw+gap}" y2="79" stroke="#111" stroke-width="2" marker-end="url(#flow_arrow)"/>';one('edge-'+e['id'],x+bw-34,0,gap+68,44,e['label'])
    s=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}">{b}</svg>';receipt=measure(s,labels,width_mm)
    if not receipt['pass']:raise ValueError('import redraw labels need a larger view or split')
    return compose_fitted(s,labels,width_mm),receipt
