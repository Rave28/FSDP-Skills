"""Optional local evidence-role and reserve/Studio composition adapters.

All role lineage, record admission, menus, units and compatibility are supplied
and reviewed by the caller. No acquisition, authentication, permission or effect.
"""
import copy
import re
import cognitive_workspace as cw
import reserve


def role_passport(record):
    """Check declared record disjointness or declared group non-exposure only."""
    try:
        cw.need(isinstance(record, dict) and type(record.get('schema')) is int and
                record['schema'] == 1, 'passport schema')
        cw.need(cw.is_text(record.get('result_revision')) and
                record.get('target_contract') is not None, 'result/target identity')
        role = record.get('role')
        cw.need(role in ('record_disjoint', 'group_unexposed'), 'unsupported role')
        cw.need(record.get('lineage_complete_for_role') is True,
                'development lineage not established for role')
        registry = record.get('registry')
        cw.need(isinstance(registry, dict) and bool(registry) and
                all(map(cw.is_text, registry)), 'canonical registry required')
        for row in registry.values():
            cw.need(isinstance(row, dict) and cw.is_text(row.get('revision')) and
                    type(row.get('admitted')) is bool, 'record revision/admission')
            reserve.names(row.get('groups'), nonempty=(role == 'group_unexposed'))

        def resolve(refs, nonempty):
            cw.need(isinstance(refs, list) and (not nonempty or bool(refs)),
                    'missing evidence record list')
            ids = []
            for ref in refs:
                cw.need(isinstance(ref, dict) and set(ref) == {'id', 'revision'} and
                        cw.is_text(ref['id']) and cw.is_text(ref['revision']), 'record ref')
                row = registry.get(ref['id'])
                cw.need(row is not None and row['admitted'] and
                        row['revision'] == ref['revision'], 'unadmitted or mismatched record')
                ids.append(ref['id'])
            cw.need(len(set(ids)) == len(ids), 'duplicate canonical record reference')
            return set(ids)

        dev = resolve(record.get('development'), False)
        ev = resolve(record.get('evaluation'), True)
        seen = reserve.names(record.get('exposed_groups'))
        record_overlap = sorted(dev & ev)
        groups = lambda ids: set().union(*(registry[k]['groups'] for k in ids))
        group_overlap = sorted(groups(ev) & (groups(dev) | seen))
        if role == 'group_unexposed':
            cw.need(record.get('exposure_complete_for_role') is True,
                    'group exposure history not established for role')
        conflict = bool(record_overlap or (role == 'group_unexposed' and group_overlap))
        status = 'ROLE_CONFLICT' if conflict else (
            'DECLARED_RECORD_DISJOINT' if role == 'record_disjoint' else 'DECLARED_GROUP_UNEXPOSED')
        return {'status': status, 'role': role, 'result_revision': record['result_revision'],
                'target_contract': copy.deepcopy(record['target_contract']),
                'input_sha256': cw.digest(record), 'record_overlap': record_overlap,
                'group_overlap': group_overlap, 'evaluation_ids': sorted(ev),
                'statistical_independence': 'NOT_ESTABLISHED',
                'prospective_blind_validation': 'NOT_ESTABLISHED', 'external_effects': 'NONE'}
    except (ValueError, TypeError, KeyError, AttributeError) as error:
        return {'status': 'HOLD', 'reason': str(error), 'external_effects': 'NONE'}


