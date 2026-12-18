"""Bound final archive and limited actual PDF numbered-callout readback.
Use on known authored artifacts only. No general anatomy or visibility oracle.
"""
import hashlib, json, math, zipfile
from pathlib import Path
from tdap_r28 import check_role_archive


def digest(x):return hashlib.sha256(json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False).encode('utf-8')).hexdigest()
def _hash(p):
    h=hashlib.sha256()
    with Path(p).open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
    return h.hexdigest()
def _text(x):return isinstance(x,str) and bool(x.strip())


def check_bound_archive(path,approved,role,review,pin):
    """Whole-container review and member allowlist from independently retained receipt.
    Does not certify content safety or review authenticity. For printable PDF members
    require genuine readable PDF; assets/metadata need separate semantic review.
    """
    errors=check_role_archive(path,approved,role)
    try:
        p=Path(path)
        if not p.is_file() or p.stat().st_size>256*1024*1024:return ['ARCHIVE_LIMIT']
        if digest(review)!=pin:errors.append('ARCHIVE_REVIEW_PIN')
        if review['archive_sha256']!=_hash(p):errors.append('ARCHIVE_BYTES')
        if review['members_sha256']!=digest(approved):errors.append('ARCHIVE_MEMBER_PIN')
        if review['role']!=role or not _text(review['review_ref']) or not _text(review['scope']):errors.append('ARCHIVE_REVIEW_REQUIRED')
        if errors:return list(dict.fromkeys(errors))
        import fitz
        with zipfile.ZipFile(p) as z:
            for name,row in approved.items():
                if row['surface'] not in ('learner_render','teacher_render'):continue
                if Path(name).suffix.lower()!='.pdf':errors.append('ARCHIVE_RENDER_FORMAT:'+name);continue
                with fitz.open(stream=z.read(name),filetype='pdf') as d:
                    if not d.is_pdf or d.needs_pass or d.is_repaired or d.page_count<1:errors.append('ARCHIVE_RENDER_FORMAT:'+name)
                    elif role=='learner' and (d.embfile_count() or d.get_ocgs() or any(pg.first_annot or pg.first_widget or pg.get_links() for pg in d)):errors.append('ARCHIVE_PDF_COMPLEX_SURFACE:'+name)
    except (OSError,KeyError,TypeError,ValueError,RuntimeError,AttributeError,ImportError,zipfile.BadZipFile):errors.append('ARCHIVE_SCHEMA_OR_FORMAT')
    return list(dict.fromkeys(errors))


def verify_pdf_callouts(path,profile,expected_sha256,profile_pin):
    """Read actual line chains and printed labels in an admitted vector PDF panel.
    Independent page-space anchors are reviewed, not inferred from the candidate
    leader locations. Restricted unique color/width, solid visible stroke records,
    oriented line chains, numeric labels. Layout/occlusion/semantic/print review
    still mandatory; reject uncertain geometry. New layout requires new review.
    """
    import fitz
    p=Path(path)
    if p.stat().st_size>128*1024*1024 or _hash(p)!=expected_sha256 or digest(profile)!=profile_pin:raise ValueError('stale PDF or anchor profile')
    def box(v):
        if not isinstance(v,list) or len(v)!=4 or any(type(x) not in (int,float) or not math.isfinite(x) for x in v):raise ValueError('invalid box')
        r=fitz.Rect(v)
        if r.is_empty or r.is_infinite:raise ValueError('invalid box')
        return r
    def inside(pt,b):return b.x0<pt.x<b.x1 and b.y0<pt.y<b.y1
    def overlap(a,b):return not (a.x1<b.x0 or b.x1<a.x0 or a.y1<b.y0 or b.y1<a.y0)
    def close(a,b,tol):return math.hypot(a.x-b.x,a.y-b.y)<=tol
    with fitz.open(p) as doc:
        i=profile['page'];tol=profile['tolerance_pt'];width=profile['stroke_width'];rgb=profile['stroke_rgb'];anchors=profile['anchors']
        if not doc.is_pdf or doc.needs_pass or doc.is_repaired or type(i)is not int or not 1<=i<=doc.page_count:raise ValueError('valid PDF page required')
        if type(tol) not in (int,float) or not 0<tol<=.2 or type(width) not in (int,float) or not 0<width<=5 or len(rgb)!=3 or not all(type(c) in (float,int) and 0<=c<=.4 for c in rgb):raise ValueError('unsupported stroke profile')
        if not isinstance(anchors,dict) or not 1<=len(anchors)<=50:raise ValueError('bounded anchors required')
        pg=doc[i-1];panel=box(profile['panel'])
        if pg.rotation or not pg.rect.contains(panel):raise ValueError('unsupported rotated/outside panel')
        shapes={};all_boxes=[]
        for label,a in anchors.items():
            if not isinstance(label,str) or not label.isascii() or not label.isdecimal() or not _text(a['semantic_ref']):raise ValueError('reviewed numeric label required')
            bs=[box(a[k]) for k in ('target_box','end_box','label_box')]
            if not all(panel.contains(b) for b in bs):raise ValueError('anchor outside panel')
            shapes[label]=bs;all_boxes.extend(bs)
        if any(overlap(a,b) for j,a in enumerate(all_boxes) for b in all_boxes[j+1:]):raise ValueError('ambiguous overlapping anchors')
        words=pg.get_text('words');found={}
        for d in pg.get_drawings():
            color=d.get('color');w=d.get('width');rect=d['rect']
            if not color or len(color)!=3 or max(abs(a-b) for a,b in zip(color,rgb))>.005 or w is None or abs(w-width)>.03 or d['type']!='s' or not overlap(panel,rect):continue
            if d.get('stroke_opacity')!=1 or d.get('dashes') not in ('[] 0','[] 0.0') or d.get('closePath') or not d['items'] or any(x[0]!='l' for x in d['items']):raise ValueError('unsupported leader path')
            items=d['items'];start=items[0][1];end=items[-1][2]
            if not all(inside(q,panel) for x in items for q in x[1:3]) or any(not close(a[2],b[1],tol) for a,b in zip(items,items[1:])):raise ValueError('discontinuous/outside leader')
            matches=[k for k,bs in shapes.items() if inside(end,bs[1])]
            if len(matches)!=1:raise ValueError('unbound leader endpoint')
            k=matches[0];tb,eb,lb=shapes[k]
            if k in found or not inside(start,tb):raise ValueError('wrong or duplicate target')
            selected=[w[4] for w in words if inside(fitz.Point((w[0]+w[2])/2,(w[1]+w[3])/2),lb)]
            if selected!=[k]:raise ValueError('printed label mismatch')
            found[k]={'start_pt':list(start),'end_pt':list(end),'segments':len(items),'semantic_ref':anchors[k]['semantic_ref']}
        if set(found)!=set(anchors):raise ValueError('missing callout')
        return {'pdf_sha256':expected_sha256,'profile_sha256':profile_pin,'page':i,'labels':found,'scope':'restricted vector and printed label correspondence; independent semantic and final visual review required'}
