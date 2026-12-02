"""Strict small-model JSON parsing and exact output, no external services."""
import json, re, sys
from fractions import Fraction
from pathlib import Path

class InputError(ValueError): pass

def require(b, msg):
    if not b: raise InputError(msg)

def keys(x, needed, optional=()):
    require(type(x) is dict and set(needed)<=set(x)<=set(needed)|set(optional), 'incorrect fields')

def integer(x, lo, hi):
    require(type(x) is int and lo<=x<=hi, f'expected integer in [{lo},{hi}]')
    return x

def q(x):
    if type(x) is int: require(abs(x)<=10**30, 'integer magnitude limit'); return Fraction(x)
    require(type(x) is str and len(x)<=64 and re.fullmatch(r'-?\d+(?:/\d+|\.\d+)?',x) is not None, 'expected bounded rational string or integer')
    try: return Fraction(x)
    except (ValueError,ZeroDivisionError) as e: raise InputError('invalid rational') from e

def name(x):
    require(type(x) is str and 0<len(x)<=80, 'expected nonempty identifier')
    return x

def unique_names(x, lo=1, hi=100):
    require(type(x) is list and lo<=len(x)<=hi, 'invalid identifier list')
    y=tuple(name(i) for i in x);require(len(set(y))==len(y), 'duplicate identifiers');return y

def rows(x, lo, hi):
    require(type(x) is list and lo<=len(x)<=hi, 'invalid list size');return x

def obj_pairs(pairs):
    d={}
    for k,v in pairs:
        require(k not in d, 'duplicate JSON key');d[k]=v
    return d

def reject_constant(s): raise InputError('nonfinite JSON constant')

def load(path):
    s=Path(path).read_text() if path!='-' else sys.stdin.read(2_000_001)
    require(len(s)<=2_000_000, 'input size limit')
    return json.loads(s,object_pairs_hook=obj_pairs,parse_constant=reject_constant)

def emit(x):
    print(json.dumps(x, default=lambda a:str(a) if isinstance(a,Fraction) else (_ for _ in ()).throw(TypeError(type(a))), indent=2,sort_keys=True,allow_nan=False))

def cli(solve):
    try:
        require(len(sys.argv)==2, 'usage: SCRIPT INPUT.json (or - for stdin)');emit(solve(load(sys.argv[1])))
    except (InputError, ValueError, TypeError, KeyError, OSError, RecursionError, OverflowError) as e:
        print('INPUT_ERROR: '+str(e),file=sys.stderr);sys.exit(2)
