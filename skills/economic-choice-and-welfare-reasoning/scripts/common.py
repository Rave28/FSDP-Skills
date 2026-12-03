"""Bounded exact JSON input and output. No evaluation of supplied expressions."""
import json, sys, re
from fractions import Fraction as F
from decimal import Decimal
from pathlib import Path

PAT = re.compile(r'[+-]?(?:[0-9]+(?:/[+-]?[0-9]+|\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]{1,3})?\Z')

def q(x):
    if isinstance(x, bool) or not isinstance(x,(int,str,Decimal,F)):
        raise ValueError('expected finite rational number')
    if isinstance(x,F): return x
    t=str(x)
    if len(t)>120 or not PAT.fullmatch(t): raise ValueError('invalid or oversized rational')
    v=F(t)
    if max(v.numerator.bit_length(),v.denominator.bit_length())>512: raise ValueError('input rational too large')
    return v

def fields(d, required, optional=()):
    if not isinstance(d,dict) or not set(required)<=d.keys() or set(d)-set(required)-set(optional):
        raise ValueError('missing or unknown fields')

def vector(x, n=None, cap=64):
    if not isinstance(x,list) or not 1<=len(x)<=cap or (n is not None and len(x)!=n): raise ValueError('invalid vector length')
    return [q(v) for v in x]

def matrix(x, rows=None, cols=None, cap=64):
    if not isinstance(x,list) or not 1<=len(x)<=cap or (rows is not None and len(x)!=rows): raise ValueError('invalid matrix rows')
    a=[vector(r,cols,cap) for r in x]
    if any(len(r)!=len(a[0]) for r in a): raise ValueError('ragged matrix')
    return a

def integer(x, lo, hi):
    if type(x) is not int or not lo<=x<=hi: raise ValueError('integer outside contract')
    return x

def unique_pairs(pairs):
    out={}
    for k,v in pairs:
        if k in out: raise ValueError('duplicate key '+k)
        out[k]=v
    return out

def load(path=None):
    if path is None: raw=sys.stdin.buffer.read(1000001)
    else:
        with open(path,'rb') as h: raw=h.read(1000001)
    if len(raw)>1000000: raise ValueError('input exceeds byte cap')
    return json.loads(raw,parse_float=Decimal,parse_constant=lambda x: (_ for _ in ()).throw(ValueError('nonfinite JSON')),object_pairs_hook=unique_pairs)

def enc(x):
    if isinstance(x,F): return str(x)
    raise TypeError(type(x).__name__)

def cli(solve):
    try:
        if len(sys.argv)>2: raise ValueError('usage: script.py [input.json]')
        print(json.dumps(solve(load(sys.argv[1] if len(sys.argv)==2 else None)),default=enc,indent=2,sort_keys=True,allow_nan=False))
    except (ValueError,TypeError,KeyError,ArithmeticError,RecursionError,OSError) as e:
        print(json.dumps({'status':'INVALID_OR_UNSUPPORTED_INPUT','reason':str(e)}),file=sys.stderr)
        sys.exit(2)
