#!/usr/bin/env python3
"""Advisory, finite, exact-scope state projection. No source authentication or effects."""
import argparse
import copy
import hashlib
import json
from pathlib import Path

SCOPE_KEYS = {'project', 'item', 'branch', 'revision'}
KINDS = {'OBSERVED', 'OWNER_DECISION', 'REPORTED'}


def _string(value, name):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f'{name} must be a nonempty string')
    return value


def _time(value, name, nullable=False):
    if value is None and nullable:
        return None
    if type(value) is not int:
        raise ValueError(f'{name} must be an integer on the declared clock')
    return value


def _scope(value):
    if not isinstance(value, dict) or set(value) != SCOPE_KEYS:
        raise ValueError('scope must contain exact project/item/branch/revision')
    for key, item in value.items():
        _string(item, key)
    return value


def _digest(value):
    data = json.dumps(value, sort_keys=True, ensure_ascii=True, separators=(',', ':'), allow_nan=False)
    return hashlib.sha256(data.encode('ascii')).hexdigest()


def _requirements(req, axes):
    if not isinstance(req, dict):
        raise ValueError('requirements must be an axis/value map')
    for axis, value in req.items():
        if axis not in axes or value not in axes[axis]['values']:
            raise ValueError(f'invalid requirement {axis}')


def _validate_contract(c):
    _scope(c['scope']); _time(c['as_of'], 'as_of')
    axes = c['axes']
    if not isinstance(axes, dict) or not axes:
        raise ValueError('explicit nonempty axis policy required')
    for axis, rule in axes.items():
        _string(axis, 'axis')
        vals, sources = rule['values'], rule['sources']
        if not isinstance(vals, list) or not vals:
            raise ValueError('axis values must be an explicit nonempty list')
        for v in vals: _string(v, 'axis value')
        if len(set(vals)) != len(vals): raise ValueError('duplicate axis value')
        if not isinstance(sources, dict) or not sources: raise ValueError('missing source precedence')
        for src, admission in sources.items():
            _string(src, 'source authority')
            _time(admission['rank'], 'rank')
            if admission['kind'] not in KINDS: raise ValueError('unknown evidence kind')
    _requirements(c.get('completion', {}), axes)
    action = c.get('action')
    if action is not None:
        _string(action['name'], 'action name'); _requirements(action['requires'], axes)
        kinds = action.get('required_kinds')
        if not isinstance(kinds, dict) or set(kinds) != set(action['requires']):
            raise ValueError('explicit evidence kind required for every action predicate')
        for axis, kind in kinds.items():
            if kind not in {'OBSERVED','OWNER_DECISION'} or not any(x['kind']==kind for x in axes[axis]['sources'].values()):
                raise ValueError('invalid action evidence kind: '+axis)


def _validate_record(r, axes):
    for k in ['id','axis','value','authority','kind','locator','source_revision']:
        _string(r[k], k)
    _scope(r['scope'])
    if r['kind'] not in KINDS or type(r['opened']) is not bool:
        raise ValueError('invalid evidence kind or access status')
    t = _time(r['effective_at'], 'effective_at', True)
    a = _time(r['available_at'], 'available_at', True)
    if t is not None and a is not None and a < t and r['kind'] != 'OWNER_DECISION':
        raise ValueError('observation/report cannot be available before the asserted event')
    # Out-of-scope records may have a different domain's axis vocabulary.
    if axes is not None and (r['axis'] not in axes or r['value'] not in axes[r['axis']]['values']):
        raise ValueError('invalid target axis/value')


def _project_axis(scope, cutoff, axis, rule, candidates):
    rank = lambda r: rule['sources'][r['authority']]['rank']
    def complete(r):
        return r['opened'] and r['effective_at'] is not None and r['available_at'] is not None
    known = [r for r in candidates if complete(r)]
    incomplete = [r for r in candidates if not complete(r)]
    best_rank = max((rank(r) for r in known), default=None)
    best_time = max((r['effective_at'] for r in known if rank(r)==best_rank), default=None)
    best = [r for r in known if rank(r)==best_rank and r['effective_at']==best_time]
    blockers = [r for r in incomplete if best_rank is None or rank(r)>best_rank or
                (rank(r)==best_rank and (r['effective_at'] is None or r['effective_at']>=best_time))]
    values = sorted({r['value'] for r in best})
    status = ('UNRESOLVED_CONFLICT' if len(values)>1 else 'PROVISIONAL' if blockers else
              'CURRENT_SUPPORTED' if best else 'MISSING_EVIDENCE')
    ids = lambda rows: sorted(r['id'] for r in rows)
    return dict(status=status, value=values[0] if len(values)==1 else None,
                alternatives=values, supports=ids(best), evidence_kinds=sorted({r['kind'] for r in best}),
                blockers=ids(blockers), lower_authority=ids([r for r in known if rank(r)<best_rank]),
                superseded=ids([r for r in known if rank(r)==best_rank and r['effective_at']<best_time]),
                binding=_digest({'scope':scope,'as_of':cutoff,'axis':axis,'policy':rule,
                                 'candidates':sorted(candidates,key=lambda r:r['id'])}))


