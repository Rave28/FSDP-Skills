"""Local SQLite fixture for effect-relative revalidation.
Not a live editor, general transaction adapter, permission system, or production safety proof.
All writers are assumed to honor the fixture's target-epoch and policy-version discipline.
"""
from dataclasses import dataclass
import sqlite3

FIELDS=('scope','policy_version','target_epoch','allocated','reserved','capacity','note')
MAX=10**9

def connect(path):
    c=sqlite3.connect(path,timeout=.05,isolation_level=None);c.row_factory=sqlite3.Row;return c

def init(path):
    c=connect(path)
    try:
        c.execute('CREATE TABLE allocation(id INTEGER PRIMARY KEY CHECK(id=1), scope TEXT NOT NULL, policy_version INTEGER NOT NULL, target_epoch INTEGER NOT NULL, allocated INTEGER NOT NULL, reserved INTEGER NOT NULL, capacity INTEGER NOT NULL, note TEXT NOT NULL)')
        c.execute('INSERT INTO allocation VALUES(1,?,?,?,?,?,?,?)',('fixture',1,0,30,40,100,'initial'))
    finally:c.close()

def row(c):
    r=c.execute('SELECT * FROM allocation WHERE id=1').fetchone()
    return dict(r) if r is not None else None

def read(path):
    c=connect(path)
    try:return row(c)
    finally:c.close()

def integer(x):return type(x) is int and 0<=x<=MAX

def valid(r):
    return (r is not None and all(integer(r[k]) for k in ('policy_version','target_epoch','allocated','reserved','capacity')) and r['allocated']+r['reserved']<=r['capacity'] and isinstance(r['scope'],str) and bool(r['scope']))

@dataclass(frozen=True)
class Proposal:
    scope:str
    policy_version:int
    target_epoch:int
    prior:int
    desired:int

def proposal(r,desired):
    if not valid(r) or not integer(desired) or desired+r['reserved']>r['capacity']:raise ValueError('inadmissible preview')
    return Proposal(r['scope'],r['policy_version'],r['target_epoch'],r['allocated'],desired)

def strict_guard(old,current):
    return all(old[k]==current[k] for k in ('scope','policy_version','target_epoch','allocated','reserved','capacity'))

def commit(path,p):
    if not isinstance(p,Proposal) or not all(integer(x) for x in (p.policy_version,p.target_epoch,p.prior,p.desired)) or not p.scope:return 'HOLD_INVALID_PROPOSAL'
    c=connect(path)
    def hold(status):c.rollback();return status
    try:
        c.execute('BEGIN IMMEDIATE') # read and effect inside a single SQLite writer transaction
        r=row(c)
        if not valid(r):return hold('HOLD_INVALID_STATE')
        if (r['scope'],r['policy_version'])!=(p.scope,p.policy_version):return hold('HOLD_SCOPE_POLICY')
        if (r['target_epoch'],r['allocated'])!=(p.target_epoch,p.prior):return hold('HOLD_STALE_TARGET')
        if p.desired+r['reserved']>r['capacity']:return hold('HOLD_CAPACITY')
        if r['target_epoch']>=MAX:return hold('HOLD_EPOCH_LIMIT')
        cur=c.execute('UPDATE allocation SET allocated=?, target_epoch=target_epoch+1 WHERE id=1 AND target_epoch=?',(p.desired,p.target_epoch))
        if cur.rowcount!=1:return hold('HOLD_STALE_TARGET')
        after=row(c)
        if not valid(after) or any(after[k]!=r[k] for k in ('reserved','capacity','scope','policy_version','note')) or after['allocated']!=p.desired or after['target_epoch']!=p.target_epoch+1:return hold('HOLD_POSTCONDITION')
        c.commit();return 'COMMITTED'
    except sqlite3.OperationalError as e:
        c.rollback()
        if (getattr(e,'sqlite_errorcode',0)&255) in (sqlite3.SQLITE_BUSY,sqlite3.SQLITE_LOCKED):return 'HOLD_BUSY'
        raise
    finally:c.close()

def change(path,**updates):
    # Fixture's independently scoped competing writer, not a general arbitrary SQL endpoint.
    if not updates or not set(updates)<=set(FIELDS)-{'target_epoch'}:raise ValueError('bad fixture update')
    c=connect(path)
    try:
        c.execute('BEGIN IMMEDIATE');r=row(c);n=dict(r,**updates)
        if 'allocated' in updates:n['target_epoch']+=1
        # A scope/policy revision must not recycle the old binding (ABA).
        if 'policy_version' in updates and (not integer(n['policy_version']) or n['policy_version']<=r['policy_version']):raise ValueError('policy version must increase')
        if n['scope']!=r['scope'] and 'policy_version' not in updates:n['policy_version']=r['policy_version']+1
        if not valid(n):raise ValueError('invalid fixture state')
        c.execute('UPDATE allocation SET '+','.join(k+'=?' for k in FIELDS)+' WHERE id=1',[n[k] for k in FIELDS]);c.commit()
    except BaseException:c.rollback();raise
    finally:c.close()
