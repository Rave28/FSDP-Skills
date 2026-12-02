"""Small declared-model helpers: no external execution or I/O beyond JSON CLI."""
import json
import re
import sys
from fractions import Fraction as F
from pathlib import Path

def q(x):
    if type(x) is int:
        if abs(x).bit_length() > 4096: raise ValueError('integer too large')
        return F(x)
    if type(x) is str and len(x) <= 256 and re.fullmatch(r"[+-]?[0-9]+(?:/[0-9]+)?",x):
        try: return F(x)
        except (ValueError, ZeroDivisionError): pass
    raise ValueError('expected finite integer or rational string')

def need(cond, message):
    if not cond: raise ValueError(message)

def count(x, lo, hi, name):
    need(type(x) is int and lo <= x <= hi, f'{name} must be integer in [{lo},{hi}]')
    return x

def arr(x, lo, hi, name):
    need(isinstance(x,list) and lo<=len(x)<=hi, f'invalid {name} length/type')
    return x

def obj(x):
    need(isinstance(x,dict), 'expected object'); return x

def unique_pairs(pairs):
    d={}
    for k,v in pairs:
        need(k not in d, 'duplicate JSON key'); d[k]=v
    return d

def reject_constant(x): raise ValueError('nonfinite JSON number')

def encode(x):
    if isinstance(x,F): return str(x)
    if isinstance(x,dict): return {k:encode(v) for k,v in x.items()}
    if isinstance(x,(tuple,list)): return [encode(v) for v in x]
    return x

def main(solve):
    try:
        need(len(sys.argv)==2,'usage: script.py input.json')
        p=Path(sys.argv[1]); need(p.stat().st_size<=2_000_000,'input too large')
        d=obj(json.loads(p.read_text(),object_pairs_hook=unique_pairs,parse_constant=reject_constant))
        print(json.dumps(encode(solve(d)),sort_keys=True,indent=2))
    except (ValueError,KeyError,TypeError,IndexError,ArithmeticError,OSError,RecursionError) as e:
        print(json.dumps({'status':'INVALID_INPUT','error':str(e)})); sys.exit(2)
