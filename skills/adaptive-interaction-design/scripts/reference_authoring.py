"""Optional KT.R2 navigation-to-authoring adapter.

Use the admitted composer catalog and both existing helpers. This is a
read-only draft projection: no source discovery, actual reads, authority,
proof admission, provider call, registry update or execution.
"""
import copy
import knowledge_composer as kc
import r2_reference_navigation as nav


def _bound_catalog(catalog, routes, selected, explicit_outside, include_related):
    n = nav.preview(catalog['packet_sha256'],
                    {'routes': list(catalog['routes'].values())},
                    {'records': list(catalog['records'].values())},
                    routes, selected, include_related)
    kc.need(isinstance(explicit_outside, list) and all(kc.pl.nonblank(x) for x in explicit_outside)
            and len(set(explicit_outside)) == len(explicit_outside), 'explicit outside record list')
    kc.need(set(explicit_outside) <= set(n['outside_records']), 'outside references must be explicitly selected and outside active routes')
    eligible = set(n['active_records']) | set(explicit_outside)
    # Do not change the content or pin of a source route. Restrict availability
    # of the independently chosen stage references, not their provenance.
    current = {**catalog,
               'records': {k:v for k,v in catalog['records'].items() if k in eligible},
               'routes': {k:v for k,v in catalog['routes'].items() if k in n['routes']}}
    return n, current, sorted(eligible)


def _read_plan(n, d, read_navigation):
    by = {}
    def entry(p):
        loc = p['locator']
        v = by.setdefault(loc, {'locator':loc,'sha256':p['sha256'],'bytes':p['bytes'],
                                'navigation_records':[],'stage_uses':[],
                                'status':'READ_OR_REVIEW_IF_NEEDED'})
        kc.need((v['sha256'],v['bytes']) == (p['sha256'],p['bytes']), 'conflicting locator pins across views')
        return v
    if read_navigation:
        for p in n['sources']:
            entry(p)['navigation_records'].extend(p['record_ids'])
    for p in d['read_plan']:
        entry(p)['stage_uses'].extend(copy.deepcopy(p['uses']))
    return [by[k] for k in sorted(by)]


def prepare(catalog, spec, *, routes, selected, explicit_outside, admitted_scopes,
            include_related=False, read_navigation=False):
    """Preview a declared selection and compose only in-scope draft stages.

    Outside selected records remain visible. They enter a draft only via an
    explicit outside selection; a route is not a scientific sufficiency claim.
    No navigation-only source-read obligation is added unless requested.
    """
    kc.need(type(read_navigation) is bool, 'explicit navigation read choice')
    n, current, eligible = _bound_catalog(catalog,routes,selected,explicit_outside,include_related)
    draft = kc.compose(current,spec,admitted_scopes=admitted_scopes)
    p = _read_plan(n,draft,read_navigation)
    return {'status':'REFERENCE_COMPOSITION_PREVIEW','navigation':n,'draft':draft,
            'eligible_records':eligible,'explicit_outside':sorted(explicit_outside),
            'read_navigation':read_navigation,'read_plan':p,
            'execution_performed':False,'authority_granted':False,'scientific_admission':False}


def receive_stage(expected, submitted, catalog, current_spec, stage, *, routes,
                  selected, explicit_outside, admitted_scopes, include_related=False,
                  read_navigation=False):
    """Recheck an independent stage against the current selected source scope.

    The retained expected view and current intent must be independently bound
    by the caller. An unrelated navigation change need not invalidate a stage.
    """
    if submitted != expected:
        return {'status':'HOLD_SUBMISSION_CHANGED','execution_performed':False}
    try:
        kc.need(type(read_navigation) is bool, 'explicit navigation read choice')
        _, current, _ = _bound_catalog(catalog,routes,selected,explicit_outside,include_related)
        return kc.receive(expected['draft'],submitted['draft'],current,current_spec,stage,
                          admitted_scopes=admitted_scopes)
    except (ValueError,KeyError,TypeError,AttributeError,OverflowError) as e:
        return {'status':'HOLD_INVALID_CURRENT_VIEW','detail':str(e),'execution_performed':False}


def recheck_plan(expected, submitted, catalog, current_spec, **current_selection):
    """Recompute the exact whole-view read proposal; never perform a read."""
    if submitted != expected:
        return {'status':'HOLD_SUBMISSION_CHANGED','execution_performed':False}
    try:
        fresh = prepare(catalog,current_spec,**current_selection)
    except (ValueError,KeyError,TypeError,AttributeError,OverflowError) as e:
        return {'status':'HOLD_INVALID_CURRENT_VIEW','detail':str(e),'execution_performed':False}
    if fresh != expected:
        return {'status':'HOLD_STALE_VIEW','comparison':kc.compare(expected['draft'],fresh['draft']),
                'execution_performed':False}
    return {'status':'CURRENT_PLAN_FOR_REVIEW','read_plan':fresh['read_plan'],
            'execution_performed':False,'authority_granted':False}
