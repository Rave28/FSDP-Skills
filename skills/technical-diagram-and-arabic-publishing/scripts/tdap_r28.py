"""R28 optional exact flat SVG leader readback and archive role checks.
No general SVG, anatomy, layout or electrical safety certification.
Only authored SVG from the restricted primitive profile is admitted.
"""
from fractions import Fraction
from pathlib import PurePosixPath
import hashlib, re, stat, zipfile, unicodedata
from defusedxml import ElementTree as ET
from visual_assets18 import inspect_svg

COL=re.compile(r'#[0-9a-fA-F]{6}\Z')
NUMBER=re.compile(r'[+-]?(?:[0-9]{1,8}(?:\.[0-9]{0,8})?|\.[0-9]{1,8})\Z')

def _svg_number(x):
    if not NUMBER.fullmatch(x):raise ValueError('unsupported SVG number')
    return Fraction(x)

def _lightness(c):
    if not COL.fullmatch(c):raise ValueError('explicit color required')
    return sum(w*int(c[i:i+2],16) for w,i in ((299,1),(587,3),(114,5)))/1000


def _dark(c):
    # Conservative scoped fixture rule, not a general contrast model.
    return bool(COL.fullmatch(c)) and _lightness(c)<=85


def verify_leader_targets(raw, expected, regions):
    """Read endpoints from the actual SVG, not the generator's coordinate record.
    Flat colored rect/circle target regions, dark visible line leaders, no layers,
    transforms, text or clipping. Expected region IDs are independently reviewed.
    Boundary/overlap/unsupported geometry -> explicit review, not guessed target.
    """
    inspect_svg(raw);root=ET.fromstring(raw)
    vx,vy,w,h=map(_svg_number,root.attrib['viewBox'].split())
    if vx or vy or not (0<w<=10000 and 0<h<=10000):raise ValueError('unsupported canvas')
    if set(root.attrib)-{'viewBox','width','height'}:raise ValueError('unsupported root attributes')
    for k in ('width','height'):
        if k in root.attrib and not 0<_svg_number(root.attrib[k])<=10000:raise ValueError('unsupported viewport')
    if not isinstance(regions,list) or not regions or len(regions)!=len(set(regions)) or not expected or set(regions)&set(expected):raise ValueError('invalid reviewed region/leader inventory')
    nodes={};order=[]
    for node in root:
        tag=node.tag.split('}')[-1];a=node.attrib;k=a.get('id')
        if tag not in ('rect','circle','line') or list(node) or not k or k in nodes:raise ValueError('unsupported or duplicate primitive')
        geom={'rect':{'x','y','width','height'},'circle':{'cx','cy','r'},'line':{'x1','y1','x2','y2'}}[tag]
        if set(a)-geom-{'id','fill','stroke','stroke-width'} or not geom<=set(a):raise ValueError('unsupported attribute/geometry')
        if not _dark(a.get('stroke','')) or not 0<_svg_number(a.get('stroke-width','1'))<=5:raise ValueError('unsupported stroke')
        v={g:_svg_number(a[g]) for g in geom}
        if tag!='line' and (not COL.fullmatch(a.get('fill','')) or _lightness(a['fill'])<185):raise ValueError('explicit colored region fill required')
        if tag=='rect':box=(v['x'],v['y'],v['x']+v['width'],v['y']+v['height']);ok=v['width']>0 and v['height']>0
        elif tag=='circle':box=(v['cx']-v['r'],v['cy']-v['r'],v['cx']+v['r'],v['cy']+v['r']);ok=v['r']>0
        else:box=(min(v['x1'],v['x2']),min(v['y1'],v['y2']),max(v['x1'],v['x2']),max(v['y1'],v['y2']));ok=(v['x1'],v['y1'])!=(v['x2'],v['y2'])
        if not ok or not (0<=box[0]<=box[2]<=w and 0<=box[1]<=box[3]<=h):raise ValueError('out of canvas or degenerate')
        nodes[k]=(tag,v,box);order.append(k)
    if set(nodes)!=set(regions)|set(expected):raise ValueError('unreviewed or missing primitive')
    if set(order[:len(regions)])!=set(regions) or any(nodes[k][0]=='line' for k in regions):raise ValueError('regions must precede leaders')
    # Enforce the declared disjoint region profile, including tangent boundaries.
    def overlaps(a,b):
        ta,va,ba=nodes[a];tb,vb,bb=nodes[b]
        if ta==tb=='rect':
            return ba[0]<=bb[2] and bb[0]<=ba[2] and ba[1]<=bb[3] and bb[1]<=ba[3]
        if ta==tb=='circle':
            return (va['cx']-vb['cx'])**2+(va['cy']-vb['cy'])**2<=(va['r']+vb['r'])**2
        if ta=='circle':va,vb,ba,bb=vb,va,bb,ba
        x=min(max(vb['cx'],ba[0]),ba[2]);y=min(max(vb['cy'],ba[1]),ba[3])
        return (x-vb['cx'])**2+(y-vb['cy'])**2<=vb['r']**2
    if any(overlaps(a,b) for i,a in enumerate(regions) for b in regions[i+1:]):raise ValueError('overlapping or touching regions')
    def inside(p,k):
        tag,v,b=nodes[k];x,y=p
        if tag=='rect':return b[0]<x<b[2] and b[1]<y<b[3]
        return (x-v['cx'])**2+(y-v['cy'])**2<v['r']**2
    def touches(p,k):
        tag,v,b=nodes[k];x,y=p
        if tag=='rect':return b[0]<=x<=b[2] and b[1]<=y<=b[3]
        return (x-v['cx'])**2+(y-v['cy'])**2<=v['r']**2
    read={}
    for k,t in expected.items():
        tag,v,_=nodes[k]
        if tag!='line' or t not in regions:raise ValueError('unknown leader or region')
        start=v['x1'],v['y1'];end=v['x2'],v['y2']
        hits=[a for a in regions if touches(end,a)]
        if hits!=[t] or not inside(end,t) or any(touches(start,a) for a in regions):raise ValueError('target mismatch or ambiguous endpoint: '+k)
        read[k]=t
    return {'targets':read,'svg_sha256':hashlib.sha256(raw).hexdigest(),'scope':'restricted primitive endpoint readback only; semantic and print review still required'}



