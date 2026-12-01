import json, sys
from pathlib import Path

def require(ok, message):
    if not ok: raise ValueError(message)

def _pairs(pairs):
    d={}
    for k,v in pairs:
        require(k not in d, 'duplicate JSON key: '+k)
        d[k]=v
    return d

def load(path):
    p=Path(path); require(p.stat().st_size<=1000000, 'input too large')
    return json.loads(p.read_text(encoding='utf-8'),object_pairs_hook=_pairs,parse_constant=lambda s: (_ for _ in ()).throw(ValueError('nonfinite value')))

def cli(fn):
    try:
        require(len(sys.argv)==2,'usage: script.py input.json')
        print(json.dumps(fn(load(sys.argv[1])),ensure_ascii=False,indent=2,sort_keys=True))
    except (ValueError,TypeError,KeyError,IndexError,OSError,ArithmeticError) as e:
        print('INVALID_INPUT: '+str(e),file=sys.stderr); raise SystemExit(2)
