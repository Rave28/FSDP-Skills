"""Optional declared presentation check. No native UI, telemetry, or execution."""
INTENTS = ('none', 'next_action', 'external_wait', 'decision', 'explorer')
SUPPORT = ('available', 'unavailable', 'unknown')
SURFACES = ('direct', 'native', 'text_equivalent', 'description_only', 'inert', 'source_example')


def review(context, draft):
    """Return an authoring disposition, not an observation of client rendering.

    `intent` is already selected by the caller, not inferred from keywords.
    `work_ready` means authorized work should continue before this boundary.
    `semantic_match` covers request identity/scope/effect or explorer semantics.
    `functional_binding` is a declared authoring property, not a live click test.
    """
    if not isinstance(context, dict) or not isinstance(draft, dict):
        raise ValueError('objects required')
    if context.get('intent') not in INTENTS or context.get('support') not in SUPPORT:
        raise ValueError('invalid context')
    if draft.get('surface') not in SURFACES:
        raise ValueError('invalid surface')
    for obj, fields in ((context, ('protected', 'plain_text', 'work_ready', 'fallback_needed')),
                        (draft, ('semantic_match', 'functional_binding', 'usable_fallback'))):
        if any(type(obj.get(k)) is not bool for k in fields):
            raise ValueError('explicit booleans required')
    intent, surface = context['intent'], draft['surface']
    if context['protected']:
        expected = 'PROTECTED_FORMAT'
        disposition = 'PRESERVE_EXACT_FORMAT'
    elif context['work_ready']:
        expected = 'CONTINUE_WORK'
        disposition = 'CONTINUE_AUTHORIZED_WORK'
    elif intent == 'none':
        expected = 'DIRECT'
        disposition = 'KEEP_DIRECT' if surface == 'direct' else 'REMOVE_UNNEEDED_INTERACTION'
    elif context['plain_text'] or context['support'] != 'available':
        expected = 'TEXT_EQUIVALENT'
        disposition = ('KEEP_TEXT_EQUIVALENT' if surface == 'text_equivalent' and draft['semantic_match']
                       else 'AUTHOR_USABLE_TEXT_EQUIVALENT')
    else:
        expected = 'NATIVE'
        if surface != 'native' or not draft['semantic_match'] or not draft['functional_binding']:
            disposition = 'AUTHOR_OR_REPAIR_NATIVE'
        elif context['fallback_needed'] and not draft['usable_fallback']:
            disposition = 'ADD_TEXT_EQUIVALENT'
        else:
            disposition = 'AUTHORING_CONTRACT_MET'
    return dict(expected=expected, disposition=disposition,
                client_render_verified=False, action_performed=False)
