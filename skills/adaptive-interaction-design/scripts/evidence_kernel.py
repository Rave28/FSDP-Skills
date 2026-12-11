"""FEK/1. Finite scoped evidence kernel. No external I/O or arbitrary eval.

The evaluator, complete domain and fiber semantics must be admitted by caller.
Masks encode evidence about the SAME identified rows, not probabilities.
"""
from dataclasses import dataclass
from functools import cached_property
import hashlib,json,re

SCHEMA='ESCD11-FEK/1'
HEX=re.compile(r'[0-9a-f]{64}\Z')
def sha(b):return hashlib.sha256(b).hexdigest()
def canonical(x):return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode('utf-8')
def bits(m):
    while m:
        b=m&-m; yield b.bit_length()-1; m^=b

@dataclass(frozen=True)
class Domain:
    family:str
    revision:str
    rows:tuple
    def __post_init__(self):
        if not isinstance(self.family,str) or not self.family or not isinstance(self.revision,str) or not self.revision:raise ValueError('domain identity')
        if not isinstance(self.rows,tuple) or not self.rows:raise ValueError('empty or noncanonical domain')
        names=[]
        for r in self.rows:
            if not isinstance(r,tuple) or len(r)!=2 or not isinstance(r[0],str) or not r[0] or not isinstance(r[1],str) or not HEX.fullmatch(r[1]):raise ValueError('row identity/digest')
            names.append(r[0])
        if len(set(names))!=len(names):raise ValueError('duplicate stable row identity')
    @cached_property
    def full(self):return (1<<len(self.rows))-1
    @cached_property
    def pin(self):return sha(canonical([self.family,self.revision,self.rows]))

@dataclass(frozen=True)
class Bounds:
    lo:int
    hi:int
    def check(self,full):
        if type(self.lo)!=int or type(self.hi)!=int or self.lo<0 or self.hi<0 or (self.lo&~self.hi) or (self.hi&~full):raise ValueError('invalid evidence bounds')
        return self

def atom(a):return ('atom',a)
def AND(*e):return ('and',*e)
def OR(*e):return ('or',*e)
def NOT(e):return ('not',e)

def atoms(expr):
    """Validate explicit expression; stable first-use order, no eval."""
    seen={}
    def walk(e):
        if not isinstance(e,(list,tuple)) or not e:raise ValueError('expression')
        op=e[0]
        if op=='atom':
            if len(e)!=2 or not isinstance(e[1],str) or not e[1]:raise ValueError('atom')
            seen[e[1]]=None;return
        if op=='not' and len(e)==2:walk(e[1]);return
        if op in ('and','or') and len(e)>=3:
            for a in e[1:]:walk(a)
            return
        raise ValueError('operator/arity')
    walk(expr);return tuple(seen)

