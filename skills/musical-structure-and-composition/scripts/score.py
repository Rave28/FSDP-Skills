"""Original short monophonic-part score construction/export. Python stdlib."""
import argparse, json, re, struct
from fractions import Fraction as F
from pathlib import Path
import xml.etree.ElementTree as X

BASE={'C':0,'D':2,'E':4,'F':5,'G':7,'A':9,'B':11}
SHARP=['C','C#','D','D#','E','F','F#','G','G#','A','A#','B']
DURS={F(4):('whole',0),F(3):('half',1),F(2):('half',0),F(3,2):('quarter',1),F(1):('quarter',0),F(3,4):('eighth',1),F(1,2):('eighth',0),F(3,8):('16th',1),F(1,4):('16th',0),F(1,8):('32nd',0)}

def integer(x,lo,hi):
    if type(x) is not int or not lo<=x<=hi: raise ValueError('integer outside admitted range')
    return x

def duration(x):
    if type(x) not in (str,int): raise ValueError('use exact rational duration')
    d=F(x)
    if d not in DURS: raise ValueError('unsupported duration; notate ties/tuplets externally')
    return d

def pitch(p):
    if not isinstance(p,str): raise ValueError('pitch must be name, or null rest')
    m=re.fullmatch(r'([A-G])([#b]?)([0-8])',p)
    if not m: raise ValueError('pitch spelling, e.g. C4 or Bb3')
    s,a,o=m.groups(); a={'':0,'#':1,'b':-1}[a]; o=int(o)
    return s,a,o,12*(o+1)+BASE[s]+a

