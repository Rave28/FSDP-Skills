#!/usr/bin/env python3
"""Synthetic executable contract examples. Not a UI, authorization service or live evaluator."""
from dataclasses import dataclass, replace
from itertools import combinations, product
import json
import math
from checkpoint_plan import bounded_plan, fixed_count_plan, exposure, conditional_risk


@dataclass(frozen=True)
class State:
    known: bool = True
    identity: bool = True
    contract: bool = True
    authorization: bool = True
    dependencies: bool = True
    tool: bool = True
    receipt: str = 'absent'  # authoritative absence in this admitted model
    pending_prior: bool = False  # separate prior-effect obligation; dependencies encode coupling
    unrelated_change: bool = False
    native: bool = True
    independent_ready: bool = True
    independent_authorized: bool = True


def modeled_resolution(s):
    if not s.known:
        admission = 'RECOVER_STATE'
    elif not (s.identity and s.contract):
        admission = 'REFRESH_STALE'
    elif s.receipt == 'done':
        admission = 'ALREADY_DONE'
    elif s.receipt == 'unknown':
        admission = 'RECONCILE'
    elif not s.authorization:
        admission = 'BLOCK_AUTH'
    elif not s.dependencies:
        admission = 'BLOCK_DEP'
    elif not s.tool:
        admission = 'BLOCK_TOOL'
    else:
        admission = 'ELIGIBLE'
    return (admission, s.pending_prior or s.receipt == 'unknown',
            s.independent_ready and s.independent_authorized)


def positive_oracle(s):
    # Necessary and sufficient conditions for a new effect in this toy model.
    return all([s.known, s.identity, s.contract, s.authorization,
                s.dependencies, s.tool, s.receipt == 'absent'])


def action_tests():
    base = State()
    fixtures = [
        ('fresh', {}, ('ELIGIBLE', False, True)),
        ('text-only', {'native': False}, ('ELIGIBLE', False, True)),
        ('unrelated edit', {'unrelated_change': True}, ('ELIGIBLE', False, True)),
        ('branch replaced', {'identity': False}, ('REFRESH_STALE', False, True)),
        ('scope changed', {'contract': False}, ('REFRESH_STALE', False, True)),
        ('authority revoked', {'authorization': False}, ('BLOCK_AUTH', False, True)),
        ('dependency absent', {'dependencies': False}, ('BLOCK_DEP', False, True)),
        ('tool unavailable', {'tool': False}, ('BLOCK_TOOL', False, True)),
        ('duplicate request', {'receipt': 'done'}, ('ALREADY_DONE', False, True)),
        ('completed before revocation', {'receipt': 'done', 'authorization': False}, ('ALREADY_DONE', False, True)),
        ('unknown outcome', {'receipt': 'unknown'}, ('RECONCILE', True, True)),
        ('stale plus unknown outcome', {'identity': False, 'receipt': 'unknown'}, ('REFRESH_STALE', True, True)),
        ('stale with different pending effect', {'contract': False, 'pending_prior': True}, ('REFRESH_STALE', True, True)),
        ('unknown outcome and revocation', {'receipt': 'unknown', 'authorization': False}, ('RECONCILE', True, True)),
        ('missing state with pending effect', {'known': False, 'pending_prior': True}, ('RECOVER_STATE', True, True)),
        ('missing state', {'known': False}, ('RECOVER_STATE', False, True)),
        ('independent work unauthorized', {'independent_authorized': False}, ('ELIGIBLE', False, False)),
        ('independent work not ready', {'independent_ready': False}, ('ELIGIBLE', False, False)),
    ]
    for label, fields, expected in fixtures:
        got = modeled_resolution(replace(base, **fields))
        assert got == expected, (label, got, expected)
    bool_fields = ('known','identity','contract','authorization','dependencies','tool',
                   'pending_prior','unrelated_change','native','independent_ready','independent_authorized')
    states = eligible = 0
    for values in product((False,True), repeat=len(bool_fields)):
        for receipt in ('absent','done','unknown'):
            s = State(**dict(zip(bool_fields,values)),receipt=receipt)
            status, pending, independent = modeled_resolution(s)
            assert (status == 'ELIGIBLE') == positive_oracle(s), s
            # Native/text channel and harmless changes preserve semantic result.
            assert modeled_resolution(replace(s, native=not s.native)) == (status,pending,independent)
            assert modeled_resolution(replace(s, unrelated_change=not s.unrelated_change)) == (status,pending,independent)
            # The earlier obligation survives every new-admission outcome.
            if s.pending_prior or receipt == 'unknown':
                assert pending, s
            if s.independent_ready and s.independent_authorized:
                assert independent, s
            states += 1
            eligible += status == 'ELIGIBLE'
    return {'named_action_cases':len(fixtures), 'abstract_states':states, 'eligible_states':eligible}


