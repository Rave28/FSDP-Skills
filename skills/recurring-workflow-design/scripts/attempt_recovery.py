"""Local pure-computation attempt journal. Does not dispatch or authorize effects.

Trusted single coordinating host supplies actual input identity, producer identity,
validator, quiescence and replay policy. SQLite fences current result publication,
not remote actions or provider requests. Use the existing effect replay separately.
"""
import hashlib,json,re,sqlite3,stat
from contextlib import contextmanager
from pathlib import Path

MAX_BYTES=4_000_000

def sha(data): return hashlib.sha256(data).hexdigest()
def need(ok,message):
    if not ok: raise ValueError(message)
def is_digest(x): return isinstance(x,str) and re.fullmatch('[0-9a-f]{64}',x) is not None
def identity(x): return isinstance(x,str) and 0<len(x)<=256 and bool(x.strip())
def request_json(r):
    need(isinstance(r,dict) and set(r)=={'slot','revision','producer','input_sha256','contract_sha256','pure_replay_safe'},'exact request fields required')
    need(all(identity(r[k]) for k in ('slot','revision','producer')),'invalid request identity')
    need(all(is_digest(r[k]) for k in ('input_sha256','contract_sha256')) and type(r['pure_replay_safe']) is bool,'invalid request digest or policy')
    return json.dumps(r,sort_keys=True,separators=(',',':'),ensure_ascii=False)