def _archive_name(name):
    if not isinstance(name,str) or name != unicodedata.normalize('NFC',name) or any(unicodedata.category(c) in ('Cc','Cf','Cs') for c in name) or '\\' in name or ':' in name:raise ValueError('noncanonical archive path')
    parts=name.split('/')
    if any(not x or x in ('.','..') or x!=x.strip() or x.endswith('.') or re.fullmatch(r'(?i)(CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9])(?:\..*)?',x) for x in parts):raise ValueError('noncanonical archive path')
    return name.casefold()

def check_role_archive(path, approved, role):
    """Exact allowed-member and byte review screen. Does not infer semantic leakage.
    The allowlist is a separate reviewer input; do not generate from ZIP names alone.
    For learners, owner semantic records and solution metadata never qualify.
    """
    errors=[]
    allowed={'learner':{'learner_render','reviewed_public_asset','integrity_manifest'},'teacher':{'teacher_render','reviewed_public_asset','owner_semantics','integrity_manifest'},'owner':{'learner_render','teacher_render','reviewed_public_asset','owner_semantics','integrity_manifest'}}
    if role not in allowed or not isinstance(approved,dict) or not approved:return ['ROLE_SCHEMA']
    try:
        with zipfile.ZipFile(path) as z:
            infos=z.infolist();names=[i.filename for i in infos]
            if len(infos)>2000 or sum(i.file_size for i in infos)>256*1024*1024:return ['ARCHIVE_LIMIT']
            if len(names)!=len(set(names)):return ['ARCHIVE_DUPLICATE']
            if z.comment or any(i.comment or i.extra for i in infos):return ['ARCHIVE_METADATA']
            if any(i.flag_bits & 1 or i.orig_filename!=i.filename or stat.S_IFMT(i.external_attr>>16) not in (0,stat.S_IFREG) for i in infos):return ['ARCHIVE_PATH']
            try:keys=[_archive_name(n) for n in names]
            except ValueError:return ['ARCHIVE_PATH']
            ks=set(keys)
            if len(keys)!=len(ks) or any('/'.join(k.split('/')[:j]) in ks for k in keys for j in range(1,len(k.split('/')))):return ['ARCHIVE_PATH']
            if any(i.is_dir() or i.filename.startswith('/') or '..' in PurePosixPath(i.filename).parts or '\\' in i.filename or ':' in i.filename or stat.S_ISLNK(i.external_attr>>16) for i in infos):return ['ARCHIVE_PATH']
            errors.extend('UNAPPROVED_MEMBER:'+n for n in sorted(set(names)-set(approved)))
            errors.extend('MISSING_MEMBER:'+n for n in sorted(set(approved)-set(names)))
            for n in sorted(set(names)&set(approved)):
                row=approved[n]
                if row.get('role')!=role or row.get('surface') not in allowed[role]:errors.append('ROLE_OR_SURFACE:'+n)
                if row.get('reviewed') is not True:errors.append('REVIEW_REQUIRED:'+n)
                h=hashlib.sha256()
                with z.open(n) as f:
                    for chunk in iter(lambda:f.read(1024*1024),b''):h.update(chunk)
                if h.hexdigest()!=row.get('sha256'):errors.append('BYTES:'+n)
            if z.testzip() is not None:errors.append('ARCHIVE_CRC')
    except (OSError,ValueError,TypeError,AttributeError,RuntimeError,zipfile.BadZipFile):errors.append('ARCHIVE_OR_SCHEMA')
    return errors
