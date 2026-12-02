"""Exact supplied local-mm point-zone and visit coverage; no GIS transformation or field observation."""
from datetime import datetime,timezone
from fractions import Fraction
from itertools import combinations
import hashlib,json,sys
from pathlib import Path

def sha(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=True,allow_nan=False).encode()).hexdigest()
def ts(x):
    if not isinstance(x,str):raise ValueError('timestamp string required')
    d=datetime.fromisoformat(x)
    if d.tzinfo is None:raise ValueError('timezone required')
    return d.astimezone(timezone.utc)
def q(x):
    if type(x) not in (str,int):raise ValueError('exact rational required')
    return Fraction(x)
def named(x):return isinstance(x,str) and bool(x.strip())
def idx(rows,k):
    if not isinstance(rows,list) or len(rows)>10000:raise ValueError('bounded list required')
    out={}
    for r in rows:
        v=r.get(k)
        if not named(v) or v in out:raise ValueError('missing or duplicate '+k)
        out[v]=r
    return out

def audit(plan,records,cutoff):
    cut=ts(cutoff);st=idx(plan['stations'],'id');vs=idx(plan['visits'],'id');rs=idx(records,'observation_id');idx(records,'event_id')
    if not st or not vs or len(st)>200 or not all(named(plan.get(k)) for k in ('plan_id','revision')):raise ValueError('plan identity/station/visit bounds')
    rect={}; windows={}
    for i,s in st.items():
        if not named(s['revision']) or not named(s['quantity']) or s['support_kind']!='POINT_ZONE' or not named(s['crs']) or not s['crs'].startswith('LOCAL_MM:') or not s['crs'][9:]:raise ValueError('explicit local-mm point-zone support required')
        x1,y1,x2,y2=map(q,s['bounds_mm'])
        if x1>=x2 or y1>=y2:raise ValueError('nonpositive support extent')
        rect[i]=(x1,y1,x2,y2)
    for a,b in combinations(st,2):
        if st[a]['crs']!=st[b]['crs']:continue
        x,y,X,Y=rect[a];u,v,U,V=rect[b]
        if not (X<u or U<x or Y<v or V<y):raise ValueError('overlapping or touching station zones; use a different model')
    for i,v in vs.items():
        if v['station_id'] not in st:raise ValueError('unknown station')
        a,b=ts(v['start']),ts(v['end'])
        if a>=b:raise ValueError('empty time window')
        windows[i]=(a,b)
    # Distinct obligations for one point cannot overlap in time: avoids aliasing a visit.
    by_station={i:[] for i in st}
    for i,v in vs.items():by_station[v['station_id']].append(windows[i])
    for ww in by_station.values():
        ww.sort()
        if any(a[1]>b[0] for a,b in zip(ww,ww[1:])):raise ValueError('overlapping visits at same station')
    matches={i:[] for i in vs};rejected=[]
    for oid,r in rs.items():
        z={'observation_id':oid,'event_id':r['event_id'],'record_sha256':sha(r)}
        try:
            vid=r['visit_id'];v=vs[vid];sid=v['station_id'];s=st[sid];a,b=windows[vid]
            if r['station_id']!=sid or r['support_sha256']!=sha(s) or r['support_revision']!=s['revision']:raise ValueError('stale/mismatched station support')
            if any(r[k]!=s[k] for k in ('crs','support_kind','quantity')):raise ValueError('coordinate or quantity support mismatch')
            if not named(r.get('source')):raise ValueError('source locator missing')
            obs,res,av=map(ts,(r['observed_at'],r['result_at'],r['available_at']))
            if not a<=obs<b or not obs<=res<=av<=cut:raise ValueError('outside visit or unavailable at cutoff')
            x,y=map(q,r['point_mm']);dx,dy=map(q,r['location_error_mm']);x1,y1,x2,y2=rect[sid]
            if min(dx,dy)<0 or not (x1<=x-dx<=x+dx<=x2 and y1<=y-dy<=y+dy<=y2):raise ValueError('location error region not fully contained')
            matches[vid].append(z)
        except (KeyError,TypeError,ValueError,ZeroDivisionError,OverflowError) as e:rejected.append(dict(z,visit_id=r.get('visit_id'),reason=str(e)))
    result=[]
    for i,v in vs.items():
        s=st[v['station_id']];m=matches[i]
        a,b=windows[i];status=('NOT_YET_DUE' if cut<a else 'OPEN_UNFILLED' if cut<b else 'MISSING') if not m else 'COVERED' if len(m)==1 else 'MULTIPLE_REVIEW'
        result.append({'visit_id':i,'station_id':v['station_id'],'quantity':s['quantity'],'support_sha256':sha(s),'status':status,'matches':m})
    return {'plan_sha256':sha(plan),'record_set_sha256':sha(records),'cutoff':cut.isoformat(),'visits':result,'rejected':rejected,'scope':'Supplied local point-zone coverage only; not area coverage, actual geolocation, sample representativeness or hydrologic connectivity.'}

if __name__=='__main__':
    x=json.loads(Path(sys.argv[1]).read_text());print(json.dumps(audit(x['plan'],x['records'],x['cutoff']),indent=2,sort_keys=True))
