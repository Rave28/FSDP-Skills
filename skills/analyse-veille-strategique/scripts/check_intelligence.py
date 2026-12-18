"""Optional V1.1 record arithmetic, references and clock checks.

Checks declared records only. Does not verify source content, evidence truth,
independence, authority, world completeness, market outcomes or feasibility.
"""
from collections import defaultdict, deque
from datetime import date, datetime, timedelta
from fractions import Fraction
import re

BLOCKS = ('decision_context', 'evidence_trace', 'actionability',
          'decision_discriminators', 'revision_links', 'outcomes')
STAMP = re.compile(r'\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d{1,6})?(?:Z|[+-]\d{2}:\d{2})\Z')


def text_ok(v):
    return isinstance(v, str) and bool(v.strip())


def temporal_state(stages, cutoff, deadline=None, require_deadline=False):
    """Classify one declared serial pipeline, even with partial observations.

    cutoff applies to publication/receipt/verification (first three stages).
    Deadline applies to all stages when the completion path is checked.
    Contradictory known ordering precedes late; missing data cannot prove timely.
    """
    observed = [t for t in stages if t is not None]
    if any(a > b for a, b in zip(observed, observed[1:])):
        return 'INCONSISTENT'
    if cutoff is not None and any(t is not None and t > cutoff for t in stages[:3]):
        return 'LATE'
    if deadline is not None and any(t is not None and t > deadline for t in stages):
        return 'LATE'
    if cutoff is None or (require_deadline and deadline is None) or any(t is None for t in stages):
        return 'UNKNOWN'
    return 'TIMELY'


def _day(v):
    if isinstance(v, str) and re.fullmatch(r'\d{4}-\d{2}-\d{2}', v):
        try:
            return date.fromisoformat(v)
        except ValueError:
            pass
    return None


def _index(rows):
    # Caller has passed the base schema checks.
    return {r['id']: r for r in rows}


def empty_report(status):
    return {'version': '1.1', 'status': status,
            'semantic_validation': 'NOT_PERFORMED',
            'operational_validation': 'NOT_PERFORMED',
            'independence_validation': 'NOT_PERFORMED',
            'blocks': {k: 'NOT_CHECKED' for k in BLOCKS},
            'derived': {k: [] for k in ('evidence','trace_coverage','actionability',
                                       'discriminators','revision_impact','outcomes')}}


