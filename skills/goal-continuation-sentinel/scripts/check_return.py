#!/usr/bin/env python3
"""Check declared return/recommendation bindings; never select or execute work."""
import argparse
import json
import sys
from pathlib import Path

MAX_BYTES = 2 * 1024 * 1024
MAX_RECORDS = 512
MAX_TEXT = 2048
ROLES = {"MAIN", "ENABLING", "EXPLORATORY", "SIDE", "REPAIR", "REFINEMENT"}
GOAL_STATES = {"CURRENT", "DEFERRED", "CLOSED", "UNKNOWN"}
OBLIGATION_STATES = {"READY", "BLOCKED", "DONE", "CANCELLED", "SUPERSEDED", "UNKNOWN"}
EXIT_STATES = {"OPEN", "REACHED", "UNKNOWN"}


class InvalidContract(ValueError):
    pass


def require(test, message):
    if not test:
        raise InvalidContract(message)


def record(value, fields, path):
    require(isinstance(value, dict) and set(value) == set(fields),
            f"{path}: expected exact fields {', '.join(fields)}")


def string(value, path):
    require(isinstance(value, str) and 0 < len(value) <= MAX_TEXT and bool(value.strip()),
            f"{path}: expected nonblank bounded string")
    return value


def choice(value, allowed, path):
    string(value, path)
    require(value in allowed, f"{path}: invalid enumerated value")


def mapping(value, path, nonempty=False):
    require(isinstance(value, dict) and (not nonempty or bool(value))
            and len(value) <= MAX_RECORDS, f"{path}: invalid record map size/type")
    for key in value:
        string(key, path + ' key')


def nullable_string(value, path):
    if value is not None:
        string(value, path)


def acyclic(nexts, label):
    """Iterative validation of a single-successor forest, including dangling links."""
    checked = set()
    for first in nexts:
        path = set()
        here = first
        while here is not None and here not in checked:
            require(here in nexts, f"{label}: missing referenced record")
            require(here not in path, f"{label}: cycle")
            path.add(here)
            here = nexts[here]
        checked.update(path)


def validate(data):
    # Validate ALL supplied structures before any semantic/endpoint diagnostics.
    record(data, ('schema_version', 'project_id', 'roadmap_revision', 'goals',
                  'missions', 'obligations', 'focus', 'proposal'), 'contract')
    require(type(data['schema_version']) is int and data['schema_version'] == 1,
            'schema_version: expected integer 1')
    for k in ('project_id', 'roadmap_revision', 'focus'):
        string(data[k], k)
    goals, missions, obs = data['goals'], data['missions'], data['obligations']
    mapping(goals, 'goals', True)
    mapping(missions, 'missions', True)
    mapping(obs, 'obligations')
    for key, goal in goals.items():
        p = 'goal ' + key
        record(goal, ('revision', 'state', 'source'), p)
        string(goal['revision'], p + '.revision')
        choice(goal['state'], GOAL_STATES, p + '.state')
        string(goal['source'], p + '.source')
    for key, mission in missions.items():
        p = 'mission ' + key
        record(mission, ('goal', 'role', 'parent', 'source', 'exit_condition',
                         'exit_state', 'return_to'), p)
        string(mission['goal'], p + '.goal')
        require(mission['goal'] in goals, p + ': unknown goal')
        choice(mission['role'], ROLES, p + '.role')
        string(mission['source'], p + '.source')
        nullable_string(mission['parent'], p + '.parent')
        if mission['parent'] is None:
            require(all(mission[k] is None for k in ('exit_condition', 'exit_state', 'return_to')),
                    p + ': standing root must not contain a temporary return frame')
        else:
            string(mission['exit_condition'], p + '.exit_condition')
            choice(mission['exit_state'], EXIT_STATES, p + '.exit_state')
            r = mission['return_to']
            fields = ('obligation', 'revision_at_capture', 'state_at_capture',
                      'goal_revision_at_capture', 'roadmap_revision_at_capture', 'capture_source')
            record(r, fields, p + '.return_to')
            for k in fields:
                string(r[k], p + '.return_to.' + k)
            choice(r['state_at_capture'], OBLIGATION_STATES - {'SUPERSEDED'}, p + '.return_to.state_at_capture')
    for key, o in obs.items():
        p = 'obligation ' + key
        record(o, ('mission', 'revision', 'state', 'replacement', 'evidence'), p)
        string(o['mission'], p + '.mission')
        require(o['mission'] in missions, p + ': unknown mission')
        string(o['revision'], p + '.revision')
        choice(o['state'], OBLIGATION_STATES, p + '.state')
        nullable_string(o['replacement'], p + '.replacement')
        require((o['state'] == 'SUPERSEDED') == (o['replacement'] is not None),
                p + ': replacement iff SUPERSEDED')
        string(o['evidence'], p + '.evidence')
    prop = data['proposal']
    if prop is not None:
        fields = ('id', 'project_id', 'roadmap_revision', 'goal', 'goal_revision',
                  'mission', 'kind', 'obligation', 'obligation_revision')
        record(prop, fields, 'proposal')
        for k in fields:
            string(prop[k], 'proposal.' + k)
        choice(prop['kind'], ROLES | {'RETURN', 'REPLAN'}, 'proposal.kind')
    require(data['focus'] in missions, 'focus: unknown mission')
    acyclic({k: m['parent'] for k, m in missions.items()}, 'mission parent graph')
    acyclic({k: o['replacement'] for k, o in obs.items()}, 'obligation replacement graph')
    for key, m in missions.items():
        parent = m['parent']
        if parent is not None:
            require(missions[parent]['goal'] == m['goal'],
                    'mission ' + key + ': cross-goal return not represented by this contract')
            target = m['return_to']['obligation']
            require(target in obs and obs[target]['mission'] == parent,
                    'mission ' + key + ': return must name an obligation of immediate parent')
    for key, o in obs.items():
        replacement = o['replacement']
        if replacement is not None:
            require(obs[replacement]['mission'] == o['mission'],
                    'obligation ' + key + ': cross-mission replacement requires external reconciliation')