def name(n):
    integer(n,12,119)
    return SHARP[n%12]+str(n//12-1)

def events(seq):
    if not isinstance(seq,list) or not seq or len(seq)>256: raise ValueError('event list length')
    out=[]
    for e in seq:
        if not isinstance(e,list) or len(e)!=2: raise ValueError('event [pitch or null, duration]')
        p,d=e; d=duration(d)
        if p is not None: pitch(p)
        out.append((p,d))
    return out

def transform(seq,kind,semitones=0,axis=None,factor='1'):
    out=events(seq)
    if kind=='retrograde': out=list(reversed(out))
    elif kind=='transpose':
        integer(semitones,-48,48); out=[(None if p is None else name(pitch(p)[3]+semitones),d) for p,d in out]
    elif kind=='invert':
        a=pitch(axis)[3]; out=[(None if p is None else name(2*a-pitch(p)[3]),d) for p,d in out]
    elif kind=='scale-rhythm':
        if type(factor) not in (str,int): raise ValueError('exact factor required')
        q=F(factor); out=[(p,duration(str(d*q))) for p,d in out]
    else: raise ValueError('unknown transformation')
    return [[p,str(d)] for p,d in out]

def validate(s):
    if not isinstance(s,dict) or not isinstance(s.get('title'),str) or not s['title'].strip(): raise ValueError('title required')
    meter=s['meter']; b=integer(meter[0],1,12); u=integer(meter[1],2,8)
    if len(meter)!=2 or u not in (2,4,8): raise ValueError('meter')
    length=F(b*4,u); tempo=integer(s['tempo'],20,300); fifths=integer(s.get('fifths',0),-7,7)
    mode=s.get('mode','major')
    if mode not in ('major','minor'): raise ValueError('key mode')
    parts=s['parts']
    if not isinstance(parts,list) or not 1<=len(parts)<=8: raise ValueError('one to eight monophonic parts')
    seen=set(); normalized=[]; count=None
    for p in parts:
        if not isinstance(p['name'],str) or not p['name'].strip() or p['name'] in seen: raise ValueError('unique part names')
        seen.add(p['name']); clef=p.get('clef','G')
        if clef not in ('G','F'): raise ValueError('treble or bass clef')
        lo,hi=p['range']; integer(lo,12,119); integer(hi,lo,119)
        program=integer(p.get('program',0),0,127); velocity=integer(p.get('velocity',75),1,127)
        bars=p['measures']
        if not isinstance(bars,list) or not 1<=len(bars)<=64: raise ValueError('measure count')
        if count is None: count=len(bars)
        if len(bars)!=count: raise ValueError('part measure counts must agree')
        measures=[]
        for k,bar in enumerate(bars,1):
            e=events(bar)
            if sum(d for _,d in e)!=length: raise ValueError(f'bar duration mismatch: {p["name"]} {k}')
            for n,_ in e:
                if n is not None and not lo<=pitch(n)[3]<=hi: raise ValueError(f'pitch outside declared range {p["name"]} {k}')
            measures.append(e)
        normalized.append(dict(name=p['name'],clef=clef,program=program,velocity=velocity,measures=measures))
    return dict(title=s['title'],meter=(b,u),tempo=tempo,fifths=fifths,mode=mode,parts=normalized,bars=count,length=length)

def add(parent,tag,value=None,**attrs):
    e=X.SubElement(parent,tag,attrs)
    if value is not None: e.text=str(value)
    return e

def musicxml(s):
    root=X.Element('score-partwise',version='4.0'); add(add(root,'work'),'work-title',s['title']); add(root,'movement-title',s['title'])
    pl=add(root,'part-list')
    for i,p in enumerate(s['parts'],1):
        e=add(pl,'score-part',id=f'P{i}');add(e,'part-name',p['name']); inst=add(e,'score-instrument',id=f'P{i}I1');add(inst,'instrument-name',p['name']);mi=add(e,'midi-instrument',id=f'P{i}I1');add(mi,'midi-channel',i);add(mi,'midi-program',p['program']+1)
    for i,p in enumerate(s['parts'],1):
        part=add(root,'part',id=f'P{i}')
        for j,bar in enumerate(p['measures'],1):
            m=add(part,'measure',number=str(j))
            if j==1:
                a=add(m,'attributes');add(a,'divisions',8);key=add(a,'key');add(key,'fifths',s['fifths']);add(key,'mode',s['mode']);time=add(a,'time');add(time,'beats',s['meter'][0]);add(time,'beat-type',s['meter'][1]);c=add(a,'clef');add(c,'sign',p['clef']);add(c,'line',2 if p['clef']=='G' else 4)
                if i==1:
                    d=add(m,'direction',placement='above');mt=add(add(d,'direction-type'),'metronome');add(mt,'beat-unit','quarter');add(mt,'per-minute',s['tempo']);add(d,'sound',tempo=str(s['tempo']))
            for n,t in bar:
                e=add(m,'note')
                if n is None: add(e,'rest')
                else:
                    step,alt,octave,_=pitch(n);q=add(e,'pitch');add(q,'step',step)
                    if alt: add(q,'alter',alt)
                    add(q,'octave',octave)
                add(e,'duration',int(t*8));ty,dot=DURS[t];add(e,'type',ty)
                if dot: add(e,'dot')
    X.indent(root);return X.tostring(root,encoding='utf-8',xml_declaration=True)

def vlq(n):
    out=[n&127]; n>>=7
    while n: out.append((n&127)|128);n>>=7
    return bytes(reversed(out))

def track(d): return b'MTrk'+struct.pack('>I',len(d))+d

def midi(s):
    tempo=round(60000000/s['tempo']);den={2:1,4:2,8:3}[s['meter'][1]]
    tr=[track(b'\x00\xff\x51\x03'+tempo.to_bytes(3,'big')+b'\x00\xff\x58\x04'+bytes([s['meter'][0],den,24,8])+b'\x00\xff\x59\x02'+bytes([s['fifths']&255,s['mode']=='minor'])+b'\x00\xff\x2f\x00')]
    for ch,p in enumerate(s['parts']):
        d=bytearray([0,0xc0+ch,p['program']]);pending=0
        for bar in p['measures']:
            for n,t in bar:
                ticks=int(t*480)
                if n is None: pending+=ticks;continue
                key=pitch(n)[3];d+=vlq(pending)+bytes([0x90+ch,key,p['velocity']]);d+=vlq(ticks)+bytes([0x80+ch,key,0]);pending=0
        d+=vlq(pending)+b'\xff\x2f\x00';tr.append(track(d))
    return b'MThd'+struct.pack('>IHHH',6,1,len(tr),480)+b''.join(tr)

def export(data,out):
    s=validate(data);out=Path(out);out.mkdir(parents=True,exist_ok=True)
    (out/'score.musicxml').write_bytes(musicxml(s));(out/'score.mid').write_bytes(midi(s))
    return dict(title=s['title'],bars=s['bars'],parts=len(s['parts']),quarter_notes=str(s['bars']*s['length']),status='STRUCTURAL_CHECKS_PASSED',limits='Not listening assessment, notation-schema certification, instrumental playability or novelty proof.')

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('input');ap.add_argument('output');a=ap.parse_args();print(json.dumps(export(json.loads(Path(a.input).read_text()),a.output),indent=2))
