"""Verify declared branch/locale media bindings and actual local WAV/SVG bytes."""
import hashlib,json,sys,wave,xml.etree.ElementTree as ET,re
from fractions import Fraction
from math import ceil
from pathlib import Path,PurePosixPath

def digest(d):return hashlib.sha256(json.dumps(d,sort_keys=True,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode()).hexdigest()
class Conflict(Exception):
    def __init__(self,reason,**context):self.reason=reason;self.context=context

def need(b,reason,**ctx):
    if not b:raise Conflict(reason,**ctx)
def nonblank(x):return isinstance(x,str) and bool(x.strip())
def ids(xs):
    need(isinstance(xs,list) and all(nonblank(x) for x in xs) and len(xs)==len(set(xs)),'INVALID_IDS');return set(xs)
def fields(x,keys):need(isinstance(x,dict) and set(x)==set(keys.split()),'INVALID_FIELDS')
def actual_file(root,s):
    need(isinstance(s,str) and '\\' not in s and ':' not in s,'UNSAFE_PATH');p=PurePosixPath(s);need(bool(p.parts) and not p.is_absolute() and '..' not in p.parts and p.as_posix()==s,'UNSAFE_PATH',path=s)
    f=root
    for part in p.parts:
        f=f/part;need(not f.is_symlink(),'UNSAFE_PATH',path=s)
    need(f.is_file(),'ASSET_MISSING',path=s);need(f.stat().st_size<=20_000_000,'ASSET_TOO_LARGE',path=s);return f

def review(g,d,root):
    try:return _review(g,d,Path(root).resolve())
    except Conflict as e:return dict(status='CONFLICT',reason=e.reason,**e.context)
    except (ValueError,TypeError,KeyError,AttributeError,IndexError,OSError,RecursionError):return dict(status='CONFLICT',reason='INVALID_INPUT')

def _review(g,d,root):
    fields(d,'graph_sha256 locales assets variants choice_labels');need(g['status']=='COMPILED','GRAPH_NOT_COMPILED');need(d['graph_sha256']==digest(g),'GRAPH_MISMATCH');loc=ids(d['locales']);need(0<len(loc)<=12,'INVALID_LOCALES');views=g['views'];need(isinstance(views,dict) and bool(views),'INVALID_GRAPH');variants={};choice_worlds={}
    for v in views.values():
        k=ids(v['known_after']);r=ids(v['reveals']);need(r<=k,'INVALID_GRAPH');variants.setdefault(v['variant'],[]).append((k,r))
        need(isinstance(v['choices'],dict) and all(t in views for t in v['choices'].values()),'INVALID_GRAPH')
        need(ids(v['choice_order'])==set(v['choices']),'INVALID_GRAPH')
        for c in v['choices']:choice_worlds.setdefault(c,[]).append(k)
    labels=d['choice_labels'];need(isinstance(labels,dict) and set(labels)==set(choice_worlds),'CHOICE_COVERAGE')
    for c,ks in choice_worlds.items():
        a=set.intersection(*ks);need(isinstance(labels[c],dict) and set(labels[c])==loc,'CHOICE_LOCALE_COVERAGE',choice=c)
        for l,e in labels[c].items():
            fields(e,'text facts');need(nonblank(e['text']),'MISSING_CHOICE_TEXT',choice=c,locale=l);need(ids(e['facts'])<=a,'CHOICE_PREMATURE_FACT',choice=c,locale=l)
    need(isinstance(d['variants'],dict) and set(d['variants'])==set(variants),'VARIANT_COVERAGE');assets=d['assets'];need(isinstance(assets,dict) and len(assets)<=256,'INVALID_ASSETS');observed={};used=set()
    for i,a in assets.items():
        fields(a,'path kind sha256 facts scope');ids(a['facts']);need(a['scope']=='local_preview','SCOPE_NOT_ADMITTED',asset=i);need(a['kind'] in ('svg','wav') and re.fullmatch(r'[a-f0-9]{64}',a['sha256'] or '') is not None,'INVALID_ASSET',asset=i)
        f=actual_file(root,a['path']);b=f.read_bytes();h=hashlib.sha256(b).hexdigest();need(h==a['sha256'],'ASSET_HASH_MISMATCH',asset=i);info={'sha256':h,'kind':a['kind'],'bytes':len(b)}
        try:
            if a['kind']=='wav':
                import io
                with wave.open(io.BytesIO(b),'rb') as w:
                    count=w.getnframes();rate=w.getframerate();channels=w.getnchannels();width=w.getsampwidth();need(w.getcomptype()=='NONE' and count>0 and rate>0 and channels in (1,2) and width in (1,2,3,4),'INVALID_ASSET',asset=i);need(len(w.readframes(count))==count*channels*width,'INVALID_ASSET',asset=i);info.update(frames=count,rate=rate,channels=channels,duration_ms=ceil(Fraction(1000*count,rate)))
            else:
                need(ET.fromstring(b).tag in ('svg','{http://www.w3.org/2000/svg}svg'),'INVALID_ASSET',asset=i)
        except (wave.Error,EOFError,ET.ParseError,ValueError,OverflowError):raise Conflict('INVALID_ASSET',asset=i)
        observed[i]=info
    for v,ks in variants.items():
        allowed=set.intersection(*(k for k,_ in ks));reveals=set.union(*(r for _,r in ks));entries=d['variants'][v];need(isinstance(entries,dict) and set(entries)==loc,'LOCALE_COVERAGE',variant=v)
        for l in sorted(loc):
            c=entries[l];ctx={'variant':v,'locale':l};fields(c,'text text_facts visual alt alt_facts audio audio_fallback fallback_facts audio_budget_ms');tf=ids(c['text_facts']);af=ids(c['alt_facts']);ff=ids(c['fallback_facts']);need(nonblank(c['text']),'MISSING_TEXT',**ctx);need(reveals<=tf,'REVEAL_MISSING',**ctx)
            need((tf|af|ff)<=allowed,'PREMATURE_FACT',**ctx)
            for role,kind,facts in [('visual','svg',af),('audio','wav',ff)]:
                i=c[role]
                if i is None:
                    need(not facts,'UNBOUND_FALLBACK_FACTS',**ctx)
                    if role=='audio':need(c['audio_budget_ms'] is None,'UNBOUND_AUDIO_WINDOW',**ctx)
                    continue
                need(i in assets and assets[i]['kind']==kind,'ASSET_KIND_MISMATCH',**ctx);used.add(i);fs=ids(assets[i]['facts']);need(fs<=allowed,'PREMATURE_FACT',asset=i,**ctx)
                if role=='visual':need(nonblank(c['alt']) and fs<=af,'VISUAL_FALLBACK_MISSING',**ctx)
                else:
                    need(nonblank(c['audio_fallback']) and fs<=ff,'AUDIO_FALLBACK_MISSING',**ctx);budget=c['audio_budget_ms'];need(type(budget) is int and budget>0,'INVALID_WINDOW',**ctx);need(observed[i]['duration_ms']<=budget,'AUDIO_WINDOW_EXCEEDED',asset=i,**ctx)
    need(used==set(assets),'UNUSED_ASSET',assets=sorted(set(assets)-used));return dict(status='MATCH',bundle_revision=digest(d),view_locale_pairs=len(views)*len(loc),assets=observed,limits='Actual file hashes and PCM duration; declared fact labels and local-preview scope only. No media semantic extraction, rights, rendering, secrecy or accessibility certificate.')
if __name__=='__main__':
    if len(sys.argv)!=4:raise SystemExit('usage: branch_media.py graph.json media.json asset-root')
    g,d=(json.loads(Path(p).read_text(encoding='utf8')) for p in sys.argv[1:3]);r=review(g,d,sys.argv[3]);print(json.dumps(r,indent=2,sort_keys=True));raise SystemExit(r['status']!='MATCH')
