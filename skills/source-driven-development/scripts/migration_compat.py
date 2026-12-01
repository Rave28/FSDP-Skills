#!/usr/bin/env python3
"""Exact flat-record compatibility, bounded patch and loss-aware recovery.
Pure local transformations. Caller owns atomic storage, authentication and scope.
"""
import copy
import hashlib
import json
import sys
from pathlib import Path


class MigrationError(ValueError):
    pass


def require(ok, message):
    if not ok:
        raise MigrationError(message)


def encoded(value):
    return json.dumps(value,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode('utf-8')


def digest(value):
    return hashlib.sha256(encoded(value)).hexdigest()


def strict_json(text):
    def pairs(items):
        out={}
        for k,v in items:
            require(k not in out,'duplicate JSON key')
            out[k]=v
        return out
    def invalid_constant(_):
        raise MigrationError('nonfinite JSON')
    return json.loads(text,object_pairs_hook=pairs,parse_constant=invalid_constant)


def obj(value, keys=None):
    require(type(value) is dict and all(type(k) is str and k for k in value),'expected string-keyed object')
    if keys is not None:
        require(set(value)==set(keys),'unexpected or missing fields')
    return value


def eq(a,b):
    return type(a) is type(b) and a==b


class Contract:
    def __init__(self,spec):
        obj(spec,{'scope','key','fields','legacy_fields','legacy_allowed','writable','write_guard'})
        self._spec=copy.deepcopy(spec)
        s=self._spec
        require(type(s['scope']) is str and s['scope'].strip(),'missing storage epoch/scope')
        self._fields=obj(s['fields']); require(1<=len(self._fields)<=128,'field limit')
        self._key=s['key']; require(type(self._key) is str and self._key in self._fields,'bad key')
        for k,f in self._fields.items():
            obj(f); require('type' in f and set(f)<= {'type','optional','nullable','enum'},'bad field definition')
            require(f['type'] in ('string','integer','boolean'),'unsupported field type')
            require(all(type(f.get(n,False)) is bool for n in ('optional','nullable')),'bad field flags')
            if 'enum' in f:
                require(type(f['enum']) is list and bool(f['enum']),'empty enum')
                for v in f['enum']: self._validate_value(k,v,enum=False)
        keydef=self._fields[self._key]
        require(keydef['type']=='string' and not keydef.get('optional') and not keydef.get('nullable'),'key must be required string')
        self._mapping=obj(s['legacy_fields'])
        require(all(type(v) is str and v in self._fields for v in self._mapping.values()),'unknown target field')
        require(len(set(self._mapping.values()))==len(self._mapping),'mapping collision')
        require(self._key in self._mapping.values(),'missing legacy identity')
        self._mapped=set(self._mapping.values()); self._legacy_key=next(k for k,v in self._mapping.items() if v==self._key)
        require(not any(self._fields[v].get('optional') for v in self._mapped),'legacy projection must be total on mapped fields')
        self._allowed=obj(s['legacy_allowed']); require(set(self._allowed)<=set(self._mapping),'unknown legacy field constraint')
        for k,vs in self._allowed.items():
            require(type(vs) is list and bool(vs),'invalid legacy values')
            for v in vs:self._validate_value(self._mapping[k],v)
        writable=s['writable']; require(type(writable) is list and all(type(k) is str for k in writable),'bad writable fields')
        self._writable=set(writable)
        require(len(self._writable)==len(writable) and self._writable<=set(self._mapping)-{self._legacy_key},'identity or unknown field writable')
        self._guard=obj(s['write_guard']);require(set(self._guard)<=set(self._fields),'unknown guard field')
        for k,v in self._guard.items(): self._validate_value(k,v)
        # Legacy edits may not change the conditions that permit their own use.
        require(not ({self._mapping[k] for k in self._writable}&set(self._guard)),'guard field writable')
        self.contract_sha256=digest(s)

    def _validate_value(self,k,v,enum=True):
        f=self._fields[k]
        require(v is None and f.get('nullable',False) or type(v) is {'string':str,'integer':int,'boolean':bool}[f['type']],f'invalid value type: {k}')
        if enum and 'enum' in f:
            require(any(eq(v,a) for a in f['enum']),f'invalid enum: {k}')
        if type(v) is str: require(len(v)<=65536,'string limit')

    def validate(self,e):
        obj(e,{'revision','record'}); require(type(e['revision']) is int and 1<=e['revision']<2**63,'invalid revision')
        r=obj(e['record']); required={k for k,f in self._fields.items() if not f.get('optional')}
        require(required<=set(r)<=set(self._fields),'canonical fields mismatch')
        for k,v in r.items(): self._validate_value(k,v)
        require(bool(r[self._key].strip()),'blank identity')
        return copy.deepcopy(e)

    def _legacy(self,old,partial=False):
        obj(old)
        require(set(old)<=set(self._mapping) if partial else set(old)==set(self._mapping),'legacy fields mismatch')
        for k,v in old.items():
            self._validate_value(self._mapping[k],v)
            if k in self._allowed:
                require(any(eq(v,a) for a in self._allowed[k]),f'unrepresentable legacy value: {k}')
        return {self._mapping[k]:v for k,v in old.items()}

    def upgrade(self,old,additions):
        r=self._legacy(old);obj(additions)
        require(not set(additions)&self._mapped,'additions overwrite old fields')
        return self.validate({'revision':1,'record':{**r,**additions}})

    def view(self,e):
        e=self.validate(e); r=e['record'];old={k:r[v] for k,v in self._mapping.items()}
        self._legacy(old)
        token=digest({'contract_sha256':self.contract_sha256,'envelope':e})
        return {'record':old,'token':token,'revision':e['revision']}

    def patch(self,current,token,changes):
        e=self.validate(current); expected=self.view(e)['token'];require(type(token) is str and token==expected,'stale or wrong-scope token')
        obj(changes);require(bool(changes) and set(changes)<=self._writable,'legacy write outside declared mutable fields')
        r=e['record'];require(all(k in r and eq(r[k],v) for k,v in self._guard.items()),'legacy write guard not satisfied')
        new={'revision':e['revision']+1,'record':{**r,**self._legacy(changes,partial=True)}}
        return self.validate(new)

    def snapshot(self,records):
        require(type(records) is list and len(records)<=10000,'record limit')
        rows=[self.validate(e) for e in records];ids=[e['record'][self._key] for e in rows]
        require(len(set(ids))==len(ids),'duplicate identity')
        return sorted(rows,key=lambda e:e['record'][self._key])

    def export(self,records):
        snapshot=self.snapshot(records)
        return {'contract_sha256':self.contract_sha256,'snapshot_sha256':digest(snapshot),
                'legacy_mode':'READ_ONLY_PROJECTION','rows':[
                    {'revision':e['revision'],'legacy':self.view(e)['record'],
                     'residual':{k:v for k,v in e['record'].items() if k not in self._mapped}}
                    for e in snapshot]}

    def recover(self,bundle,expected_snapshot_sha256):
        obj(bundle,{'contract_sha256','snapshot_sha256','legacy_mode','rows'})
        require(bundle['contract_sha256']==self.contract_sha256,'wrong recovery contract')
        require(bundle['legacy_mode']=='READ_ONLY_PROJECTION','invalid legacy mode')
        require(type(expected_snapshot_sha256) is str and bundle['snapshot_sha256']==expected_snapshot_sha256,'recovery not bound to expected current snapshot')
        rows=bundle['rows'];require(type(rows) is list and len(rows)<=10000,'record limit');out=[]
        for e in rows:
            obj(e,{'revision','legacy','residual'});r=self._legacy(e['legacy']);extra=obj(e['residual'])
            require(not set(extra)&self._mapped,'residual overwrites mapped field')
            out.append({'revision':e['revision'],'record':{**r,**extra}})
        out=self.snapshot(out);require(digest(out)==expected_snapshot_sha256,'recovery content mismatch');return out


def main():
    if len(sys.argv)!=2: raise MigrationError('usage: migration_compat.py EXAMPLE.json')
    p=Path(sys.argv[1]);require(p.stat().st_size<=4_000_000,'input too large')
    d=strict_json(p.read_text(encoding='utf-8'));obj(d,{'contract','legacy','additions','patch'})
    c=Contract(d['contract']);first=c.upgrade(d['legacy'],d['additions']);v=c.view(first);second=c.patch(first,v['token'],d['patch']);b=c.export([second]);
    print(json.dumps({'initial_view':v,'patched':second,'recovery':b,'restored':c.recover(b,digest(c.snapshot([second]))),'authority':'NOT_GRANTED'},indent=2,sort_keys=True,ensure_ascii=False))


if __name__=='__main__':
    try:main()
    except (MigrationError,ValueError,TypeError,KeyError,OSError) as e:
        print('invalid input: '+str(e),file=sys.stderr);sys.exit(2)