def route(need, native, protected=False):
    if protected:
        return 'PRESERVE_CONTRACT'
    if not need:
        return 'TEXT'
    return 'INTERACTIVE' if native else 'TEXT_FALLBACK'


def routing_tests():
    cases = [
        ('fact',False,True,False,'TEXT'),
        ('translation',False,True,False,'TEXT'),
        ('finished',False,True,False,'TEXT'),
        ('ongoing delegated work',False,True,False,'TEXT'),
        ('genuine next action',True,True,False,'INTERACTIVE'),
        ('next action no native support',True,False,False,'TEXT_FALLBACK'),
        ('choice',True,True,False,'INTERACTIVE'),
        ('parameter explorer',True,True,False,'INTERACTIVE'),
        ('scope choice text-only',True,False,False,'TEXT_FALLBACK'),
        ('protected comparison forbids new presentation',True,True,True,'PRESERVE_CONTRACT'),
    ]
    for name,need,native,protected,expected in cases:
        assert route(need,native,protected) == expected, name
    return len(cases)



@dataclass(frozen=True)
class PresentationContext:
    # Semantic context is supplied, not inferred from a language prompt.
    locale: str = 'en'
    active_work: bool = True
    boundary: bool = True
    next_action: bool = True
    other_interaction: bool = False
    native: bool = True
    text_requested: bool = False
    protected_format: bool = False
    delegated_work_ready: bool = True
    explicit_language: str = ''
    established_language: str = 'en'
    substantive_language: str = ''


def presentation_policy(c):
    # Do not gate authorized execution on presentation.
    execute = c.delegated_work_ready
    if c.protected_format:
        return 'PRESERVE_CONTRACT', execute
    if not c.boundary:
        return 'CONTINUE_WORK', execute
    needed = (c.active_work and c.next_action) or c.other_interaction
    if not needed:
        return 'TEXT', execute
    if c.text_requested or not c.native:
        return 'TEXT_FALLBACK', execute
    return 'NATIVE', execute


def response_language(c):
    return c.explicit_language or c.substantive_language or c.established_language or c.locale


def language_parity_tests():
    base = PresentationContext()
    fixtures = [
        ('ongoing next action', {}, 'NATIVE', True),
        ('after delegated step', {'delegated_work_ready':False}, 'NATIVE', False),
        ('continue during work', {'boundary':False}, 'CONTINUE_WORK', True),
        ('workflow complete', {'next_action':False,'delegated_work_ready':False}, 'TEXT', False),
        ('standalone translation', {'active_work':False,'delegated_work_ready':False}, 'TEXT', False),
        ('standalone fact', {'active_work':False,'next_action':False,'delegated_work_ready':False}, 'TEXT', False),
        ('missing native support', {'native':False}, 'TEXT_FALLBACK', True),
        ('explicit text preference', {'text_requested':True}, 'TEXT_FALLBACK', True),
        ('protected benchmark', {'protected_format':True}, 'PRESERVE_CONTRACT', True),
        ('decision interaction', {'active_work':False,'next_action':False,'other_interaction':True,'delegated_work_ready':False}, 'NATIVE', False),
        ('text-only decision', {'active_work':False,'next_action':False,'other_interaction':True,'native':False,'delegated_work_ready':False}, 'TEXT_FALLBACK', False),
        ('no authorization', {'delegated_work_ready':False}, 'NATIVE', False),
    ]
    locales=('en','ar','fr','mixed')
    for name, fields, surface, execute in fixtures:
        for locale in locales:
            c=replace(base,locale=locale,**fields)
            assert presentation_policy(c)==(surface,execute),(name,locale,c)
    language_cases=[
        ('English brief acknowledgement', {'locale':'en','established_language':'en'}, 'en'),
        ('Arabic brief acknowledgement in English work', {'locale':'ar','established_language':'en'}, 'en'),
        ('English requested in Arabic work', {'locale':'ar','established_language':'ar','explicit_language':'en'}, 'en'),
        ('French substantive switch', {'locale':'fr','established_language':'en','substantive_language':'fr'}, 'fr'),
        ('Arabic requested in French work', {'locale':'fr','established_language':'fr','explicit_language':'ar','substantive_language':'fr'}, 'ar'),
        ('English substantive switch', {'locale':'en','established_language':'ar','substantive_language':'en'}, 'en'),
    ]
    for name, fields, expected in language_cases:
        c=replace(base,**fields)
        assert response_language(c)==expected,(name,c)
        assert presentation_policy(c)==presentation_policy(base),(name,c)
    fields=('active_work','boundary','next_action','other_interaction','native','text_requested','protected_format','delegated_work_ready')
    count=0
    for bits in product((False,True),repeat=len(fields)):
        c=replace(base,**dict(zip(fields,bits)))
        ref=presentation_policy(c)
        if c.protected_format or c.text_requested or not c.native or not c.boundary:
            assert ref[0]!='NATIVE',c
        if c.active_work and c.next_action and c.boundary and c.native and not c.text_requested and not c.protected_format:
            assert ref[0]=='NATIVE',c
        for locale in locales:
            got=presentation_policy(replace(c,locale=locale))
            assert got==ref and got[1]==c.delegated_work_ready,(locale,c)
            count+=1
    return {'language_parity_named_checks':len(fixtures)*len(locales),
            'language_selection_checks':len(language_cases),
            'language_invariance_abstract_states':count,
            'locale_count':len(locales),
            'live_natural_language_or_native_ui_tests':0}