def return_frames(data):
    missions, obs, goals = data['missions'], data['obligations'], data['goals']
    frames = []
    here = data['focus']
    while missions[here]['parent'] is not None:
        m = missions[here]
        r = m['return_to']
        parent = m['parent']
        initial = r['obligation']
        chain = [initial]
        while obs[chain[-1]]['replacement'] is not None:
            chain.append(obs[chain[-1]]['replacement'])
        target = chain[-1]
        o = obs[target]
        resolution = {'READY': 'READY_DECLARED', 'BLOCKED': 'BLOCKED_DECLARED',
                      'UNKNOWN': 'UNKNOWN', 'DONE': 'RECONCILE_PARENT',
                      'CANCELLED': 'RECONCILE_PARENT'}[o['state']]
        changed = []
        if r['revision_at_capture'] != obs[initial]['revision']:
            changed.append('OBLIGATION_REVISION')
        if r['goal_revision_at_capture'] != goals[m['goal']]['revision']:
            changed.append('GOAL_REVISION')
        if r['roadmap_revision_at_capture'] != data['roadmap_revision']:
            changed.append('ROADMAP_REVISION')
        if target != initial:
            changed.append('SUPERSESSION')
        if r['state_at_capture'] != o['state']:
            changed.append('OBLIGATION_STATE')
        reasons = []
        if m['exit_state'] == 'REACHED':
            reasons.append('EXIT_REACHED')
        elif m['exit_state'] == 'UNKNOWN':
            reasons.append('EXIT_UNRESOLVED')
        if changed:
            reasons.append('RETURN_BINDING_CHANGED')
        # An expected blocked parent is normal during its enabling work.
        # Review changed bindings or unresolved return at the child's exit.
        if resolution != 'READY_DECLARED' and (m['exit_state'] != 'OPEN' or changed):
            reasons.append('RETURN_' + resolution)
        if goals[m['goal']]['state'] != 'CURRENT':
            reasons.append('GOAL_NOT_CURRENT')
        frames.append({'mission': here, 'parent': parent, 'exit_state': m['exit_state'],
                       'captured_obligation': initial, 'replacement_path': chain,
                       'resolved_obligation': target, 'resolved_revision': o['revision'],
                       'resolved_state': o['state'], 'resolution': resolution,
                       'changed_bindings': changed, 'review_reasons': reasons,
                       'parent_ready_obligations': sorted(k for k, x in obs.items()
                                                         if x['mission'] == parent and x['state'] == 'READY')})
        here = parent
    return frames