def reserve_fragment(s, menu_fact, namespace, now_goal, future_goal, *, supporting_refs=()):
    """Produce prospective atomic macros pinned to admitted menu/support, not reads."""
    p = cw.project(s)
    cw.need(all(map(cw.is_text, (menu_fact, namespace, now_goal, future_goal))) and
            re.fullmatch(r'[A-Za-z0-9_-]+', namespace) is not None and now_goal != future_goal,
            'distinct explicit goal and namespace identities')
    cw.need(menu_fact in s['facts'], 'missing menu fact')
    value = s['facts'][menu_fact]['value']
    cw.need(isinstance(value, dict) and set(value) == {'unit', 'model'} and
            cw.is_text(value['unit']), 'reviewed model/resource unit required')
    refs = [cw.fact_ref(s, menu_fact), *copy.deepcopy(list(supporting_refs))]
    cw.need(not cw.issues(s, refs, p), 'menu or supporting premise unavailable')
    result = reserve.analyse(value['model'])
    goals = {now_goal: [], future_goal: []}
    costs, operations, panels, details = {}, {}, [], {}

    def add(a, stage, cost, continuation, covers):
        key = f'{namespace}:{stage}:{a}'
        body = {'function': 'prospective reserve protocol', 'stage': stage,
                'menu_sha256': result['model_sha256'], 'unit': value['unit'],
                'scope': copy.deepcopy(s['scope']), 'basis': s['mode'],
                'first': a, 'cells': copy.deepcopy(continuation), 'cost': cost,
                'goals': list(covers), 'not_acquired': True}
        operations[key] = {'contract': 'reserve-plan-only:'+cw.digest(body),
                           'requires': copy.deepcopy(refs), 'effects': []}
        costs[key] = cost; details[key] = body; panels.append([key])
        for g in covers: goals[g].append([key])

    for a, x in sorted(result['observed']['first'].items()):
        add(a, 'now', x['current_cost'], None, [now_goal])
        if x['worst_cost'] is not None:
            add(a, 'policy', x['worst_cost'], x['cells'], [now_goal, future_goal])
    tc = {g: {'function': 'current protocol' if g == now_goal else 'conditional current and future protocol',
              'model_sha256': result['model_sha256'], 'unit': value['unit'],
              'basis': s['mode'], 'not_acquired': True} for g in goals}
    return {'analysis': result, 'details': details,
            'planning': {'model': {'costs': costs, 'routes': goals, 'panels': panels},
                         'operations': operations, 'target_contracts': tc},
            'admission': 'PLAN_ONLY', 'external_effects': 'NONE'}


def compose_reserve(s, menu_fact, namespace, now_goal, future_goal, *,
                    supporting_refs=(), joint_panels=()):
    """Add routes without presuming coexistence with old operations.

    joint_panels must be a domain-reviewed explicit menu in the same resource
    unit, with additive costs; each contains at most one reserve alternative.
    The old subset must already fit one original offered panel.
    """
    cw.planning_inputs(s)
    frag = reserve_fragment(s, menu_fact, namespace, now_goal, future_goal,
                            supporting_refs=supporting_refs)
    new = frag['planning']; old = s['planning']; om, nm = old['model'], new['model']
    cw.need(not (set(om['costs']) & set(nm['costs'])) and
            not (set(om['routes']) & set(nm['routes'])), 'operation/goal identity collision')
    cw.need(isinstance(joint_panels, (list, tuple)), 'explicit joint panel list')
    old_sets = [set(p) for p in om['panels']]
    extra = []
    for panel in joint_panels:
        ids = reserve.names(panel, True)
        cw.need(ids <= (set(om['costs']) | set(nm['costs'])) and
                len(ids & set(nm['costs'])) == 1, 'joint panel must bind one offered reserve macro')
        prev = ids & set(om['costs'])
        cw.need(not prev or any(prev <= p for p in old_sets), 'old operations not jointly offered')
        extra.append(list(panel))
    w = copy.deepcopy(s); cfg = w['planning']; model = cfg['model']
    for key in ('costs', 'routes'): model[key].update(copy.deepcopy(nm[key]))
    model['panels'].extend(copy.deepcopy(nm['panels']) + extra)
    for key in ('operations', 'target_contracts'): cfg[key].update(copy.deepcopy(new[key]))
    cw.planning_inputs(w)
    return {**frag, 'workspace': w}
