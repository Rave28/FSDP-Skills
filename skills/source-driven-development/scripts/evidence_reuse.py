"""Finite, public-synthetic evidence reuse model. No networking or authority inference.
Capture/Receipt/Projection are supplied by a trusted adapter in this model.
A digest is a binding, not authentication; do not deserialize arbitrary assertions as receipts.
"""
import hashlib
import json
from dataclasses import dataclass

EXTRACTOR = 'flat-json-v1'

def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()

@dataclass(frozen=True)
class Capture:
    key: tuple  # resource, representation variant, admitted disclosure scope
    digest: str
    etag: str
    body: bytes | None
    paired: bool

@dataclass(frozen=True)
class Receipt:
    key: tuple
    capture_digest: str
    sent_etag: str
    status: int
    returned_etag: str

@dataclass(frozen=True)
class Projection:
    key: tuple
    source_digest: str
    extractor: str
    facts: tuple


def make_capture(key, etag, body, paired=True):
    if len(key) != 3 or not all(isinstance(x,str) and x for x in key):
        raise ValueError('expected exact resource, variant and scope')
    if not isinstance(body,bytes):
        raise ValueError('exact response bytes required')
    return Capture(tuple(key),sha(body),etag,body,paired)


def extract(raw, fields):
    obj = json.loads(raw)
    if not isinstance(obj,dict):
        raise ValueError('flat object expected')
    return {k:obj[k] for k in fields if k in obj}


def project(c, fields):
    if c.body is None or sha(c.body) != c.digest:
        raise ValueError('capture bytes not available or inconsistent')
    facts = extract(c.body, fields)
    return Projection(c.key,c.digest,EXTRACTOR,tuple((k,json.dumps(v,sort_keys=True,allow_nan=False)) for k,v in sorted(facts.items())))


def strong_etag(tag):
    # Deliberately narrow RFC-compatible subset; no weak validators or wildcard.
    return isinstance(tag,str) and len(tag) >= 3 and tag[0]==tag[-1]=='"' and all(33 <= ord(x) <= 126 and x != '"' for x in tag[1:-1])


def decide(c, p, r, fields, raw, *, extractor=EXTRACTOR, allowed=True):
    """Return reuse route and exact declared values, not authorization to fetch or use externally."""
    if not allowed:
        return 'HOLD', {}
    # Conservative exact-representation model; 304 never proves derivation validity.
    if not (c.paired and strong_etag(c.etag) and r.key == c.key
            and r.capture_digest == c.digest and r.sent_etag == c.etag
            and r.status == 304 and r.returned_etag == c.etag
            and extractor == EXTRACTOR):
        return 'REACQUIRE', {}
    need = set(fields)
    if p is not None and (p.key,p.source_digest,p.extractor)==(c.key,c.digest,extractor):
        facts = dict(p.facts)
        if need <= facts.keys():
            return 'REUSE_PROJECTION', {k:json.loads(facts[k]) for k in sorted(need)}
    if raw is not None and sha(raw)==c.digest:
        out = extract(raw, sorted(need))
        if out.keys() == need:
            return 'REPROJECT_RAW', out
    return 'REACQUIRE', {}