class Evidence:
    def __init__(self,domain,evaluator):
        if not isinstance(domain,Domain) or not isinstance(evaluator,str) or not evaluator:raise ValueError('evidence scope')
        self.domain=domain;self.evaluator=evaluator;self._facts={}
    def fact(self,a):return self._facts.get(a,Bounds(0,self.domain.full))
    def admit(self,a,b):
        if not isinstance(a,str) or not a or not isinstance(b,Bounds):raise ValueError('atom evidence')
        b.check(self.domain.full);old=self.fact(a)
        self._facts[a]=Bounds(old.lo|b.lo,old.hi&b.hi).check(self.domain.full)
    def evaluate(self,e):
        atoms(e);f=self.domain.full
        def go(x):
            if x[0]=='atom':return self.fact(x[1])
            if x[0]=='not':
                b=go(x[1]);return Bounds(f^b.hi,f^b.lo)
            a=Bounds(f,f) if x[0]=='and' else Bounds(0,0)
            for z in x[1:]:
                b=go(z)
                a=Bounds(a.lo&b.lo,a.hi&b.hi) if x[0]=='and' else Bounds(a.lo|b.lo,a.hi|b.hi)
            return a
        return go(e)
    def summary(self,e):
        b=self.evaluate(e);f=self.domain.full
        return {'domain_pin':self.domain.pin,'evaluator':self.evaluator,'expression':e,'lower_count':b.lo.bit_count(),'upper_count':b.hi.bit_count(),'unknown_count':(b.hi^b.lo).bit_count(),'status':'NO_MATCH' if not b.hi else 'EXACT' if b.lo==b.hi else 'PARTIAL','existence':'WITNESS' if b.lo else 'NO_MATCH' if not b.hi else 'UNKNOWN','witness_ids':[self.domain.rows[i][0] for i in bits(b.lo)],'lo_hex':hex(b.lo),'hi_hex':hex(b.hi)}
    def plan_many(self,exprs,max_rows=None):
        """Compile a joint batch for *separate* target expressions, without I/O.
        The returned footprint counts unique record reads, not just leaf evaluations.
        """
        if max_rows is not None and (type(max_rows)!=int or max_rows<0):raise ValueError('row budget')
        needs={}; union=0
        for e in exprs:
            aa=atoms(e);b=self.evaluate(e);u=b.hi^b.lo
            for a in aa:
                f=self.fact(a);q=u&(f.hi^f.lo)
                if q:needs[a]=needs.get(a,0)|q;union|=q
        ii=list(bits(union));ii=ii if max_rows is None else ii[:max_rows]
        req=[]
        for i in ii:
            k,h=self.domain.rows[i];need=tuple(a for a,m in needs.items() if m&(1<<i))
            if not need:raise ValueError('unresolved expression without unknown atom')
            req.append((k,h,need))
        return tuple(req)
    def _acquire(self,req,reader):
        if not req:return
        f=self.domain.full;index={k:i for i,(k,h) in enumerate(self.domain.rows)}
        lookup={k:(index[k],h,set(aa)) for k,h,aa in req}
        raw=reader(req);received=set();true={};false={}
        for k,h,vals in raw:
            if k not in lookup or k in received:raise ValueError('unexpected/duplicate record')
            i,expected,need=lookup[k]
            if h!=expected or not isinstance(vals,dict) or set(vals)!=need or any(type(v)!=bool for v in vals.values()):raise ValueError('row digest or evaluator output mismatch')
            received.add(k)
            for a,v in vals.items():
                q=true if v else false;q[a]=q.get(a,0)|(1<<i)
        if received!=set(lookup):raise ValueError('incomplete batch')
        # Validate full batch before replacing any facts.
        new=self._facts.copy()
        for a in set(true)|set(false):
            old=self.fact(a);new[a]=Bounds(old.lo|true.get(a,0),old.hi&~false.get(a,0)).check(f)
        self._facts=new
    def refine_many(self,exprs,reader,max_rows=None):
        """Acquire only root-unresolved row/atom obligations across all expressions.
        The adapter supplies exact booleans on the complete requested row pins.
        No source access is attempted when the compiled footprint is empty.
        """
        ee=tuple(exprs);req=self.plan_many(ee,max_rows)
        self._acquire(req,reader)
        return [self.evaluate(e) for e in ee]
    def refine(self,e,reader,max_rows=None):
        return self.refine_many((e,),reader,max_rows)[0]
    def resolve_many(self,exprs,selective_reader,bulk_reader,row_bytes,full_bytes,max_rows=None):
        """Byte-payload routing only. No runtime-optimality or permission inference.
        Bulk callback must be explicitly supplied and is never chosen under a row budget.
        A missing callback means unavailable; no silent external action.
        """
        ee=tuple(exprs);req=self.plan_many(ee,max_rows)
        if type(full_bytes)!=int or full_bytes<0:raise ValueError('full source extent')
        if any(k not in row_bytes or type(row_bytes[k])!=int or row_bytes[k]<0 for k,_,_ in req):raise ValueError('record byte extent')
        n=sum(row_bytes[k] for k,_,_ in req)
        bulk_ok=bulk_reader is not None and max_rows is None
        if not req:mode='NO_READ';reader=None
        elif bulk_ok and (selective_reader is None or n>=full_bytes):mode='BULK';reader=bulk_reader
        elif selective_reader is not None:mode='SELECTIVE';reader=selective_reader
        else:mode='UNRESOLVED_NO_ACCESS';reader=None
        if reader is not None:self._acquire(req,reader)
        return [self.evaluate(e) for e in ee],{'mode':mode,'planned_unique_rows':len(req),'planned_row_payload_bytes':n,'full_payload_bytes':full_bytes,'atom_obligations':sum(len(a) for _,_,a in req),'cost_rule':'Prefer fewer returned payload bytes; bulk if equal; row budget prohibits bulk'}
    def rebind(self,new_domain,new_evaluator):
        out=Evidence(new_domain,new_evaluator)
        if self.domain.family!=new_domain.family or self.evaluator!=new_evaluator:return out
        new_idx={row:i for i,row in enumerate(new_domain.rows)}
        # This is safe only for row-local predicates whose full semantic inputs are pinned.
        mapping={i:new_idx[row] for i,row in enumerate(self.domain.rows) if row in new_idx}
        for a,b in self._facts.items():
            lo=no=0
            for i,j in mapping.items():
                if b.lo&(1<<i):lo|=1<<j
                if not b.hi&(1<<i):no|=1<<j
            out.admit(a,Bounds(lo,new_domain.full^no))
        return out
    def dump(self):
        return canonical({'schema':SCHEMA,'domain_pin':self.domain.pin,'evaluator':self.evaluator,'facts':{a:[hex(b.lo),hex(b.hi)] for a,b in self._facts.items()}})
    def fact_count(self):
        return sum(b.lo.bit_count()+(self.domain.full^b.hi).bit_count() for b in self._facts.values())

