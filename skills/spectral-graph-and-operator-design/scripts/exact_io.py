"""Small exact JSON contract; no evaluation of user expressions."""
import json, re, sys
from fractions import Fraction
from pathlib import Path

_PATTERN = re.compile(r'-?[0-9]{1,100}(?:/[1-9][0-9]{0,99}|\.[0-9]{1,100})?\Z')

def q(x):
    if type(x) is int:
        if abs(x).bit_length() > 340: raise ValueError('integer too large')
        return Fraction(x)
    if type(x) is not str or not _PATTERN.fullmatch(x):
        raise ValueError('use integers or exact decimal/fraction strings, not floats or expressions')
    return Fraction(x)

def arr(x, n=None, name='array'):
    if type(x) is not list or (n is not None and len(x)!=n): raise ValueError(f'invalid {name}')
    return x

def vec(x, n=None, nonnegative=False):
    a=[q(v) for v in arr(x,n)]
    if nonnegative and any(v<0 for v in a): raise ValueError('negative quantity')
    return a

def integer(x, lo, hi):
    if type(x) is not int or not lo<=x<=hi: raise ValueError(f'integer outside [{lo},{hi}]')
    return x

def obj(x):
    if type(x) is not dict: raise ValueError('expected object')
    return x

def keys(x, required, optional=()):
    obj(x)
    if set(required)-x.keys() or x.keys()-(set(required)|set(optional)): raise ValueError('missing or unsupported object fields')
    return x

def unique(pairs):
    d={}
    for k,v in pairs:
        if k in d: raise ValueError('duplicate JSON key: '+k)
        d[k]=v
    return d

def load(path):
    if path=='-': data=sys.stdin.buffer.read(1000001)
    else:
        with open(path,'rb') as f: data=f.read(1000001)
    if len(data)>1000000: raise ValueError('input too large')
    return json.loads(data,object_pairs_hook=unique,parse_constant=lambda s: (_ for _ in ()).throw(ValueError('nonfinite JSON')))

def serial(x):
    if isinstance(x,Fraction): return str(x)
    if type(x) is dict: return {k:serial(v) for k,v in x.items()}
    if type(x) in (list,tuple): return [serial(v) for v in x]
    return x

def cli(run):
    try:
        if len(sys.argv)!=2: raise ValueError('usage: script.py input.json (or -)')
        print(json.dumps(serial(run(obj(load(sys.argv[1])))),indent=2,sort_keys=True))
    except (ValueError, KeyError, TypeError, ArithmeticError, IndexError, OSError) as e:
        print(json.dumps({'status':'INVALID_INPUT','reason':str(e)},sort_keys=True),file=sys.stderr)
        sys.exit(2)
