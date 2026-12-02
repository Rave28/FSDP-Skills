"""Conditional fixed-point monitoring recovery; not a field model or a route engine."""
from datetime import datetime, timezone
from fractions import Fraction
from itertools import combinations
from pathlib import Path
import hashlib
import json
import sys


def sha(x):
    return hashlib.sha256(json.dumps(x, sort_keys=True, separators=(',', ':'), ensure_ascii=True, allow_nan=False).encode()).hexdigest()


def q(x):
    if type(x) not in (int, str):
        raise ValueError('exact integer or rational string required')
    return Fraction(x)


def nonnegative(x):
    x = q(x)
    if x < 0:
        raise ValueError('negative bound')
    return x


def ts(x):
    if not isinstance(x, str):
        raise ValueError('timestamp string required')
    d = datetime.fromisoformat(x)
    if d.tzinfo is None:
        raise ValueError('timezone required')
    return d.astimezone(timezone.utc)


def seconds(a, b):
    d = abs(ts(a) - ts(b))
    return Fraction(d.days * 86400 + d.seconds) + Fraction(d.microseconds, 1000000)


def named(x):
    return isinstance(x, str) and bool(x.strip())


def index(rows, key='id', cap=10000):
    if not isinstance(rows, list) or len(rows) > cap:
        raise ValueError('bounded row list required: ' + key)
    out = {}
    for r in rows:
        if not isinstance(r, dict) or not named(r.get(key)) or r[key] in out:
            raise ValueError('missing or duplicate ' + key)
        out[r[key]] = r
    return out


def point(p, nonneg=False):
    if not isinstance(p, list) or len(p) != 2:
        raise ValueError('two-dimensional point required')
    return tuple((nonnegative if nonneg else q)(v) for v in p)


def inside(station, p, e):
    x, y = point(p)
    dx, dy = point(e, True)
    a, b, c, d = map(q, station['bounds_mm'])
    return a <= x-dx <= x+dx <= c and b <= y-dy <= y+dy <= d


def radius(target, bridge, source_point, position_error, at, measurement_radius):
    """Worst-case L1 position distance including rectangular location uncertainty."""
    x, y = point(source_point)
    X, Y = point(target['point_mm'])
    dx, dy = point(position_error, True)
    return (nonnegative(measurement_radius) + nonnegative(bridge['datum_radius'])
            + nonnegative(bridge['spatial_rate']) * (abs(x-X)+abs(y-Y)+dx+dy)
            + nonnegative(bridge['temporal_rate']) * seconds(at, target['at']))


def bridge_applies(b, t, s, config, at, cutoff, kind):
    if not (b['status'] == 'ADMITTED' and b['evidence_kind'] == kind
            and b['target_sha256'] == sha(t) and b['station_sha256'] == sha(s)
            and b['configuration_sha256'] == sha(config)
            and b['source_datum_id'] == config['binding'].get('datum_id')
            and named(b['source']) and ts(b['available_at']) <= cutoff
            and t['crs'] == s['crs'] and t['quantity'] == s['quantity'] == config['quantity']
            and t['unit'] == config['unit']):
        return False
    start, end = ts(b['valid_from']), ts(b['valid_until'])
    return start <= min(ts(t['at']), ts(at)) and max(ts(t['at']), ts(at)) < end


def calibration_radius(c, p, at, cutoff, kind):
    """Prospective bound only; no synthetic PASS inspection or fabricated reading."""
    if (c['binding'] != p['binding'] or any(c[k] != p[k] for k in ('quantity', 'unit'))
        or c['status'] != 'ADMITTED' or c['evidence_kind'] != kind or not named(c['source'])):
        raise ValueError('calibration binding/provenance mismatch')
    a, b, v, w = map(ts, (c['established_at'], c['available_at'], c['valid_from'], c['valid_until']))
    if not (a <= b <= cutoff and a <= v <= at < w):
        raise ValueError('calibration not currently known or invalid at planned acquisition')
    if ('invalidated_at' in c) != ('invalidation_available_at' in c):
        raise ValueError('incomplete invalidation')
    if 'invalidated_at' in c:
        inv, known = ts(c['invalidated_at']), ts(c['invalidation_available_at'])
        if known < inv or (known <= cutoff and inv <= at):
            raise ValueError('calibration invalidated')
    lo, hi = map(q, c['raw_range'])
    if lo > hi or q(c['scale']) <= 0:
        raise ValueError('calibration range or scale invalid')
    q(c['offset'])
    terms = c['hard_errors']
    required = p['required_error_terms']
    if (not isinstance(terms, dict) or not required or not set(required) <= set(terms)
        or any(not named(k) for k in terms)):
        raise ValueError('hard-error terms missing')
    return sum((nonnegative(v) for v in terms.values()), Fraction(0))


