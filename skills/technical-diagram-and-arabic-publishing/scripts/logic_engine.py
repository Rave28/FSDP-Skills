"""TDAP V2: bounded orthogonal IEC-style combinational diagrams.
Source is a topologically ordered DAG; a checker reads actual flat SVG geometry.
Not a general SVG parser, electrical ERC, or a real wiring design.
"""
import re,math,json,argparse,itertools
from collections import defaultdict
from xml.etree import ElementTree as ET
from pathlib import Path
NS='http://www.w3.org/2000/svg'; SVG='{'+NS+'}'; ET.register_namespace('',NS)
KINDS={'AND':('&',False),'OR':('≥1',False),'XOR':('=1',False),'NOT':('1',True),'NAND':('&',True),'NOR':('≥1',True)}
class LogicError(ValueError):pass

def checked(m):
    if not isinstance(m,dict) or set(m)!={'inputs','gates','outputs'}:raise LogicError('model requires inputs, gates, outputs')
    ins,gs,outs=m['inputs'],m['gates'],m['outputs']
    def ident(s):return isinstance(s,str) and re.fullmatch('[A-Za-z][A-Za-z0-9_]{0,11}',s)
    if not 1<=len(ins)<=6 or len(set(ins))!=len(ins) or not all(ident(s) for s in ins):raise LogicError('1..6 unique input IDs')
    if not 1<=len(gs)<=8 or not 1<=len(outs)<=4 or len(set(outs))!=len(outs):raise LogicError('1..8 ordered gates, 1..4 unique outputs')
    known=set(ins);ranks=dict.fromkeys(ins,0);used=set(outs)
    for g in gs:
        if set(g)!={'id','kind','inputs'} or not ident(g['id']) or g['id'] in known or g['kind'] not in KINDS:raise LogicError('unknown, duplicate or malformed gate')
        n=len(g['inputs']);k=g['kind']
        if (k=='NOT' and n!=1) or (k=='XOR' and n!=2) or (k not in ('NOT','XOR') and not 2<=n<=4):raise LogicError('unsupported gate arity')
        if not all(a in known for a in g['inputs']):raise LogicError('unknown input or non-topological/cyclic gate list')
        ranks[g['id']]=1+max(ranks[a] for a in g['inputs']);known.add(g['id']);used.update(g['inputs'])
    if not set(outs)<=known or known-used:raise LogicError('unknown output or unused terminal/gate; remove or declare output')
    return ranks

def simulate(m,bits):
    checked(m)
    if set(bits)!=set(m['inputs']) or any(v not in (0,1) for v in bits.values()):raise LogicError('binary complete input assignment required')
    env=dict(bits)
    for g in m['gates']:
        b=[env[k] for k in g['inputs']];op=g['kind'];env[g['id']]=int({'AND':lambda:all(b),'OR':lambda:any(b),'XOR':lambda:b[0]!=b[1],'NOT':lambda:not b[0],'NAND':lambda:not all(b),'NOR':lambda:not any(b)}[op]())
    return {o:env[o] for o in m['outputs']}

def el(parent,t,**attrs):return ET.SubElement(parent,SVG+t,{k.replace('_','-'):str(v) for k,v in attrs.items()})
def text(r,id,x,y,value,size=20):
    t=el(r,'text',id=id,x=x,y=y,fill='#111',font_size=size,font_family='DejaVu Sans',text_anchor='middle');t.text=value

def on(p,s):
    (x,y),(u,v)=s;a,b=p
    return (x==u==a and min(y,v)<=b<=max(y,v)) or (y==v==b and min(x,u)<=a<=max(x,u))
def cross(s,t):
    if s[0][0]==s[1][0] and t[0][1]==t[1][1]:p=(s[0][0],t[0][1])
    elif t[0][0]==t[1][0] and s[0][1]==s[1][1]:p=(t[0][0],s[0][1])
    else:return None
    return p if on(p,s) and on(p,t) else None

