"""Advisory intake of captured row-local scalar evidence after intent changes.

Reuse the original consumer evaluator and complete-batch receiver. Inputs are
independently retained requests and domain-reviewed exact receipt/rebinding
records. No read, effect, live review, persistence, or permission is created.
"""
import copy

import consumer_projection as cp
from cognitive_workspace import digest, need, pin, is_text, UNRESOLVED, RESOLVED

_CAPTURE_KEYS = {'row', 'request_sha256', 'source', 'semantic_pin', 'row_binding',
                 'value', 'receipt_sha256'}


def binding_review(capture, current, proof_sha256):
    """Describe the exact current-scope review to be independently established.

    This helper is only a serialization convention, not proof generation or
    admission. The domain reviewer must establish semantic equality, current
    admissibility, and the fresh proof's scope before supplying this record.
    """
    return {'capture_sha256': digest(capture),
            'previous_source': copy.deepcopy(capture['source']),
            'current_source': copy.deepcopy(current['source']),
            'row': capture['row'],
            'semantic_pin': current['rows'][capture['row']]['semantic_pin'],
            'proof_sha256': proof_sha256}


def _within(case, row, value):
    lo, hi = case['rows'][row]['bounds'] or [0, case['maximum']]
    return lo <= value <= hi


def reconcile(previous, issued, current, active, captured, reviewed_receipts,
              reviewed_rebindings, effects):
    """Return a fresh local proposal for independently supplied current intent.

    Row requests are retained independently of the response. A captured subset
    is not a new request. The `reviewed_*` maps are caller-reviewed observations,
    not part of the untrusted receipt body. Cross-revision reuse needs an exact
    current witness and unchanged complete semantic pin. Contradictory admitted
    evidence holds publication; neither support is silently overwritten. Keep
    the effect ledger intact. Unreturned is not an observed pending status.
    """
    out = {'external_effects': 'NONE', 'effects': copy.deepcopy(effects),
           'prior_request': 'NOT_REISSUED'}
    try:
        need(isinstance(effects, dict) and all(is_text(k) and isinstance(v, dict)
             and is_text(v.get('identity')) and v.get('status') in UNRESOLVED | RESOLVED
             for k, v in effects.items()), 'effect ledger')
        digest(effects)
        # Reuse the exact previous compiler as the request oracle. The old view
        # must be independently retained, never reconstructed from reply text.
        try:
            need(isinstance(issued, dict) and issued['status'] == 'CURRENT_CONSUMER_VIEW', 'issued request')
            rebuilt = cp.project(previous, issued['active'],
                                 use_fek=issued['mode'] == 'FEK_PLAN',
                                 max_rows=issued['max_rows'])
            need(rebuilt == issued, 'issued request differs from original case')
        except (ValueError, TypeError, KeyError, AttributeError, OverflowError) as e:
            return dict(out, status='HOLD_INVALID_REQUEST', detail=str(e))
        now = cp.project(current, active)
        if now['status'] != 'CURRENT_CONSUMER_VIEW':
            return dict(out, status='HOLD_CURRENT_CONSUMER', detail=now)
        need(isinstance(captured, dict) and len(captured) <= 4096
             and all(map(is_text, captured)), 'captured row map')
        need(isinstance(reviewed_receipts, dict) and set(reviewed_receipts) <= set(captured)
             and all(pin(v) for v in reviewed_receipts.values()), 'independent receipt review map')
        need(isinstance(reviewed_rebindings, dict) and set(reviewed_rebindings) <= set(captured),
             'independent rebinding review map')
        digest(captured); digest(reviewed_rebindings)
        requests = {r['id']: r for r in issued['requests']}
        same_case = previous == current and sorted(active) == issued['active']
        unreturned = sorted(set(requests) - set(captured))
        same_contract = (previous['source']['family'] == current['source']['family']
                         and all(previous[k] == current[k] for k in ('scalar','unit','maximum')))
        same_source = previous['source'] == current['source']
        out.update(prior_request=('STALE_NOT_REISSUED' if not same_case else
                                  'PARTIAL_NOT_REISSUED' if unreturned else 'COMPLETE_NOT_REISSUED'),
                   issued_view_sha256=issued['view_sha256'], current_case_sha256=digest(current),
                   captures=copy.deepcopy(captured), unreturned=unreturned)
        proposal = copy.deepcopy(current)
        results, conflicts = {}, []
        for k, r in sorted(captured.items()):
            req = requests.get(k)
            result = {'status': 'HOLD_CAPTURE_BINDING'}
            results[k] = result
            if not (req and isinstance(r,dict) and set(r) == _CAPTURE_KEYS and r['row'] == k
                    and r['request_sha256'] == issued['view_sha256']
                    and r['source'] == previous['source']
                    and r['semantic_pin'] == req['semantic_pin']
                    and r['row_binding'] == req['row_binding']
                    and type(r['value']) is int and 0 <= r['value'] <= previous['maximum']
                    and pin(r['receipt_sha256'])):
                continue
            if reviewed_receipts.get(k) != digest(r):
                result['status'] = 'HOLD_RECEIPT_REVIEW'; continue
            if not _within(previous,k,r['value']):
                result.update(status='HOLD_SUPPORT_CONFLICT',scope='historical')
                conflicts.append(k); continue
            if not same_contract:
                result['status']='HISTORICAL_ONLY_CONTRACT_CHANGED'; continue
            if k not in current['rows']:
                result['status']='HISTORICAL_ONLY_OUT_OF_SCOPE'; continue
            if r['semantic_pin'] != current['rows'][k]['semantic_pin']:
                result['status']='HISTORICAL_ONLY_CHANGED_SEMANTICS'; continue
            support = r['receipt_sha256']
            status = 'ADMITTED_CURRENT'
            if not same_source:
                review = reviewed_rebindings.get(k)
                if not (isinstance(review,dict) and pin(review.get('proof_sha256'))
                        and review == binding_review(r,current,review['proof_sha256'])):
                    result['status']='HOLD_REBINDING'; continue
                support = digest({'type':'current-scope-rebinding-v1','capture':r,'review':review})
                result['rebinding'] = copy.deepcopy(review)
                status = 'REBOUND_CURRENT'
            if not _within(current,k,r['value']):
                result.update(status='HOLD_SUPPORT_CONFLICT',scope='current')
                conflicts.append(k); continue
            # Keep exact existing support rather than overwriting an equal value.
            if current['rows'][k]['bounds'] == [r['value'],r['value']]:
                result['status']='ALREADY_CURRENT'; continue
            proposal['rows'][k].update(bounds=[r['value'],r['value']],support_pin=support)
            result.update(status=status, support_pin=support)
        out.update(rows=results, conflicts=conflicts)
        if conflicts:
            # Both historical and current support are retained. Do not expose a
            # ready current view until the domain owner resolves the conflict.
            for result in results.values():
                if result['status'] in ('ADMITTED_CURRENT','REBOUND_CURRENT'):
                    result['eligible_status'] = result['status']
                    result['status'] = 'COMPATIBLE_NOT_PUBLISHED'
            return dict(out,status='HOLD_SUPPORT_CONFLICT')
        # A complete, unchanged request already has a correct atomic path.
        if same_case and set(captured) == set(requests) and all(
                v['status'] in ('ADMITTED_CURRENT','ALREADY_CURRENT') for v in results.values()):
            observations={k:{'semantic_pin':r['semantic_pin'],'value':r['value'],
                             'receipt_sha256':r['receipt_sha256']} for k,r in captured.items()}
            normal=cp.refine(previous,issued,observations,active)
            need(normal['status']=='REFINED_VIEW','original receiver failed')
            return dict(out,status='CURRENT_RECEIPT_PROPOSAL',route='EXISTING_REFINE',
                        case=normal['case'],view=normal['view'])
        view=cp.project(proposal,active)
        need(view['status']=='CURRENT_CONSUMER_VIEW','new current projection')
        return dict(out,status='CURRENT_RECEIPT_PROPOSAL',route='SELECTIVE_RECEIPTS',
                    case=proposal,view=view)
    except (ValueError,TypeError,KeyError,AttributeError,OverflowError) as e:
        return dict(out,status='HOLD_INVALID_INPUT',detail=str(e))