class Journal:
    def __init__(self,path):
        self.db=sqlite3.connect(path,isolation_level=None,timeout=5)
        self.db.row_factory=sqlite3.Row
        self.db.execute('PRAGMA foreign_keys=ON')
        self.db.execute('PRAGMA synchronous=FULL')
        self.db.executescript('''
        CREATE TABLE IF NOT EXISTS jobs(slot TEXT, revision TEXT, request TEXT NOT NULL,
          state TEXT NOT NULL, generation INTEGER NOT NULL DEFAULT 0,
          PRIMARY KEY(slot,revision));
        CREATE TABLE IF NOT EXISTS heads(slot TEXT PRIMARY KEY, revision TEXT NOT NULL,
          FOREIGN KEY(slot,revision) REFERENCES jobs(slot,revision));
        CREATE TABLE IF NOT EXISTS attempts(slot TEXT, revision TEXT, generation INTEGER,
          raw BLOB, raw_sha256 TEXT, PRIMARY KEY(slot,revision,generation),
          FOREIGN KEY(slot,revision) REFERENCES jobs(slot,revision));
        CREATE TABLE IF NOT EXISTS events(seq INTEGER PRIMARY KEY, slot TEXT, revision TEXT,
          kind TEXT, generation INTEGER);''')
    def close(self): self.db.close()
    def __enter__(self): return self
    def __exit__(self,*args): self.close()
    @contextmanager
    def tx(self):
        self.db.execute('BEGIN IMMEDIATE')
        try: yield
        except BaseException:
            self.db.rollback();raise
        else: self.db.commit()
    def _job(self,s,r):
        j=self.db.execute('SELECT * FROM jobs WHERE slot=? AND revision=?',(s,r)).fetchone()
        need(j is not None,'unknown request');return j
    def _head(self,s):
        row=self.db.execute('SELECT revision FROM heads WHERE slot=?',(s,)).fetchone()
        return None if row is None else row[0]
    def _attempt(self,s,r,g):
        need(type(g) is int and g>0,'invalid generation')
        a=self.db.execute('SELECT * FROM attempts WHERE slot=? AND revision=? AND generation=?',(s,r,g)).fetchone()
        need(a is not None,'unknown attempt');return a
    def _event(self,s,r,kind,g=0):self.db.execute('INSERT INTO events(slot,revision,kind,generation) VALUES(?,?,?,?)',(s,r,kind,g))
    def _update(self,s,r,state):self.db.execute('UPDATE jobs SET state=? WHERE slot=? AND revision=?',(state,s,r))
    def _active(self,j): return self._head(j['slot'])==j['revision'] and j['state']!='CANCELLED'
    def admit(self,request,previous=None):
        body=request_json(request);s,r=request['slot'],request['revision']
        with self.tx():
            old=self.db.execute('SELECT request FROM jobs WHERE slot=? AND revision=?',(s,r)).fetchone()
            if old is not None:
                need(old[0]==body,'same revision has changed request')
                return 'DUPLICATE' # never roll back the head
            need(self._head(s)==previous,'current revision changed; explicit predecessor required')
            self.db.execute('INSERT INTO jobs VALUES(?,?,?,?,0)',(s,r,body,'QUEUED'))
            self.db.execute('INSERT INTO heads VALUES(?,?) ON CONFLICT(slot) DO UPDATE SET revision=excluded.revision',(s,r))
            self._event(s,r,'ADMIT');return 'ADMITTED'
    def claim(self,s,r):
        with self.tx():
            j=self._job(s,r);need(self._active(j) and j['state']=='QUEUED','not a current queued request')
            g=j['generation']+1
            self.db.execute('INSERT INTO attempts VALUES(?,?,?,NULL,NULL)',(s,r,g))
            self.db.execute('UPDATE jobs SET state=?,generation=? WHERE slot=? AND revision=?',('RUNNING',g,s,r));self._event(s,r,'CLAIM',g);return g
    def capture(self,s,r,g,raw):
        need(type(raw) is bytes and len(raw)<=MAX_BYTES,'bounded bytes required')
        with self.tx():
            j=self._job(s,r);a=self._attempt(s,r,g)
            if a['raw'] is not None:
                need(a['raw']==raw,'conflicting immutable capture');return 'DUPLICATE'
            self.db.execute('UPDATE attempts SET raw=?,raw_sha256=? WHERE slot=? AND revision=? AND generation=?',(raw,sha(raw),s,r,g))
            current=self._active(j) and j['generation']==g and j['state']=='RUNNING'
            status='CAPTURED_CURRENT' if current else 'CAPTURED_HISTORICAL';self._event(s,r,status,g);return status
    def publish(self,s,r,g,contract_sha256,validator):
        # Read/check before validation; no DB write lock during caller's pure validator.
        with self.tx():
            j=self._job(s,r);a=self._attempt(s,r,g)
            need(self._active(j) and j['generation']==g and j['state'] in ('RUNNING','PUBLISHED'),'not a current publishable attempt')
            need(is_digest(contract_sha256) and contract_sha256==json.loads(j['request'])['contract_sha256'],'independent validation contract mismatch')
            raw=a['raw'];need(raw is not None and sha(raw)==a['raw_sha256'],'missing or inconsistent raw capture')
            if j['state']=='PUBLISHED':return 'ALREADY_PUBLISHED'
        valid=validator(raw) is True
        with self.tx():
            j=self._job(s,r);a=self._attempt(s,r,g)
            need(self._active(j) and j['generation']==g and a['raw']==raw and a['raw_sha256']==sha(raw),'publication fence changed')
            if j['state']=='PUBLISHED':return 'ALREADY_PUBLISHED'
            need(j['state']=='RUNNING','publication closed')
            if not valid:
                self._event(s,r,'REJECTED_RESULT',g);return 'REJECTED_RESULT'
            self._update(s,r,'PUBLISHED');self._event(s,r,'PUBLISHED',g);return 'PUBLISHED'
    def retry_pure(self,s,r,*,old_stopped,current_safe):
        with self.tx():
            j=self._job(s,r);need(self._active(j) and j['state']=='RUNNING','not a current unresolved attempt')
            a=self._attempt(s,r,j['generation'])
            need(a['raw'] is None and old_stopped is True and current_safe is True and json.loads(j['request'])['pure_replay_safe'],'no admissible pure replay')
            self._update(s,r,'QUEUED');self._event(s,r,'PURE_RETRY_ADMITTED',j['generation'])
    def cancel(self,s,r):
        with self.tx():
            j=self._job(s,r)
            if j['state']!='CANCELLED':
                self._update(s,r,'CANCELLED');self._event(s,r,'CANCELLED',j['generation'])
    def result(self,s,r,*,historical=False):
        # Historical passive reads never dispatch. Only actual published captures qualify.
        with self.tx():
            j=self._job(s,r)
            if not historical and (not self._active(j) or j['state']!='PUBLISHED'):return None
            found=self.db.execute("SELECT generation FROM events WHERE slot=? AND revision=? AND kind='PUBLISHED' ORDER BY seq DESC LIMIT 1",(s,r)).fetchone()
            if found is None:return None
            a=self._attempt(s,r,found[0]);need(a['raw'] is not None and sha(a['raw'])==a['raw_sha256'],'inconsistent published capture');return a['raw']
    def snapshot(self):
        with self.tx():
            return {k:[dict(x) for x in self.db.execute(q)] for k,q in {
                'jobs':'SELECT * FROM jobs ORDER BY slot,revision','heads':'SELECT * FROM heads ORDER BY slot',
                'attempts':'SELECT slot,revision,generation,raw_sha256 FROM attempts ORDER BY slot,revision,generation',
                'events':'SELECT * FROM events ORDER BY seq'}.items()}

def observe_file(path,expected_sha256,quiescent):
    """Inspect a trusted local disposable destination, never write or grant permission.

    Quiescence is caller-established (e.g. child exited and no other writer).
    A matching snapshot is not a count of writes or future-effect exclusion.
    This is not a security boundary for adversarial paths or concurrent replacement.
    """
    need(is_digest(expected_sha256) and type(quiescent) is bool,'expected digest and quiescence required')
    p=Path(path)
    try:
        mode=p.lstat().st_mode
        if not stat.S_ISREG(mode):return {'status':'UNRESOLVED','sha256':None}
        with p.open('rb') as f:raw=f.read(MAX_BYTES+1)
        if len(raw)>MAX_BYTES:return {'status':'UNRESOLVED','sha256':None}
        actual=sha(raw);return {'status':'MATCH' if actual==expected_sha256 else 'CONFLICT','sha256':actual}
    except FileNotFoundError:return {'status':'ABSENT_QUIESCENT' if quiescent else 'ABSENT_UNKNOWN','sha256':None}
    except OSError:return {'status':'UNRESOLVED','sha256':None}