def frontier(offers, satisfied):
    """All inclusion-maximal obligation sets in finite single-crew reserved blocks."""
    # For equal coverage, retain fewest blocks, then earliest finish, then IDs.
    best = {}
    for mask in range(1 << len(offers)):
        chosen = [o for i, o in enumerate(offers) if mask & (1 << i)]
        chosen.sort(key=lambda o: (ts(o['start']), o['id']))
        if any(ts(a['end']) > ts(b['start']) for a, b in zip(chosen, chosen[1:])):
            continue
        if len({o['visit_id'] for o in chosen}) != len(chosen):
            continue
        covered = frozenset(satisfied).union(*(o['obligations'] for o in chosen))
        ids = tuple(o['id'] for o in chosen)
        finish = ts(chosen[-1]['end']) if chosen else datetime.min.replace(tzinfo=timezone.utc)
        rank = (len(ids), finish, ids)
        if covered not in best or rank < best[covered][0]:
            best[covered] = (rank, ids)
    return [{'obligations': sorted(k), 'options': list(best[k][1])}
            for k in sorted(best, key=lambda k: tuple(sorted(k)))
            if not any(k < other for other in best)]


def evaluate(x):
    d = x['spec']; cutoff, deadline = ts(x['cutoff']), ts(d['deadline'])
    kind = d['evidence_kind']
    if kind not in ('SYNTHETIC', 'OBSERVED', 'REPORTED') or deadline < cutoff or not all(named(d[k]) for k in ('id', 'revision')):
        raise ValueError('scope and decision time required')
    targets = index(d['targets'], cap=24); bridges = index(d['bridges'], cap=200)
    stations = index(x['plan']['stations']); visits = index(x['plan']['visits'])
    configs = index(x['policy']['configurations']); cals = index(x['calibrations'])
    records = index(x['records'], 'observation_id'); index(x['records'], 'event_id')
    options = index(d['options'], cap=12)
    required = index(d['required_direct_visits'], 'visit_id')
    for vid, obligation in required.items():
        if vid not in visits or obligation['configuration_id'] not in configs:
            raise ValueError('direct obligation needs known visit and configuration')
        config = configs[obligation['configuration_id']]
        if config['quantity'] != stations[visits[vid]['station_id']]['quantity'] or config['unit'] != obligation['unit']:
            raise ValueError('direct obligation quantity/unit mismatch')
    if not targets and not required:
        raise ValueError('no obligation')
    for t in targets.values():
        if (not all(named(t[k]) for k in ('crs','quantity','unit','datum_id')) or not t['crs'].startswith('LOCAL_MM:')
                or ts(t['at']) > cutoff or t['relation'] not in ('<=','>=')):
            raise ValueError('fixed local-mm past/current point target required')
        point(t['point_mm']); q(t['threshold']); nonnegative(t['max_radius'])
    for b in bridges.values():
        if not named(b['source_datum_id']) or b['target_id'] not in targets or b['station_id'] not in stations:
            raise ValueError('unknown bridge endpoint')
        if ts(b['valid_from']) >= ts(b['valid_until']):
            raise ValueError('empty bridge interval')
        for k in ('spatial_rate','temporal_rate','datum_radius'):
            nonnegative(b[k])
    m, g = x['measurement_receipt'], x['coverage_receipt']
    raw_hash = sha(x['records'])
    if (ts(m['cutoff']) != cutoff or ts(g['cutoff']) != cutoff
            or m['policy_sha256'] != sha(x['policy']) or m['calibration_set_sha256'] != sha(x['calibrations'])
            or g['plan_sha256'] != sha(x['plan']) or m['record_set_sha256'] != raw_hash or g['record_set_sha256'] != raw_hash):
        raise ValueError('stale or split-input receipts')
    mr = index(m['records'], 'observation_id'); gr = index(g['visits'], 'visit_id')
    if set(mr) != set(records) or set(gr) != set(visits):
        raise ValueError('receipt coverage mismatch')
    for oid, r in records.items():
        if mr[oid]['record_sha256'] != sha(r) or mr[oid]['event_id'] != r['event_id']:
            raise ValueError('record receipt identity mismatch')
    admitted, direct, seen = [], {}, set()
    for vid, v in visits.items():
        s = stations[v['station_id']]; receipt = gr[vid]
        if receipt['station_id'] != s['id'] or receipt['support_sha256'] != sha(s) or receipt['quantity'] != s['quantity']:
            raise ValueError('visit receipt identity mismatch')
        matches = receipt['matches']; matched = []
        for k in matches:
            oid = k['observation_id']; r = records[oid]
            if oid in seen or k['record_sha256'] != sha(r) or k['event_id'] != r['event_id'] or r['visit_id'] != vid:
                raise ValueError('duplicate or mismatched visit observation')
            seen.add(oid); matched.append(oid)
        direct[vid] = {'visit_id':vid,'spatial_status':receipt['status'],'measurement_status':'NOT_ADMITTED'}
        if receipt['status'] != 'COVERED' or len(matched) != 1:
            continue
        oid = matched[0]; r, z = records[oid], mr[oid]
        if z['status'] != 'ADMITTED_CONDITIONAL' or z['evidence_kind'] != kind or r['evidence_kind'] != kind:
            continue
        p, cal = configs[r['configuration_id']], cals[r['calibration_id']]
        if (z['configuration_id'] != p['id'] or z['calibration_id'] != cal['id'] or z['calibration_sha256'] != sha(cal)
            or z['quantity'] != r['quantity'] or z['unit'] != r['unit'] or ts(z['observed_at']) != ts(r['observed_at'])
            or r['quantity'] != s['quantity'] or r['unit'] != p['unit'] or r['binding'] != p['binding']
            or r['support_sha256'] != sha(s) or r['station_id'] != s['id'] or r['support_revision'] != s['revision']
            or r['crs'] != s['crs'] or r['support_kind'] != s['support_kind']
            or not inside(s,r['point_mm'],r['location_error_mm'])
            or not ts(v['start']) <= ts(r['observed_at']) < ts(v['end'])
            or not ts(r['observed_at']) <= ts(r['result_at']) <= ts(r['available_at']) <= cutoff):
            raise ValueError('admitted receipt scope mismatch')
        lo, hi = map(q,z['interval'])
        if lo > hi:
            raise ValueError('inverted interval')
        direct[vid].update(measurement_status='ADMITTED_CONDITIONAL', observation_id=oid, configuration_id=p['id'], unit=p['unit'])
        admitted.append((r,s,p,lo,hi))
    satisfied = {'visit:'+vid for vid,o in required.items() if direct[vid]['measurement_status']=='ADMITTED_CONDITIONAL'
                 and direct[vid]['configuration_id']==o['configuration_id'] and direct[vid]['unit']==o['unit']}
    results, conflicted = [], set()
    for tid, t in targets.items():
        bounds = []
        for r,s,p,lo,hi in admitted:
            for b in bridges.values():
                if b['target_id'] != tid or b['station_id'] != s['id'] or not bridge_applies(b,t,s,p,r['observed_at'],cutoff,kind):
                    continue
                delta = radius(t,b,r['point_mm'],r['location_error_mm'],r['observed_at'],0)
                bounds.append((lo-delta,hi+delta,{'observation_id':r['observation_id'],'record_sha256':sha(r),'bridge_id':b['id'],'bridge_sha256':sha(b),'transfer_radius':str(delta),'interval':[str(lo-delta),str(hi+delta)]}))
        result={'target_id':tid,'guard_status':'NO_ADMITTED_EVIDENCE','precision_met':False,'interval':None,'supports':[z for _,_,z in bounds]}
        if bounds:
            lo,hi=max(a for a,_,_ in bounds),min(b for _,b,_ in bounds)
            if lo>hi:
                result['guard_status']='CONFLICT_REVIEW'; conflicted.add(tid)
            else:
                result.update(interval=[str(lo),str(hi)],precision_met=hi-lo<=2*q(t['max_radius']))
                th=q(t['threshold'])
                if t['relation']=='<=':
                    result['guard_status']='SATISFIED_CONDITIONAL' if hi<=th else 'BREACH_CONDITIONAL' if lo>th else 'UNRESOLVED_THRESHOLD'
                else:
                    result['guard_status']='SATISFIED_CONDITIONAL' if lo>=th else 'BREACH_CONDITIONAL' if hi<th else 'UNRESOLVED_THRESHOLD'
                if result['precision_met']:
                    satisfied.add('target:'+tid)
        results.append(result)
    admitted_offers, diagnostics = [], []
    for oid,o in options.items():
        row={'id':oid,'obligations':[],'target_radii':{},'status':'HELD','reason':None}
        try:
            v=visits[o['visit_id']];s=stations[v['station_id']];p=configs[o['configuration_id']];c=cals[o['calibration_id']]
            start,end,obs,av=map(ts,(o['start'],o['end'],o['observed_at'],o['available_at']))
            if o['availability']!='OFFERED' or not named(o['source']) or ts(o['offer_known_at'])>cutoff:
                raise ValueError('offer not established at planning cutoff')
            if not (cutoff<=start<=obs<end<=deadline and obs<=av<=deadline and ts(v['start'])<=obs<ts(v['end'])):
                raise ValueError('reserved block, visit or result deadline fails')
            if gr[v['id']]['matches']:
                raise ValueError('visit has existing observation; review or declare new visit')
            if p['quantity']!=s['quantity'] or not inside(s,o['point_mm'],o['location_error_mm']):
                raise ValueError('prospective support mismatch')
            rad=calibration_radius(c,p,obs,cutoff,kind)
            obligation=required.get(v['id'])
            covers={'visit:'+v['id']} if obligation and obligation['configuration_id']==p['id'] and obligation['unit']==p['unit'] else set()
            for tid,t in targets.items():
                rr=[radius(t,b,o['point_mm'],o['location_error_mm'],o['observed_at'],str(rad))
                    for b in bridges.values() if b['target_id']==tid and b['station_id']==s['id'] and bridge_applies(b,t,s,p,o['observed_at'],cutoff,kind)]
                if rr:
                    rmin=min(rr); row['target_radii'][tid]=str(rmin)
                    if tid not in conflicted and rmin<=q(t['max_radius']):
                        covers.add('target:'+tid)
            covers-=satisfied
            row.update(status='CONDITIONAL_OFFER',obligations=sorted(covers))
            if covers:
                admitted_offers.append(dict(o,obligations=sorted(covers)))
        except (KeyError,TypeError,ValueError,ZeroDivisionError,OverflowError) as e:
            row['reason']=str(e)
        diagnostics.append(row)
    plans=frontier(admitted_offers,satisfied)
    need={'target:'+t for t in targets}|{'visit:'+v for v in required}
    for p in plans:
        p['uncovered']=sorted(need-set(p['obligations']))
    states={r['guard_status'] for r in results}
    review=('REVIEW_PAUSE_PROPOSAL' if 'BREACH_CONDITIONAL' in states else 'CONFLICT_REVIEW' if 'CONFLICT_REVIEW' in states
            else 'TARGET_GUARDS_MET_CONDITIONALLY' if states and states=={'SATISFIED_CONDITIONAL'} else 'FURTHER_EVIDENCE_REQUIRED')
    return {'spec_sha256':sha(d),'record_set_sha256':raw_hash,'plan_sha256':sha(x['plan']),
            'measurement_policy_sha256':sha(x['policy']),'calibration_set_sha256':sha(x['calibrations']),
            'measurement_receipt_sha256':sha(m),'coverage_receipt_sha256':sha(g),
            'cutoff':cutoff.isoformat(),'evidence_kind':kind,
            'review':review,'targets':results,'direct_visits':list(direct.values()),'required_direct_visits':list(required.values()),
            'satisfied_obligations':sorted(satisfied),
            'options':diagnostics,'plans':plans,'authority':'NOT_GRANTED',
            'scope':'Conditional fixed-point hard-bound precision and direct visit proposals only. No future reading, guard clearance, travel feasibility, field accuracy or intervention authority inferred from an offer.'}


if __name__=='__main__':
    print(json.dumps(evaluate(json.loads(Path(sys.argv[1]).read_text())),indent=2,sort_keys=True))
