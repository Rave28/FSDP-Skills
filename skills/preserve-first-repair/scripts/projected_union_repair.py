"""Exact target-projected set-union repair for fixed finite directed graphs.
Trusted complete snapshots and independently admitted previous report only.
This is not a reachability/path certificate, external source authenticator,
atomic write guard, or a solver for arbitrary recursive queries.
"""
from collections import deque
from dataclasses import dataclass
import hashlib
import json
import re


@dataclass(frozen=True)
class Snapshot:
    vertices: tuple
    edges: tuple
    atoms: tuple
    source_pin: str
    contract: str
    digest: str


@dataclass(frozen=True)
class Report:
    snapshot_digest: str
    values: tuple


@dataclass(frozen=True)
class Repair:
    report: Report
    region: tuple
    changed: tuple


def snapshot(vertices, edges, atoms, source_pin, contract):
    """Normalize a complete finite graph; row order binds stable vertex identity.

    Source and contract identities must be admitted independently of this helper.
    The graph and atom rows are finite iterables, not missing-data placeholders.
    """
    v=tuple(vertices); n=len(v)
    if (not n or any(type(x) is not str or not x for x in v)
            or len(set(v))!=n or type(contract) is not str or not contract
            or type(source_pin) is not str or not re.fullmatch('[0-9a-f]{64}',source_pin)):
        raise ValueError('invalid universe/source/contract')
    edges=tuple(edges); atoms=tuple(atoms)
    if len(edges)!=n or len(atoms)!=n:raise ValueError('complete rows required')
    g=[]; a=[]
    for er, ar in zip(edges,atoms):
        if isinstance(er,(str,bytes)) or isinstance(ar,(str,bytes)):
            raise ValueError('rows must be collections, not scalar strings')
        er=tuple(er); ar=tuple(ar)
        if any(type(j) is not int or not 0<=j<n for j in er):
            raise ValueError('invalid edge endpoint')
        if any(type(x) is not str or not x for x in ar):raise ValueError('invalid atom')
        g.append(tuple(sorted(set(er)))); a.append(frozenset(ar))
    payload=['PROJECTED_REFLEXIVE_UNION_V1',source_pin,contract,v,g,[sorted(x) for x in a]]
    digest=hashlib.sha256(json.dumps(payload,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
    return Snapshot(v,tuple(g),tuple(a),source_pin,contract,digest)


def _reverse(g):
    rev=[[] for _ in g]
    for u,row in enumerate(g):
        for v in row:rev[v].append(u)
    return rev


def _ancestors(rev,seeds):
    seen=set(seeds); stack=list(seen)
    while stack:
        for u in rev[stack.pop()]:
            if u not in seen:seen.add(u);stack.append(u)
    return seen


def _solve_region(s, region, retained=None):
    """Compute the least reachability-union solution via current SCCs.

    Outside values are admissible only with the no-return boundary theorem.
    No full reachability masks or origin-distinguished atom identities required.
    """
    g=s.edges; a=s.atoms; R=set(region)
    result=list(retained) if retained is not None else [None]*len(g)
    if not R:return tuple(result)
    rev={u:[] for u in R}; seen=set(); finish=[]
    for u in R:
        for v in g[u]:
            if v in R:rev[v].append(u)
    for u in sorted(R):
        if u in seen:continue
        seen.add(u); stack=[(u,iter(g[u]))]
        while stack:
            v,it=stack[-1]
            try:w=next(it)
            except StopIteration:stack.pop();finish.append(v);continue
            if w in R and w not in seen:
                seen.add(w);stack.append((w,iter(g[w])))
    comp={}; groups=[]
    for u in reversed(finish):
        if u in comp:continue
        i=len(groups);comp[u]=i;group=[];stack=[u]
        while stack:
            v=stack.pop();group.append(v)
            for w in rev[v]:
                if w not in comp:comp[w]=i;stack.append(w)
        groups.append(group)
    deps=[set() for _ in groups]; values=[set() for _ in groups]
    for i,group in enumerate(groups):
        for u in group:
            values[i].update(a[u])
            for v in g[u]:
                if v in R:
                    if comp[v]!=i:deps[i].add(comp[v])
                else:
                    if retained is None:raise ValueError('unbound region boundary')
                    values[i].update(retained[v])
    back=[[] for _ in groups]; remaining=list(map(len,deps))
    for i,ds in enumerate(deps):
        for j in ds:back[j].append(i)
    ready=deque(i for i,k in enumerate(remaining) if k==0);done=0
    while ready:
        i=ready.popleft();done+=1
        for j in back[i]:
            values[j].update(values[i]);remaining[j]-=1
            if remaining[j]==0:ready.append(j)
    if done!=len(groups):raise RuntimeError('invalid SCC condensation')
    frozen=[frozenset(x) for x in values]
    for u in R:result[u]=frozen[comp[u]]
    return tuple(result)


def compile_report(s):
    """Strong full recomputation for the same consumer output."""
    return Report(s.digest,_solve_region(s,range(len(s.vertices))))


def direct_report(s):
    """Independent direct oracle: traverse reverse edges once per distinct atom.

    Multiple origins of the same atom are joint initial seeds; set union, not
    multiplicity or path identity. This avoids a full per-vertex reachability map.
    """
    origins={}
    for u,row in enumerate(s.atoms):
        for a in row:origins.setdefault(a,[]).append(u)
    rev=_reverse(s.edges); values=[set() for _ in s.vertices]
    for a,seeds in origins.items():
        for u in _ancestors(rev,seeds):values[u].add(a)
    return Report(s.digest,tuple(map(frozenset,values)))


def verify_report(s,report):
    """Verify actual content via independent direct oracle, not digest alone."""
    return isinstance(report,Report) and report==direct_report(s)


def repair(old,new,previous):
    """Reuse a trusted previously verified report; exact current snapshots only.

    A changed identity/consumer requires fresh admission and full compilation.
    Snapshot digest binds the previous receipt, not the truth of its contents.
    When provenance or path witnesses are needed, validate them separately.
    """
    if old.vertices!=new.vertices or old.contract!=new.contract:
        raise ValueError('HOLD_CHANGED_UNIVERSE_OR_CONSUMER')
    if (not isinstance(previous,Report) or previous.snapshot_digest!=old.digest
            or len(previous.values)!=len(old.vertices)
            or any(not isinstance(x,frozenset) for x in previous.values)):
        raise ValueError('HOLD_STALE_OR_INVALID_REPORT')
    D={u for u in range(len(old.vertices)) if old.edges[u]!=new.edges[u] or old.atoms[u]!=new.atoms[u]}
    R=_ancestors(_reverse(old.edges),D)
    # Local boundary obligation. Outside rows cannot reach the repair region.
    for u in range(len(old.vertices)):
        if u not in R and (old.edges[u]!=new.edges[u] or old.atoms[u]!=new.atoms[u]
                           or any(v in R for v in new.edges[u])):
            raise RuntimeError('invalid preserved boundary')
    values=_solve_region(new,R,previous.values)
    changed=tuple(u for u in sorted(R) if values[u]!=previous.values[u])
    return Repair(Report(new.digest,values),tuple(sorted(R)),changed)
