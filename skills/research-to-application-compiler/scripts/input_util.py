"""Small input contract shared by the Wave 018 reference helpers."""
import json,re,sys
from fractions import Fraction
from pathlib import Path

def need(ok,msg):
    if not ok: raise ValueError(msg)

def q(x):
    if type(x) is int:
        need(x.bit_length()<=256,'integer too large');return Fraction(x)
    need(isinstance(x,str) and len(x)<=128 and re.fullmatch(r'[+-]?[0-9]+(?:/[0-9]+|\.[0-9]+)?',x) is not None,'expected exact rational integer or string')
    return Fraction(x)

def integer(x,lo,hi):
    need(type(x) is int and lo<=x<=hi,f'expected integer in [{lo},{hi}]');return x

def text(x):
    need(isinstance(x,str) and 0<len(x)<=4000,'expected nonempty bounded text');return x

def items(x,lo=0,hi=1000):
    need(isinstance(x,list) and lo<=len(x)<=hi,'invalid list size');return x

def unique_text(x,lo=0,hi=1000):
    y=[text(t) for t in items(x,lo,hi)];need(len(set(y))==len(y),'duplicate identifiers');return y

def mapping(x):
    need(isinstance(x,dict),'expected object');return x

def boolean(x):
    need(type(x) is bool,'expected boolean');return x

def interval(x):
    a,b=map(q,items(x,2,2));need(a<=b,'reversed interval');return a,b

def distinct(rows,key='id',lo=1,hi=1000):
    rows=items(rows,lo,hi);out={}
    for row in rows:
        k=text(mapping(row)[key]);need(k not in out,'duplicate identifier');out[k]=row
    return out

def loads(raw):
    need(len(raw)<=2_000_000,'input exceeds 2MB')
    def pairs(seq):
        d={}
        for k,v in seq:
            need(k not in d,'duplicate JSON key');d[k]=v
        return d
    def invalid(s):raise ValueError('nonfinite or floating number; use exact rational string')
    return mapping(json.loads(raw,object_pairs_hook=pairs,parse_constant=invalid,parse_float=invalid))

def jsonable(x):
    if isinstance(x,Fraction):return str(x)
    if isinstance(x,(tuple,list)):return [jsonable(i) for i in x]
    if isinstance(x,dict):return {k:jsonable(v) for k,v in x.items()}
    return x

def cli(solve):
    try:
        need(len(sys.argv)==2,'usage: script.py input.json')
        p=Path(sys.argv[1]);need(p.stat().st_size<=2_000_000,'input exceeds 2MB')
        result=solve(loads(p.read_text(encoding='utf-8')))
        print(json.dumps(jsonable(result),ensure_ascii=False,indent=2,sort_keys=True))
    except (ValueError,KeyError,TypeError,IndexError,ZeroDivisionError,OverflowError,RecursionError,OSError) as e:
        print(json.dumps({'status':'INVALID_INPUT','reason':str(e)}));sys.exit(2)