def check_extension(doc):
    errors, warnings = [], []
    result = empty_report('NOT_REQUESTED')
    sources, signals, decisions = (_index(doc[k]) for k in ('sources','signals','decisions'))
    derived = result['derived']

    # Earlier V1.0 ignored these illustrative extra fields. Preserve legacy
    # registers; warn rather than invent a time-of-day or calendar/timezone.
    for did, decision in decisions.items():
        if 'decision_date' not in decision and 'deadline' not in decision:
            continue
        warnings.append(f'decision {did}: legacy decision_date/deadline are advisory; normalize into V1.1 clock records')
        day = _day(decision.get('decision_date'))
        if day is not None:
            for cid in decision['signals']:
                for sid in signals[cid]['sources']:
                    pub = _day(sources[sid].get('published'))
                    if pub is not None and pub > day:
                        warnings.append(f'decision {did}: later publication date in source {sid}; possible temporal leakage; review calendar basis and exact availability')

    if 'strategic_intelligence' not in doc:
        return errors, warnings, result
    ext = doc['strategic_intelligence']
    if not isinstance(ext, dict) or ext.get('version') != '1.1':
        errors.append('strategic_intelligence: expected object with version "1.1"')
        result['status'] = 'INVALID'
        return errors, warnings, result
    for k in ext:
        if k not in BLOCKS and k != 'version':
            warnings.append(f'strategic_intelligence: unrecognized field {k!r} not checked')

    def require_text(row, field, tag):
        v = row.get(field)
        if not text_ok(v):
            errors.append(f'{tag}: missing/non-text {field}')
            return None
        return v

    def choice(row, field, choices, tag, default=None):
        v = row.get(field, default)
        if not isinstance(v, str) or v not in choices:
            errors.append(f'{tag}: invalid {field}')
            return None
        return v

    def ident(row, field, index, tag):
        v = require_text(row, field, tag)
        if v is not None and v not in index:
            errors.append(f'{tag}: unknown {field} {v}')
            return None
        return v

    def text_list(row, field, tag, *, nullable=False, optional=False, index=None):
        if field not in row and optional:
            return None
        v = row.get(field)
        if v is None and nullable:
            return None
        if not isinstance(v, list) or not all(text_ok(x) for x in v):
            errors.append(f'{tag}: {field} must be an array of nonempty strings' + (' or null' if nullable else ''))
            return None
        if len(v) != len(set(v)):
            errors.append(f'{tag}: duplicate {field} entries')
        if index is not None:
            for x in v:
                if x not in index:
                    errors.append(f'{tag}: unknown {field} entry {x}')
        return v

    def clock(row, field, tag, required=True):
        if field not in row:
            if required:
                errors.append(f'{tag}: missing {field}; use null for unknown')
            return None
        v = row[field]
        if v is None:
            return None
        if isinstance(v, str) and STAMP.fullmatch(v) and not v.endswith('-00:00'):
            try:
                # fromisoformat normalizes some invalid minute fields, so
                # explicitly reject them rather than silently changing input.
                if not v.endswith('Z') and (int(v[-5:-3]) > 23 or int(v[-2:]) > 59):
                    raise ValueError('invalid offset')
                parsed = datetime.fromisoformat(v.replace('Z','+00:00'))
                if parsed.utcoffset() is not None:
                    return parsed
            except (ValueError, OverflowError):
                pass
        errors.append(f'{tag}: invalid {field}; use offset-aware YYYY-MM-DDTHH:MM:SS[.ffffff]Z or +/-HH:MM, or null')
        return None

    def nonnegative(row, field, tag, required=True):
        if field not in row:
            if required:
                errors.append(f'{tag}: missing {field}; use null for unknown')
            return None
        v = row[field]
        if v is None:
            return None
        if type(v) is not int or v < 0:
            errors.append(f'{tag}: invalid {field}; nonnegative integer or null required')
            return None
        return v

    def records(key, id_field='id'):
        if key not in ext:
            result['blocks'][key] = 'NOT_SUPPLIED'
            return []
        rows = ext[key]
        if not isinstance(rows, list):
            errors.append(f'{key}: expected array')
            result['blocks'][key] = 'INVALID'
            return []
        result['blocks'][key] = 'EMPTY' if not rows else len(rows)
        out, seen = [], set()
        for i, row in enumerate(rows):
            tag = f'{key}[{i}]'
            if not isinstance(row, dict):
                errors.append(f'{tag}: expected object')
                continue
            v = require_text(row, id_field, tag)
            if v is None:
                continue
            if v in seen:
                errors.append(f'{tag}: duplicate {id_field} {v}')
                continue
            seen.add(v)
            out.append((f'{key} {v}', row))
        return out

    contexts = {}
    for tag, row in records('decision_context','decision_id'):
        did = ident(row,'decision_id',decisions,tag)
        cutoff = clock(row,'decision_cutoff',tag)
        actual = clock(row,'decision_at',tag,required=False)
        deadline = clock(row,'completion_deadline',tag)
        known = [t for t in (cutoff,actual) if t is not None]
        alternatives = text_list(row,'alternatives',tag,nullable=True,optional=True)
        for field in ('constraints','objectives'):
            text_list(row,field,tag,nullable=True,optional=True)
        if did is not None:
            contexts[did] = {'cutoff': min(known) if known else None,
                             'deadline':deadline,'alternatives':alternatives}

    def context_for(row, tag):
        did = ident(row,'decision_id',decisions,tag)
        if did is None:
            return None, None
        if did not in contexts:
            errors.append(f'{tag}: no decision_context for {did}')
            return did, None
        return did, contexts[did]

    traces_by_decision = defaultdict(list)
    traced_pairs = defaultdict(set)
    groups = defaultdict(set)
    for tag, row in records('evidence_trace'):
        did, ctx = context_for(row,tag)
        cid = ident(row,'signal_id',signals,tag)
        sid = ident(row,'source_id',sources,tag)
        valid_link = did is not None and cid is not None and sid is not None
        if valid_link:
            if cid not in decisions[did]['signals'] or sid not in signals[cid]['sources']:
                errors.append(f'{tag}: source/signal/decision link is inconsistent with base register')
                valid_link = False
        revision = row.get('source_revision_id')
        if 'source_revision_id' not in row or (revision is not None and not text_ok(revision)):
            errors.append(f'{tag}: source_revision_id must be text or null')
        declared_revision = sources[sid].get('revision_id') if sid is not None else None
        if revision is not None and text_ok(declared_revision) and revision != declared_revision:
            errors.append(f'{tag}: source revision mismatch')
        elif not text_ok(revision) or not text_ok(declared_revision):
            warnings.append(f'{tag}: exact source revision binding unresolved')
        require_text(row,'passage',tag)
        require_text(row,'scope',tag)
        relation = choice(row,'relation',{'supports','challenges','context'},tag)
        use = choice(row,'use',{'basis','retrospective','context'},tag)
        semantic = choice(row,'semantic_review',{'pending','reviewed','mismatch','uncertain'},tag)
        if semantic in ('reviewed','mismatch','uncertain'):
            require_text(row,'review_note',tag)
        if semantic == 'mismatch' and use == 'basis':
            errors.append(f'{tag}: declared semantic mismatch cannot serve as decision basis')
        elif semantic in ('pending','uncertain') and use == 'basis':
            warnings.append(f'{tag}: decision basis needs semantic review; checker cannot assess relevance or truth')
        if sid is not None and use == 'basis' and sources[sid]['access'] != 'inspected':
            warnings.append(f'{tag}: basis refers to {sources[sid]["access"]} source; no inspected factual evidence established')
            if sources[sid]['access'] == 'synthetic' and cid is not None and signals[cid]['status'] == 'observed':
                errors.append(f'{tag}: synthetic source cannot establish observed factual claim')
        if relation == 'context' and use == 'basis':
            warnings.append(f'{tag}: contextual evidence is not direct support of the signal claim')
        group = row.get('provenance_group')
        if group is not None and not text_ok(group):
            errors.append(f'{tag}: provenance_group must be text or null')
        if not text_ok(group):
            warnings.append(f'{tag}: evidence-generating origin group unknown')
        elif valid_link:
            groups[(did,cid,group)].add(sid)
        text_list(row,'shared_assumptions',tag,nullable=True,optional=True)
        stages = [clock(row,k,tag) for k in ('published_at','known_by','verified_at')]
        state = temporal_state(stages,ctx['cutoff'] if ctx else None)
        # The old date has no timezone. A mismatch may be a calendar or
        # revision issue; do not clear an otherwise timely trace until resolved.
        if sid is not None and stages[0] is not None:
            pub_day = _day(sources[sid].get('published'))
            if pub_day is not None and pub_day != stages[0].date():
                warnings.append(f'{tag}: precise publication timestamp and legacy date differ; reconcile calendar and revision')
                if state == 'TIMELY':
                    state = 'UNKNOWN'
        if state == 'INCONSISTENT':
            errors.append(f'{tag}: inconsistent evidence clocks')
        elif state == 'LATE':
            if use == 'basis':
                errors.append(f'{tag}: late basis; not admissible at the decision cutoff')
            else:
                warnings.append(f'{tag}: late information retained only for context or retrospective review')
        elif state == 'UNKNOWN' and use == 'basis':
            warnings.append(f'{tag}: temporal eligibility unknown; do not count as timely basis')
        item = {'id':row['id'],'decision_id':did,'signal_id':cid,'source_id':sid,
                'relation':relation,'use':use,'eligibility':state,'semantic_review':semantic}
        derived['evidence'].append(item)
        if valid_link:
            traces_by_decision[did].append(item)
            traced_pairs[did].add((cid,sid))

    for (did,cid,group), members in groups.items():
        if len(members) > 1:
            warnings.append(f'decision {did}, signal {cid}: shared provenance {group}; {len(members)} source records are not independent evidence by count')
    decision_groups = defaultdict(set)
    for (did,cid,group), members in groups.items():
        decision_groups[(did,group)].update(members)
    for (did,group), members in decision_groups.items():
        if len(members)>1:
            warnings.append(f'decision {did}: shared provenance {group} across linked evidence; independence remains unverified')
    for did in contexts:
        expected = {(cid,sid) for cid in decisions[did]['signals'] for sid in signals[cid]['sources']}
        missing = sorted(expected - traced_pairs[did])
        if missing:
            warnings.append(f'decision {did}: no trace for {len(missing)} linked signal/source pair(s); advanced evidence coverage partial')
        basis = [r for r in traces_by_decision[did] if r['use'] == 'basis']
        if not basis:
            warnings.append(f'decision {did}: no declared basis traces; no temporal basis clearance')
        derived['trace_coverage'].append({'decision_id':did,'linked_pairs':len(expected),
             'untraced_pairs':[{'signal_id':c,'source_id':s} for c,s in missing],
             'basis_trace_count':len(basis),'basis_timely_count':sum(r['eligibility']=='TIMELY' for r in basis),
             'scope':'Declares coverage of linked records, not completeness or factual admissibility.'})

    def worlds(row,tag):
        raw = row.get('worlds')
        if not isinstance(raw,list) or not raw:
            errors.append(f'{tag}: worlds must be a nonempty array')
            return []
        out,seen = [],set()
        for i,w in enumerate(raw):
            wt = f'{tag} world[{i}]'
            if not isinstance(w,dict):
                errors.append(f'{wt}: expected object')
                continue
            wid = require_text(w,'id',wt)
            if wid is None:
                continue
            if wid in seen:
                errors.append(f'{wt}: duplicate world ID {wid}')
                continue
            seen.add(wid)
            out.append((wt,w))
        return out

    for tag,row in records('actionability','decision_id'):
        start_errors = len(errors)
        did,ctx = context_for(row,tag)
        scope = choice(row,'worlds_scope',{'declared_complete','examples_only'},tag)
        require_text(row,'assumptions',tag)
        per_world = []
        for wt,w in worlds(row,tag):
            local_errors = len(errors)
            stages = [clock(w,k,wt) for k in ('published_at','known_by','verified_at','decision_at')]
            completion = clock(w,'completion_at',wt,required=False)
            duration = nonnegative(w,'remaining_duration_seconds',wt,required=False)
            supplied_deadline = clock(w,'deadline',wt,required=False)
            fixed_deadline = ctx['deadline'] if ctx else None
            if supplied_deadline is not None and fixed_deadline is not None and supplied_deadline != fixed_deadline:
                errors.append(f'{wt}: conflicts with fixed completion_deadline')
            deadline = fixed_deadline if fixed_deadline is not None else supplied_deadline
            if duration is not None and stages[2] is not None:
                try:
                    inferred = stages[2] + timedelta(seconds=duration)
                    if completion is not None and completion != inferred:
                        errors.append(f'{wt}: completion_at conflicts with exact remaining serial duration')
                    else:
                        completion = inferred
                except (OverflowError,ValueError):
                    errors.append(f'{wt}: remaining duration outside representable clock range')
            state = temporal_state(stages+[completion],ctx['cutoff'] if ctx else None,deadline,True)
            if state == 'INCONSISTENT':
                errors.append(f'{wt}: inconsistent serial clock order')
            if len(errors) != local_errors:
                state = 'INCONSISTENT'
            margin = (deadline-completion).total_seconds() if deadline is not None and completion is not None and state != 'INCONSISTENT' else None
            per_world.append({'id':w['id'],'state':state,'margin_seconds':margin})
        states = {w['state'] for w in per_world}
        if len(errors) != start_errors or 'INCONSISTENT' in states:
            state = 'INCONSISTENT'
        elif 'LATE' in states:
            state = 'LATE_IN_AT_LEAST_ONE_WORLD'
        elif not per_world or 'UNKNOWN' in states or scope is None:
            state = 'UNKNOWN'
        elif scope == 'declared_complete':
            state = 'TIMELY_IN_DECLARED_WORLDS'
        else:
            state = 'SAMPLED_TIMELY_ONLY'
        if 'claimed_state' in row and row['claimed_state'] != state:
            errors.append(f'{tag}: claimed_state contradicts calculated state {state}')
        if state != 'TIMELY_IN_DECLARED_WORLDS' and not text_ok(row.get('fallback')):
            warnings.append(f'{tag}: no fallback documented for incomplete/late timing')
        derived['actionability'].append({'decision_id':did,'worlds_scope':scope,'state':state,'worlds':per_world,
             'scope':'Serial timing under supplied worlds; not operational feasibility, actual authorization or real-world guarantee.'})

    for tag,row in records('decision_discriminators','decision_id'):
        start_errors = len(errors)
        did,ctx = context_for(row,tag)
        scope = choice(row,'worlds_scope',{'declared_complete','examples_only'},tag)
        sets = []
        for wt,w in worlds(row,tag):
            require_text(w,'interpretation',wt)
            actions = text_list(w,'acceptable_actions',wt,nullable=True,index=ctx['alternatives'] if ctx else None)
            sets.append(None if actions is None else set(actions))
        common = sorted(set.intersection(*sets)) if sets and all(s is not None for s in sets) and len(errors)==start_errors else None
        if common == [] and not text_ok(row.get('observation')):
            warnings.append(f'{tag}: no common acceptable action in supplied worlds; identify discriminator, fallback or unresolved choice')
        derived['discriminators'].append({'decision_id':did,'worlds_scope':scope,'common_actions':common,
            'scope':'Intersection of declared acceptable sets only, not optimality or real-world completeness.'})

    graph = defaultdict(set)
    revision_nodes = set()
    for tag,row in records('revision_links'):
        pred = ident(row,'predecessor_source_id',sources,tag)
        succ = ident(row,'successor_source_id',sources,tag)
        require_text(row,'semantic_change',tag)
        review = choice(row,'review_state',{'pending','reviewed'},tag)
        comp = choice(row,'metric_comparability',{'same_definition','bridge_documented','incomparable','unknown'},tag,default='unknown')
        if comp == 'bridge_documented':
            require_text(row,'comparability_basis',tag)
        if review == 'reviewed':
            require_text(row,'review_note',tag)
        if pred is None or succ is None:
            continue
        if pred == succ:
            errors.append(f'{tag}: revision must have distinct source IDs')
        graph[pred].add(succ)
        revision_nodes.update((pred,succ))
        affected_signals = sorted(cid for cid,s in signals.items() if pred in s['sources'])
        affected_decisions = sorted(did for did,d in decisions.items() if set(d['signals']) & set(affected_signals))
        for field,index,expected in (('affected_claims',signals,affected_signals),('affected_decisions',decisions,affected_decisions)):
            declared = text_list(row,field,tag,nullable=True,optional=True,index=index)
            if declared is not None and set(expected)-set(declared):
                errors.append(f'{tag}: {field} omits linked dependencies')
            if review == 'reviewed' and declared is None:
                warnings.append(f'{tag}: reviewed declaration lacks {field}; verify downstream coverage')
        derived['revision_impact'].append({'id':row['id'],'predecessor_source_id':pred,'successor_source_id':succ,
              'linked_signals':affected_signals,'linked_decisions':affected_decisions,
              'metric_comparability':comp,'review_state':review,
              'scope':'Direct dependencies in this register; semantic impact and external dependencies need review.'})
    if revision_nodes:
        indegree = dict.fromkeys(revision_nodes,0)
        for dest in graph.values():
            for v in dest:
                indegree[v]+=1
        queue=deque(v for v in indegree if indegree[v]==0)
        count=0
        while queue:
            u=queue.popleft();count+=1
            for v in graph[u]:
                indegree[v]-=1
                if indegree[v]==0:
                    queue.append(v)
        if count!=len(revision_nodes):
            errors.append('revision_links: revision graph contains cycle')

    for tag,row in records('outcomes'):
        start_errors = len(errors)
        did = ident(row,'decision_id',decisions,tag)
        require_text(row,'denominator_definition',tag)
        require_text(row,'measurement_scope',tag)
        srcs = text_list(row,'source_ids',tag,index=sources)
        if not srcs:
            warnings.append(f'{tag}: no linked outcome source; no measured result established')
        n,o,s,f,u=(nonnegative(row,k,tag) for k in ('eligible_count','observed_count','verified_success_count','failure_count','unknown_count'))
        bounds=None
        # Check known pairwise contradictions even if some counts are absent.
        if n is not None and any(v is not None and v>n for v in (o,s,f,u)):
            errors.append(f'{tag}: count exceeds eligible_count')
        if o is not None and any(v is not None and v>o for v in (s,f)):
            errors.append(f'{tag}: classified count exceeds observed_count')
        if o is not None and s is not None and f is not None and s+f>o:
            errors.append(f'{tag}: successes plus failures exceed observed_count')
        if n is not None and all(v is not None for v in (s,f,u)) and s+f+u!=n:
            errors.append(f'{tag}: successes + failures + unknown must equal eligible_count')
        if all(v is not None for v in (n,o,s,f,u)) and len(errors)==start_errors:
            if n:
                bounds=[str(Fraction(s,n)),str(Fraction(s+u,n))]
            else:
                warnings.append(f'{tag}: zero eligible denominator; rate undefined')
        elif len(errors)==start_errors:
            warnings.append(f'{tag}: outcome counts incomplete; rate bounds unknown')
        derived['outcomes'].append({'id':row['id'],'decision_id':did,'fraction_bounds':bounds,
             'scope':'Logical fixed-cohort bounds; not a confidence interval or causal effect.'})

    has_records = any(type(v) is int and v>0 for v in result['blocks'].values())
    result['status'] = 'INVALID' if errors else 'CHECKED_WITH_LIMITS' if has_records else 'NO_RECORDS'
    return errors,warnings,result