def inspect(data):
    validate(data)
    missions, obs, goals = data['missions'], data['obligations'], data['goals']
    frames = return_frames(data)
    prop = data['proposal']
    mismatch, review = [], []
    exact_return = False

    def add(bucket, code, **fields):
        bucket.append({'code': code, **fields})

    if prop is not None:
        for key in ('project_id', 'roadmap_revision'):
            if prop[key] != data[key]:
                add(mismatch, 'STALE_' + key.upper())
        g = goals.get(prop['goal'])
        m = missions.get(prop['mission'])
        o = obs.get(prop['obligation'])
        if g is None:
            add(mismatch, 'UNKNOWN_PROPOSAL_GOAL')
        else:
            if prop['goal_revision'] != g['revision']:
                add(mismatch, 'STALE_GOAL_REVISION')
            if g['state'] == 'CLOSED':
                add(mismatch, 'CLOSED_GOAL')
            elif g['state'] != 'CURRENT':
                add(review, 'GOAL_RECONSIDERATION_REQUIRED', goal=prop['goal'])
        if m is None:
            add(mismatch, 'UNKNOWN_PROPOSAL_MISSION')
        elif m['goal'] != prop['goal']:
            add(mismatch, 'PROPOSAL_GOAL_MISSION_MISMATCH')
        if o is None:
            add(mismatch, 'UNKNOWN_PROPOSAL_OBLIGATION')
        else:
            if o['mission'] != prop['mission']:
                add(mismatch, 'PROPOSAL_MISSION_OBLIGATION_MISMATCH')
            if o['revision'] != prop['obligation_revision']:
                add(mismatch, 'STALE_OBLIGATION_REVISION')
            if o['state'] != 'READY':
                add(mismatch, 'OBLIGATION_NOT_READY', declared_state=o['state'])
        if prop['kind'] == 'RETURN':
            if not frames:
                add(mismatch, 'NO_TEMPORARY_RETURN_FRAME')
            else:
                f = frames[0]
                if prop['mission'] != f['parent']:
                    add(mismatch, 'RETURN_BYPASSES_IMMEDIATE_PARENT', parent=f['parent'])
                if f['resolution'] != 'READY_DECLARED':
                    add(mismatch, 'RETURN_TARGET_NEEDS_RECONCILIATION', resolution=f['resolution'])
                elif prop['obligation'] != f['resolved_obligation']:
                    add(mismatch, 'RETURN_OBLIGATION_MISMATCH', expected=f['resolved_obligation'])
                exact_return = not mismatch
                if exact_return and f['exit_state'] != 'REACHED':
                    add(review, 'EARLY_OR_UNRESOLVED_RETURN_REVIEW', mission=f['mission'])
    # A return candidate addresses only the immediate frame's reached-exit prompt.
    # Changed bindings and ancestor review conditions are never silently discharged.
    for i, frame in enumerate(frames):
        outstanding = [r for r in frame['review_reasons']
                       if not (i == 0 and exact_return and r == 'EXIT_REACHED')]
        if outstanding:
            add(review, 'RETURN_REVIEW_DUE', mission=frame['mission'], reasons=outstanding)
    ready_roots = sorted(k for k, o in obs.items() if o['state'] == 'READY'
                         and missions[o['mission']]['parent'] is None
                         and goals[missions[o['mission']]['goal']]['state'] == 'CURRENT')
    status = ('DECLARED_MISMATCH' if mismatch else 'REVIEW_REQUIRED' if review else
              'NO_PROPOSAL' if prop is None else 'STRUCTURAL_MATCH')
    return {'status': status, 'proposal_id': None if prop is None else prop['id'],
            'return_path': frames, 'ready_root_obligations': ready_roots,
            'mismatches': mismatch, 'review_flags': review,
            'authority_verified': False, 'semantic_alignment_verified': False,
            'source_truth_verified': False, 'best_action_selected': False}


def no_duplicates(pairs):
    obj = {}
    for k, v in pairs:
        require(k not in obj, 'duplicate JSON key')
        obj[k] = v
    return obj


def no_constant(_):
    raise InvalidContract('non-finite JSON constant')


def load(path):
    with open(path, 'rb') as f:
        raw = f.read(MAX_BYTES + 1)
    require(len(raw) <= MAX_BYTES, 'input exceeds 2 MiB')
    return json.loads(raw.decode('utf-8'), object_pairs_hook=no_duplicates, parse_constant=no_constant)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('contract', type=Path)
    args = parser.parse_args(argv)
    try:
        report = inspect(load(args.contract))
    except (InvalidContract, ValueError, OSError, RecursionError) as e:
        print(json.dumps({'status': 'INVALID_INPUT', 'error': str(e)}, ensure_ascii=True))
        return 2
    print(json.dumps(report, indent=2, ensure_ascii=True, sort_keys=True))
    return 1 if report['status'] in ('DECLARED_MISMATCH', 'REVIEW_REQUIRED') else 0


if __name__ == '__main__':
    sys.exit(main())
