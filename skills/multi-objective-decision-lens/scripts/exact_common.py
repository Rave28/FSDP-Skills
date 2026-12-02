"""Small exact-number/input utilities for declared finite models (stdlib)."""
import json, re
from fractions import Fraction

def Q(x):
    if isinstance(x,Fraction): return x
    if type(x) is int: return Fraction(x)
    if type(x) is str and re.fullmatch(r'[+-]?(?:[0-9]+(?:\.[0-9]+)?|[0-9]+/[0-9]+)',x):
        try: return Fraction(x)
        except (ValueError,ZeroDivisionError): pass
    raise ValueError('expected integer or exact decimal/rational string')

def seq(x, name, nonempty=True):
    if not isinstance(x,list) or (nonempty and not x): raise ValueError(f'{name}: expected list'+(' (nonempty)' if nonempty else ''))
    return x

def ident(x):
    if not isinstance(x,str) or not x.strip(): raise ValueError('expected nonempty string id')
    return x

def mapping(x,name):
    if not isinstance(x,dict): raise ValueError(f'{name}: expected object')
    return x

def dump(x):
    return json.dumps(x,indent=2,sort_keys=True,default=lambda q: str(q) if isinstance(q,Fraction) else (_ for _ in ()).throw(TypeError(type(q))))

def _unique(pairs):
    d={}
    for k,v in pairs:
        if k in d: raise ValueError('duplicate JSON key: '+k)
        d[k]=v
    return d

def cli(fn):
    import sys
    try:
        if len(sys.argv)!=2: raise ValueError('usage: script.py input.json (or - for stdin)')
        s=sys.stdin.read() if sys.argv[1]=='-' else open(sys.argv[1],encoding='utf-8').read()
        print(dump(fn(json.loads(s,object_pairs_hook=_unique))))
    except (ValueError,TypeError,KeyError,OSError) as e:
        print(dump({'status':'INVALID_INPUT','reason':str(e)}),file=sys.stderr);sys.exit(2)