def _build(m,optimize=True):
    ranks=checked(m);by=defaultdict(list)
    for g in m['gates']:by[ranks[g['id']]].append(g)
    # Individual port tracks outside every gate body, shared net trunks below.
    # Different-net crossings have no dot, shared-net T-junctions have a dot.
    ports={};terminals=defaultdict(list);bodies={};tracks={};ymax=0
    x=65+len(m['inputs'])*43
    for i,a in enumerate(m['inputs']):
        px=40+43*i;ports['in:'+a]=(px,42);terminals[a].append(('in:'+a,px));
    for rank in sorted(by):
        left=sum(len(g['inputs']) for g in by[rank]);body_x=x+18*left+16;bw=100
        for j,g in enumerate(by[rank]):
            k=g['id'];n=len(g['inputs']);y=45+j*115;h=max(66,(n+1)*19);bodies[k]=[body_x,y,bw,h,g['kind']];ymax=max(ymax,y+h)
            for i,a in enumerate(g['inputs']):
                py=y+round(h*(i+1)/(n+1));port=f'{k}:i{i}';track=x+18*(sum(len(t['inputs']) for t in by[rank][:j])+i);ports[port]=(body_x,py);terminals[a].append((port,track))
            op=body_x+bw+(14 if KINDS[g['kind']][1] else 0);port=k+':o';ports[port]=(op,y+h//2);terminals[k].append((port,body_x+bw+30+18*j))
        x=body_x+bw+50+18*len(by[rank])+16
    for i,o in enumerate(m['outputs']):
        px=x+36+22*i;py=60+48*i;port='out:'+o;ports[port]=(px+27,py);terminals[o].append((port,px));ymax=max(ymax,py)
    # Use physical width budget, don't silently scale arbitrary diagrams to illegibility.
    width=x+105+22*len(m['outputs']);bottom=ymax+35;ordered=m['inputs']+[g['id'] for g in m['gates']]
    direct={}
    # A single sink in the next one-gate column can be routed directly. Other nets retain dedicated trunks.
    for n in ordered:
        if not optimize:continue
        if n not in bodies or len(terminals[n])!=2 or len(by[ranks[n]])!=1:continue
        p,q=[item[0] for item in terminals[n]]
        if p!=n+':o':p,q=q,p
        target=q.split(':')[0]
        if (target in bodies and ranks[target]==ranks[n]+1 and len(by[ranks[target]])==1) or (target=='out' and ranks[n]==max(by) and len(m['outputs'])==1):
            direct[n]=(ports[p],ports[q])
    trunks=[n for n in ordered if n not in direct];height=bottom+23*len(trunks)+18
    root=ET.Element(SVG+'svg',{'viewBox':f'0 0 {width} {height}','role':'img','aria-label':'Combinational logic schematic'})
    el(root,'title').text='Combinational logic';el(root,'desc').text='Orthogonal net trunks; a dot denotes a branch. Crossings without a dot are not connected.'
    seg=[];dots=set();crossings=set()
    def wire(a,b,n):
        if a!=b:seg.append((tuple(a),tuple(b),n));el(root,'line',x1=a[0],y1=a[1],x2=b[0],y2=b[1],stroke='#111',stroke_width=2)
    for n,(a,b) in direct.items():
        mid=(a[0]+b[0])//2
        if a[1]==b[1]:wire(a,b,n)
        else:wire(a,(mid,a[1]),n);wire((mid,a[1]),(mid,b[1]),n);wire((mid,b[1]),b,n)
    for i,n in enumerate(trunks):
        entries=terminals[n];y=bottom+i*23;xs=[track for _,track in entries]
        if len(set(xs))!=len(xs):raise LogicError('track collision')
        wire((min(xs),y),(max(xs),y),n)
        for p,track in entries:
            px,py=ports[p];wire((px,py),(track,py),n);wire((track,py),(track,y),n)
            if min(xs)<track<max(xs):dots.add((track,y))
    for p in sorted(dots):el(root,'circle',cx=p[0],cy=p[1],r=3,fill='#111')
    for a in m['inputs']:px,py=ports['in:'+a];text(root,a+'-label',px,py-10,a)
    for k,(xx,yy,w,h,kind) in bodies.items():
        el(root,'rect',id=k+'-body',x=xx,y=yy,width=w,height=h,fill='#fff',stroke='#111',stroke_width=2)
        token,inv=KINDS[kind];text(root,k+'-symbol',xx+w//2,yy+h//2+7,token,24)
        if inv:el(root,'circle',id=k+'-invert',cx=xx+w+7,cy=yy+h//2,r=7,fill='#fff',stroke='#111',stroke_width=2)
    for o in m['outputs']:px,py=ports['out:'+o];text(root,'out-'+o+'-label',px-5,py-10,o)
    for (a,b,n),(c,d,k) in itertools.combinations(seg,2):
        p=cross((a,b),(c,d))
        if p and n!=k and p not in (a,b,c,d):crossings.add(p)
    l={'ports':{k:list(v) for k,v in ports.items()},'bodies':bodies,'nets':{k:[p for p,t in terminals[k]] for k in ordered},'crossings':[list(p) for p in sorted(crossings)],'viewBox':[0,0,width,height]}
    svg=ET.tostring(root,encoding='unicode');return svg,l

def verify(svg,m,l):
    """Read only strict flat SVG subset. Compare actual conductive partition to model.
    Layout is a declared placement witness, not an independent source of circuit truth.
    """
    errors=[]
    try:
        checked(m);r=ET.fromstring(svg);vb=[float(x) for x in r.get('viewBox','').split()]
        if r.tag!=SVG+'svg' or set(r.attrib)!={'viewBox','role','aria-label'} or vb!=l['viewBox']:raise LogicError('unsupported root or viewBox mismatch')
        if not all(math.isfinite(x) for x in vb) or min(vb[2:])<=0:raise LogicError('bad viewport')
        # The expected symbols/port positions are independently recomputed from declared rectangles, not from wire tags.
        ports={k:tuple(v) for k,v in l['ports'].items()};expected={a:{'in:'+a} for a in m['inputs']}
        for g in m['gates']:
            k=g['id'];expected[k]={k+':o'}
            for i,a in enumerate(g['inputs']):expected[a].add(k+':i'+str(i))
        for o in m['outputs']:expected[o].add('out:'+o)
        if set(ports)!=set().union(*expected.values()):raise LogicError('port coverage mismatch')
        want={}
        def want_text(i,x,y,t,sz=20):want[i]=('text',{'id':i,'x':str(x),'y':str(y),'fill':'#111','font-size':str(sz),'font-family':'DejaVu Sans','text-anchor':'middle'},t)
        for a in m['inputs']:
            x,y=ports['in:'+a];want_text(a+'-label',x,y-10,a)
        for g in m['gates']:
            k=g['id'];x,y,w,h,kind=l['bodies'][k];tok,inv=KINDS[g['kind']]
            if kind!=g['kind'] or min(w,h)<=0:raise LogicError('gate layout type mismatch')
            for i,a in enumerate(g['inputs']):
                if ports[k+':i'+str(i)]!=(x,y+round(h*(i+1)/(len(g['inputs'])+1))):raise LogicError('input not at gate pin')
            if ports[k+':o']!=(x+w+(14 if inv else 0),y+h//2):raise LogicError('output not at gate pin')
            ident=k+'-body';want[ident]=('rect',{'id':ident,'x':str(x),'y':str(y),'width':str(w),'height':str(h),'fill':'#fff','stroke':'#111','stroke-width':'2'},None)
            want_text(k+'-symbol',x+w//2,y+h//2+7,tok,24)
            if inv:
                ident=k+'-invert';want[ident]=('circle',{'id':ident,'cx':str(x+w+7),'cy':str(y+h//2),'r':'7','fill':'#fff','stroke':'#111','stroke-width':'2'},None)
        for o in m['outputs']:
            x,y=ports['out:'+o];want_text('out-'+o+'-label',x-5,y-10,o)
        seen=set();ss=[];dots=set();phase='wires'
        def pt(x,y):
            if not all(math.isfinite(v) for v in (x,y)) or not(0<=x<=vb[2] and 0<=y<=vb[3]):raise LogicError('geometry outside viewBox')
            return (x,y)
        for e in r:
            if list(e):raise LogicError('nested geometry unsupported')
            kind=e.tag.removeprefix(SVG);ident=e.get('id')
            if kind in ('title','desc') and not e.attrib:continue
            if ident is not None:
                phase='symbols'
                if ident in seen or ident not in want or (kind,e.attrib,e.text)!=want[ident]:raise LogicError('symbol/label/geometry mismatch: '+ident)
                seen.add(ident);continue
            if phase!='wires':raise LogicError('wire/dot painted over symbols')
            if kind=='line' and set(e.attrib)=={'x1','y1','x2','y2','stroke','stroke-width'} and e.get('stroke')=='#111' and e.get('stroke-width')=='2':
                a=pt(float(e.get('x1')),float(e.get('y1')));b=pt(float(e.get('x2')),float(e.get('y2')))
                if a==b or a[0]!=b[0] and a[1]!=b[1]:raise LogicError('non-orthogonal or zero-length wire')
                ss.append((a,b))
            elif kind=='circle' and set(e.attrib)=={'cx','cy','r','fill'} and e.get('r')=='3' and e.get('fill')=='#111':
                p=pt(float(e.get('cx')),float(e.get('cy')))
                if p in dots:raise LogicError('duplicate junction')
                dots.add(p)
            else:raise LogicError('unsupported or invisible geometry: '+kind)
        if seen!=set(want):raise LogicError('missing gate/label')
        # Wires may touch a component only at its actual ports, never enter its interior.
        for a,b in ss:
            for k,(x,y,w,h,kind) in l['bodies'].items():
                if a[0]==b[0] and x<a[0]<x+w and max(min(a[1],b[1]),y)<min(max(a[1],b[1]),y+h):raise LogicError('wire passes through body')
                if a[1]==b[1] and y<a[1]<y+h and max(min(a[0],b[0]),x)<min(max(a[0],b[0]),x+w):raise LogicError('wire passes through body')
        par=list(range(len(ss)))
        def find(i):
            while par[i]!=i:par[i]=par[par[i]];i=par[i]
            return i
        def join(i,j):par[find(i)]=find(j)
        for i,j in itertools.combinations(range(len(ss)),2):
            s,t=ss[i],ss[j];p=cross(s,t)
            if set(s)&set(t) or any(on(d,s) and on(d,t) for d in dots):join(i,j)
            elif p is not None and (p in s or p in t):raise LogicError('ambiguous unmarked T-junction at '+str(p))
            elif s[0][0]==s[1][0]==t[0][0]==t[1][0] and max(min(s[0][1],s[1][1]),min(t[0][1],t[1][1]))<min(max(s[0][1],s[1][1]),max(t[0][1],t[1][1])):raise LogicError('overlapping vertical segments')
            elif s[0][1]==s[1][1]==t[0][1]==t[1][1] and max(min(s[0][0],s[1][0]),min(t[0][0],t[1][0]))<min(max(s[0][0],s[1][0]),max(t[0][0],t[1][0])):raise LogicError('overlapping horizontal segments')
        for d in dots:
            hit=[s for s in ss if on(d,s)]
            rays=set()
            for s in hit:
                for p in s:
                    if p!=d:rays.add(((p[0]>d[0])-(p[0]<d[0]),(p[1]>d[1])-(p[1]<d[1])))
            if len(rays)<3:raise LogicError('junction without branch')
        groups=defaultdict(set)
        for name,p in ports.items():
            hit={find(i) for i,s in enumerate(ss) if on(p,s)}
            if len(hit)!=1:raise LogicError('disconnected or ambiguous port: '+name)
            groups[next(iter(hit))].add(name)
        if set(groups)!={find(i) for i in range(len(ss))}:raise LogicError('floating wire')
        for i,s in enumerate(ss):
            for p in s:
                if p not in ports.values() and not any(j!=i and find(j)==find(i) and on(p,t) for j,t in enumerate(ss)):raise LogicError('dangling wire end')
        actual={frozenset(v) for v in groups.values()}
        if actual!={frozenset(v) for v in expected.values()}:raise LogicError('physical net partition mismatch')
        return {'pass':True,'nets':[sorted(v) for v in groups.values()],'ports':len(ports),'segments':len(ss),'junctions':len(dots),'scope':'flat canonical SVG, exact terminal partition and gate geometry; no PDF extraction/ERC'}
    except (ValueError,KeyError,TypeError,ET.ParseError,AttributeError) as e:return {'pass':False,'errors':[str(e)]}

def build(m):
    """Try simpler direct routes first. Refuse instead of returning an unchecked candidate."""
    a,b=_build(m,True);v=verify(a,m,b)
    if v['pass']:return a,b
    a,b=_build(m,False);v=verify(a,m,b)
    if v['pass']:return a,b
    raise LogicError('no verified layout in supported routing family: '+str(v.get('errors')))

def main():
    p=argparse.ArgumentParser();p.add_argument('model',type=Path);p.add_argument('out',type=Path);a=p.parse_args();m=json.loads(a.model.read_text());s,l=build(m);a.out.mkdir(parents=True,exist_ok=True);a.out.joinpath('logic.svg').write_text(s);a.out.joinpath('layout.json').write_text(json.dumps(l,indent=2));v=verify(s,m,l);print(json.dumps(v));return 0 if v['pass'] else 1
if __name__=='__main__':raise SystemExit(main())
