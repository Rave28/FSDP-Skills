"""Pure slot-level virtual edit lens. No filesystem writes, no commit authorization.
The caller supplies complete semantic dependencies; this cannot infer them.
"""
from dataclasses import dataclass, replace
import hashlib

@dataclass(frozen=True)
class Slot:
    id: str
    protected: bool
    text: str

@dataclass(frozen=True)
class Proposal:
    layout: tuple
    target: str
    expected: tuple
    replacement: str


def digest(slot):
    return hashlib.sha256(slot.text.encode('utf-8')).hexdigest()


def layout(doc):
    ids = [s.id for s in doc]
    if len(set(ids)) != len(ids) or any(not i for i in ids):
        raise ValueError('unique, nonempty IDs required')
    return tuple((s.id,s.protected) for s in doc)


def create_view(doc):
    layout(doc)
    return [{"id":s.id,"sealed":True,"digest":digest(s)} if s.protected else
            {"id":s.id,"sealed":False,"text":s.text} for s in doc]


def propose(doc,target,new,deps):
    index = {s.id:s for s in doc}
    shape = layout(doc)
    if target not in index or index[target].protected or not isinstance(new,str):
        raise ValueError('target not editable')
    needed = {target,*deps}
    if not needed <= index.keys():
        raise ValueError('unknown dependency')
    return Proposal(shape,target,tuple((i,digest(index[i])) for i in sorted(needed)),new)


def apply(current,p,*,target,required_deps):
    """Rebase on admitted current slots; return candidate only. Atomic storage is outside model."""
    try:
        shape = layout(current)
        index = {s.id:s for s in current}
        expected = dict(p.expected)
        valid = (shape == p.layout and p.target == target and p.target in index and not index[p.target].protected
                 and isinstance(p.replacement,str) and len(expected)==len(p.expected)
                 and {target,*required_deps} <= expected.keys() and all(i in index and digest(index[i])==d for i,d in expected.items()))
    except (TypeError, ValueError, AttributeError):
        valid = False
    if not valid:
        return 'HOLD',current
    return 'PROPOSED',tuple(replace(s,text=p.replacement) if s.id==p.target else s for s in current)