def _evaluate(req, projections, required_kinds):
    result = {}
    for axis, want in sorted(req.items()):
        p = projections[axis]
        if p['status']!='CURRENT_SUPPORTED' or required_kinds[axis] not in p['evidence_kinds']:
            result[axis] = 'UNESTABLISHED'
        else:
            result[axis] = 'MET' if p['value']==want else 'NOT_MET'
    return result


def reconcile(contract, records):
    """Return a deterministic, read-only projection of *declared* records and policy.

    Time is one shared integer clock. Unknown times remain unresolved. The caller
    must independently qualify source identities, precedence and clock mapping.
    Each record is a single state-slot assertion, not a whole-project snapshot.
    """
    c = copy.deepcopy(contract)
    _validate_contract(c)
    scope, cutoff, axes = c['scope'], c['as_of'], c['axes']
    if not isinstance(records,list): raise ValueError('records must be a list')
    unique = {}
    for r in copy.deepcopy(records):
        _validate_record(r, axes if r['scope']==scope else None)
        if r['id'] in unique and unique[r['id']] != r:
            raise ValueError('conflicting record identity: '+r['id'])
        unique[r['id']] = r
    grouped = {axis: [] for axis in axes}; excluded = {}
    for id,r in sorted(unique.items()):
        if r['scope'] != scope: why = 'OTHER_SCOPE'
        elif r['available_at'] is not None and r['available_at'] > cutoff: why = 'NOT_AVAILABLE_AS_OF'
        elif r['effective_at'] is not None and r['effective_at'] > cutoff: why = 'NOT_EFFECTIVE_AS_OF'
        elif r['authority'] not in axes[r['axis']]['sources']: why = 'UNDECLARED_AUTHORITY'
        elif r['kind'] != axes[r['axis']]['sources'][r['authority']]['kind']: why = 'KIND_MISMATCH'
        else:
            grouped[r['axis']].append(r); continue
        excluded[id] = why
    projections = {axis:_project_axis(scope,cutoff,axis,axes[axis],grouped[axis]) for axis in sorted(axes)}
    criteria = c.get('completion',{})
    checks = _evaluate(criteria,projections,{axis:'OBSERVED' for axis in criteria})
    activity = projections.get('activity',{})
    if not checks: completion = 'NOT_SPECIFIED'
    elif 'NOT_MET' in checks.values(): completion = 'CRITERIA_NOT_MET'
    elif all(v=='MET' for v in checks.values()): completion = 'CRITERIA_MET'
    elif activity.get('value')=='DONE' and activity.get('status')=='CURRENT_SUPPORTED' and activity.get('evidence_kinds')==['REPORTED']:
        completion = 'SOURCE_REPORTED_DONE'
    else: completion = 'UNESTABLISHED'
    alignment = 'NOT_COMPARABLE'
    if checks and activity.get('status')=='CURRENT_SUPPORTED':
        if completion=='CRITERIA_MET':
            alignment = 'ALIGNED' if activity['value']=='DONE' else 'CRITERIA_MET_ACTIVITY_NOT_DONE'
        elif activity['value']=='DONE':
            alignment = 'ACTIVITY_DONE_CRITERIA_NOT_MET' if completion=='CRITERIA_NOT_MET' else 'ACTIVITY_DONE_CRITERIA_UNESTABLISHED'
    action = c.get('action'); action_result = {'status':'NOT_SPECIFIED','name':None,'checks':{}}
    if action is not None:
        ac = _evaluate(action['requires'],projections,action['required_kinds'])
        ready = bool(ac) and all(v=='MET' for v in ac.values())
        action_result = {'status':'DECLARED_PREREQUISITES_MET' if ready else 'HOLD',
                         'name':action['name'] if ready else None,'checks':ac}
    return {'scope':scope,'as_of':cutoff,'axes':projections,'excluded':excluded,
            'records':{r['id']:r for axis in sorted(grouped) for r in grouped[axis]},
            'completion':{'status':completion,'checks':checks,'activity_alignment':alignment},'action':action_result,
            'binding':_digest({'scope':scope,'as_of':cutoff,'axes':{k:p['binding'] for k,p in projections.items()},
                               'completion':c.get('completion',{}),'action':action})}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input',type=Path,help='JSON with contract and records')
    args = parser.parse_args()
    data = json.loads(args.input.read_text(encoding='utf-8'))
    print(json.dumps(reconcile(data['contract'],data['records']),indent=2,sort_keys=True))


if __name__=='__main__': main()