def load_packet(raw,expected_sha,domain,evaluator):
    if not isinstance(raw,bytes) or not isinstance(expected_sha,str) or sha(raw)!=expected_sha:raise ValueError('packet identity mismatch')
    try:
        def unique(pairs):
            d={}
            for k,v in pairs:
                if k in d:raise ValueError('duplicate packet key')
                d[k]=v
            return d
        j=json.loads(raw,object_pairs_hook=unique)
        if set(j)!={'schema','domain_pin','evaluator','facts'} or j['schema']!=SCHEMA or j['domain_pin']!=domain.pin or j['evaluator']!=evaluator or not isinstance(j['facts'],dict):raise ValueError('packet scope')
        e=Evidence(domain,evaluator)
        for a,v in j['facts'].items():
            if not isinstance(v,list) or len(v)!=2 or any(not isinstance(x,str) or not re.fullmatch(r'0x[0-9a-f]+',x) for x in v):raise ValueError('mask representation')
            e.admit(a,Bounds(*(int(x,16) for x in v)))
        return e
    except (KeyError,TypeError,AttributeError,OverflowError) as exc:raise ValueError('invalid packet') from exc

class Fiber:
    """Complete map from fine row to coarse group, with admitted existential semantics."""
    def __init__(self,parent,child,mapping,relation_contract):
        if relation_contract!='EXISTS_SAME_ATOM_V1':raise ValueError('unsupported fiber contract')
        if parent.family!=child.family:raise ValueError('source family mismatch')
        if len(mapping)!=len(child.rows) or any(type(i)!=int or i<0 or i>=len(parent.rows) for i in mapping) or set(mapping)!=set(range(len(parent.rows))):raise ValueError('incomplete fiber')
        self.parent=parent;self.child=child;self.mapping=tuple(mapping);self.relation=relation_contract
        masks=[0]*len(parent.rows)
        for i,j in enumerate(mapping):masks[j]|=1<<i
        self.groups=tuple(masks)
        self.pin=sha(canonical([parent.pin,child.pin,self.mapping,self.relation]))
    def pullback(self,parent_evidence):
        if parent_evidence.domain.pin!=self.parent.pin:raise ValueError('parent evidence scope')
        out=Evidence(self.child,parent_evidence.evaluator)
        for a,b in parent_evidence._facts.items():
            lo=hi=0
            for j,g in enumerate(self.groups):
                if b.hi&(1<<j):hi|=g
                if b.lo&(1<<j) and g.bit_count()==1:lo|=g
            out.admit(a,Bounds(lo,hi))
        return out
    def aggregate(self,child_evidence):
        if child_evidence.domain.pin!=self.child.pin:raise ValueError('child evidence scope')
        out=Evidence(self.parent,child_evidence.evaluator)
        for a,b in child_evidence._facts.items():
            lo=hi=0
            for j,g in enumerate(self.groups):
                if g&b.lo:lo|=1<<j
                if g&b.hi:hi|=1<<j
            out.admit(a,Bounds(lo,hi))
        return out