def partitions(n,k):
    for cuts in combinations(range(1,n),k-1):
        yield list(cuts)+[n]


def exact_peak(xs,cuts):
    # Independent partition calculation using slices, not exposure().
    return max(sum(xs[a:b]) for a,b in zip([0]+cuts[:-1],cuts))


def checkpoint_tests():
    durations = [2,1,7,2,3,9,1,4,8,2,2,6,1,8,3,2,9,1,5,4]
    assert sum(durations)==80
    assert exposure(durations,[5,10,15,20])['max_work_exposed']==24
    assert exposure(durations,fixed_count_plan(durations,4))['max_work_exposed']==22
    regular=exposure(durations,list(range(2,21,2)))
    adaptive=exposure(durations,bounded_plan(durations,10))
    assert regular['max_work_exposed']==12 and adaptive['max_work_exposed']==10
    assert adaptive['save_count_including_final']==10
    assert regular['mean_at_uniform_completion_boundaries']==6.05
    assert adaptive['mean_at_uniform_completion_boundaries']==6.55
    bounded_checks = fixed_count_checks = 0
    # Exhaustive finite positive and zero-duration cases with independent partition oracle.
    for n in range(1,6):
        for xs in product(range(4),repeat=n):
            optima = [min(exact_peak(xs,c) for c in partitions(n,k)) for k in range(1,n+1)]
            for k,peak in enumerate(optima,1):
                cuts=fixed_count_plan(xs,k)
                assert len(cuts)==k and exact_peak(xs,cuts)==peak, (xs,k,cuts)
                assert exposure(xs,cuts)['max_work_exposed']==peak
                fixed_count_checks += 1
            for bound in range(max(xs),sum(xs)+1):
                cuts=bounded_plan(xs,bound)
                expected=next(k for k,peak in enumerate(optima,1) if peak<=bound)
                assert len(cuts)==expected and exact_peak(xs,cuts)<=bound,(xs,bound,cuts)
                bounded_checks += 1
    errors = [lambda: bounded_plan([2,13,1],10),lambda: bounded_plan([],1),
              lambda: bounded_plan([1,-1],2),lambda: bounded_plan([True],1),
              lambda: fixed_count_plan([1],2),lambda: exposure([1,2],[1]),
              lambda: exposure([1,2],[1,1,2]),lambda: conditional_risk(0,.1,.95),
              lambda: conditional_risk(1,float('nan'),.95),lambda: conditional_risk(2,.1,0)]
    for f in errors:
        try: f()
        except ValueError: pass
        else: raise AssertionError('invalid input admitted')
    r=conditional_risk(40,.01,.95)
    assert math.isclose(r['conditional_survival'],.99**40,rel_tol=1e-12)
    assert math.isclose((1-r['max_constant_hazard_for_target'])**40,.95,rel_tol=1e-12)
    assert conditional_risk(1,1,1)['conditional_survival']==0
    assert conditional_risk(1,0,1)['conditional_survival']==1
    return {'bounded_partition_checks':bounded_checks,'fixed_count_partition_checks':fixed_count_checks,
            'invalid_input_checks':len(errors),'historical_example_reproduced':True,
            'hazard_reference_checks':4}


def main():
    report={'scope':'synthetic finite policy examples and exact ordered partition arithmetic; no actual Skill invocation, clicks or backend enforcement',
            **action_tests(),'routing_cases':routing_tests(),**checkpoint_tests(),**language_parity_tests()}
    print(json.dumps(report,indent=2))
    print('ALL ASSERTIONS PASSED')


if __name__=='__main__':
    main()
