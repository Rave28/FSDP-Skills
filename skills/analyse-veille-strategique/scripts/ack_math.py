"""Optional exact aids for admitted finite ACK-derived intelligence models.

These compute conditional certificates, not world completeness, source truth,
permissions, real costs, causal effects or field performance. See the two ACK
references for the contracts. No I/O, network, persistent storage or dependencies
outside the standard library and the unchanged decision_math helper.
"""
from collections import defaultdict
from fractions import Fraction
from functools import lru_cache
from itertools import combinations, permutations, product
from math import prod
from decision_math import rational

MAX_WORLDS = 12
MAX_PROBES = 12
MAX_SNAPSHOT_COMBINATIONS = 100_000
MAX_CHECKS = 8


def _seq(x, name, limit=None, empty=False):
    if not isinstance(x, (list, tuple)) or (not x and not empty):
        raise ValueError(f'{name}: expected a declared sequence')
    if limit is not None and len(x) > limit:
        raise ValueError(f'{name}: outside small finite helper scope ({limit})')
    return tuple(x)


def _symbol(x):
    if type(x) not in (int, str) or x == '':
        raise ValueError('Symbols must be explicit nonempty strings or integers; no unknowns')
    return x


def _integer(x, name, minimum=0):
    if type(x) is not int or x < minimum:
        raise ValueError(f'{name}: expected integer >= {minimum}')
    return x


def _cost(x, positive=False):
    q = rational(x)
    if q < 0 or (positive and q == 0):
        raise ValueError('Cost must be nonnegative (strictly positive when specified)')
    return q


def _subsets(xs):
    return (s for k in range(len(xs)+1) for s in combinations(xs,k))


def _matrix(rows, n, name):
    out = tuple(tuple(_symbol(v) for v in _seq(r, name))
                for r in _seq(rows, name, MAX_PROBES, empty=True))
    if any(len(r) != n for r in out):
        raise ValueError(f'{name}: every row must describe the same complete world set')
    return out


def _actions(accepted):
    return tuple(frozenset(_symbol(v) for v in _seq(a, 'actions', empty=True))
                 for a in _seq(accepted, 'worlds', MAX_WORLDS))


def _chosen(xs, n):
    out = _seq(xs, 'chosen probes', empty=True)
    if any(type(i) is not int or i < 0 or i >= n for i in out) or len(set(out)) != len(out):
        raise ValueError('Chosen probes must be unique indices in the offered menu')
    return tuple(sorted(out))


def _tags(tags, n):
    if tags is None:
        return (0,) * n
    tags = tuple(_symbol(t) for t in _seq(tags, 'retained tags'))
    if len(tags) != n:
        raise ValueError('One tag per world required')
    return tags


def _groups(worlds, observations, chosen, tags=None):
    groups = defaultdict(list)
    for w in worlds:
        groups[((tags[w],) if tags is not None else ()) + tuple(observations[j][w] for j in chosen)].append(w)
    return tuple(tuple(g) for g in groups.values())


def minimal_obstructions(accepted, tags=None):
    """Inclusion-minimal nonempty world subsets in a tag cell with no common action."""
    a = _actions(accepted); t = _tags(tags, len(a)); out = []
    for cell in _groups(range(len(a)), (), (), t):
        bad = []
        for s in _subsets(cell):
            if s and not any(b <= set(s) for b in bad) and not set.intersection(*(set(a[w]) for w in s)):
                bad.append(set(s)); out.append(s)
    return tuple(out)


def _acquisition_input(accepted, observations, domains, erasures, tags, corruption_budget):
    a = _actions(accepted); n = len(a)
    obs = _matrix(observations, n, 'observations')
    dom = tuple(_symbol(d) for d in _seq(domains, 'declared failure domains', empty=True))
    if len(dom) != len(obs):
        raise ValueError('Declare a failure domain for every offered probe; unknown is not independence')
    r = _integer(erasures, 'erasures')
    if _integer(corruption_budget, 'corruption_budget') != 0:
        raise ValueError('This is an observed-erasure contract, not a corruption decoder')
    t = _tags(tags, n)
    return a, obs, dom, r, t


def _cover(bad, obs, dom, chosen, r):
    return tuple((b, tuple(dict.fromkeys(dom[j] for j in chosen if len({obs[j][w] for w in b}) > 1))) for b in bad)


def certify_acquisition(accepted, observations, domains, chosen, erasures=0, *, tags=None, corruption_budget=0):
    """Guarantee common action in every observed surviving cell of a complete finite model.

    Whole declared domains can disappear, loss identities are known, values of
    surviving probes are correct/stable, and any retained tag is always readable.
    A bad singleton cannot be resolved by observation. All domain assignments
    must be justified externally. Return a failing cell/domain witness if needed.
    """
    a, obs, dom, r, t = _acquisition_input(accepted, observations, domains, erasures, tags, corruption_budget)
    s = _chosen(chosen, len(obs)); bad = minimal_obstructions(tuple(tuple(x) for x in a), t)
    cover = _cover(bad, obs, dom, s, r)
    failures = [(b, d) for b,d in cover if len(d) <= r]
    if not failures:
        return {'valid': True, 'obstructions': cover, 'witness': None}
    b, lost = failures[0]
    surviving = tuple(j for j in s if dom[j] not in lost)
    cell = next(c for c in _groups(range(len(a)), obs, surviving, t) if set(b) <= set(c))
    return {'valid': False, 'obstructions': cover,
            'witness': {'worlds': cell, 'lost_domains': lost, 'obstruction': b,
                        'singleton_impossible': len(b)==1}}


def least_cost_acquisition(accepted, observations, domains, costs, erasures=0, *, tags=None, corruption_budget=0):
    """Exact minimum additive cost among offered fixed probe subsets (<=12 probes)."""
    a, obs, dom, r, t = _acquisition_input(accepted, observations, domains, erasures, tags, corruption_budget)
    c = tuple(_cost(x) for x in _seq(costs, 'probe costs', empty=True))
    if len(c) != len(obs): raise ValueError('Need cost per probe')
    bad = minimal_obstructions(tuple(tuple(x) for x in a), t)
    best = None
    for s in _subsets(tuple(range(len(obs)))):
        cost = sum((c[j] for j in s), Fraction(0))
        if best is not None and (cost, len(s), s) >= best: continue
        if all(len(d)>r for _,d in _cover(bad,obs,dom,s,r)):
            best=(cost,len(s),s)
    if best is None:
        return {'cost': None, 'chosen': None, 'certificate': certify_acquisition(accepted,observations,domains,tuple(range(len(obs))),r,tags=t,corruption_budget=corruption_budget)}
    cost,_,s=best
    return {'cost':cost,'chosen':s,'certificate':certify_acquisition(accepted,observations,domains,s,r,tags=t,corruption_budget=corruption_budget)}


def certify_retention(encoder_information, tags, tag_budget, requests, observations, domains, erasures=0, *, storage_allowed, corruption_budget=0):
    """Check a supplied deterministic tag and request-specific fixed query menus.

    Each request is {'accepted': per-world action sets, 'chosen': allowed probe
    indices}; all declared later requests may arrive in any admitted world.
    The actual encoder observation, not hidden state, determines the tag. Storage
    budget is number of distinct tags, not bytes. Storage and later access must
    be independently authorized, feasible and on time. No tag loss modeled.
    """
    if storage_allowed is not True: raise ValueError('Storage not explicitly admitted')
    h = tuple(_symbol(x) for x in _seq(encoder_information,'encoder information',MAX_WORLDS))
    if tags is None: raise ValueError('Declare the retained representation')
    t = _tags(tags,len(h)); k = _integer(tag_budget,'tag budget',1)
    if len(set(t)) > k: raise ValueError('Tag alphabet exceeds storage contract')
    if any(len({t[i] for i in range(len(h)) if h[i]==x})>1 for x in set(h)):
        raise ValueError('Tag depends on an unobserved distinction')
    out=[]
    for q in _seq(requests,'future request menu',32):
        if not isinstance(q,dict) or set(q)!={'accepted','chosen'} or len(_actions(q['accepted']))!=len(h):
            raise ValueError('Each admitted request needs world actions and its fixed lawful query menu')
        out.append(certify_acquisition(q['accepted'],observations,domains,q['chosen'],erasures,tags=t,corruption_budget=corruption_budget))
    return {'valid':all(x['valid'] for x in out),'tag_count':len(set(t)),'requests':tuple(out)}


def hybrid_policy(losses, observations, costs):
    """Exact deterministic worst-case total cost, stable perfect query replies.

    Actions by world: None means explicitly infeasible, not unknown loss.
    Query cost additive/nonnegative and paid once; no time/resource coupling or
    side effects. Prune non-splitting queries; direct terminal action allowed.
    Returns (cost, tree) or (None,None). Leaves use action indices. No real-world
    deployment, probability, expected-cost or randomization claims.
    """
    rows=_seq(losses,'terminal action costs',64)
    n=len(_seq(rows[0],'worlds',MAX_WORLDS))
    vals=tuple(tuple(None if v is None else _cost(v) for v in _seq(row,'action cost row')) for row in rows)
    if any(len(row)!=n for row in vals):raise ValueError('Costs must share a world set')
    obs=_matrix(observations,n,'observations'); c=tuple(_cost(x) for x in _seq(costs,'query costs',empty=True))
    if len(c)!=len(obs):raise ValueError('Need cost per offered query')
    @lru_cache(None)
    def solve(cell, remaining):
        term=[(max(row[w] for w in cell),i) for i,row in enumerate(vals) if all(row[w] is not None for w in cell)]
        if term:
            best,i=min(term); tree={'act':i}
        else:best=tree=None
        for j in remaining:
            parts=_groups(cell,obs,(j,))
            if len(parts)==1:continue
            rest=tuple(k for k in remaining if k!=j)
            children=[solve(p,rest) for p in parts]
            if any(v is None for v,_ in children):continue
            v=c[j]+max(v for v,_ in children)
            if best is None or v<best:
                best=v;tree={'probe':j,'branches':tuple((obs[j][p[0]],child) for p,(_,child) in zip(parts,children))}
        return best,tree
    return solve(tuple(range(n)),tuple(range(len(obs))))


def joint_snapshot_contrast(groups, left, right, context, cutoff, *, effective_at=None, forbidden_pairs=()):
    """Enumerate complete eligible record choices, not fieldwise mixtures.

    groups: entity -> finite list of complete records with id, entity, context,
    valid_from, valid_through (closed common time scale), available_at, value.
    context: explicit identical metric/unit/scope contract for all entities.
    cutoff: evidence-availability time; effective_at optional fixed event time.
    None/missing clocks or fields are rejected, not silently excluded. Known-late
    versions excluded. Explicit forbidden pairs of version IDs apply jointly.
    Context, completeness and actual source validity need separate review.
    """
    if not isinstance(groups,dict) or left==right or left not in groups or right not in groups or len(groups)<2:
        raise ValueError('Need distinct named entities in the same complete snapshot model')
    if not isinstance(context,dict) or not {'metric','unit','scope'}<=set(context):raise ValueError('Specify metric, unit and scope')
    for k,v in context.items():_symbol(k);_symbol(v)
    cut=rational(cutoff); et=None if effective_at is None else rational(effective_at)
    keys=tuple(groups); ids=set(); pools=[]
    for key in keys:
        _symbol(key); eligible=[]
        for r in _seq(groups[key],'revision options',empty=True):
            if not isinstance(r,dict) or not {'id','entity','context','valid_from','valid_through','available_at','value'}<=set(r):raise ValueError('Incomplete revision record')
            rid=_symbol(r['id'])
            if rid in ids or r['entity']!=key or r['context']!=context:raise ValueError('Duplicate version ID or entity/context mismatch')
            ids.add(rid)
            lo,hi,ready,value=(rational(r[f]) for f in ('valid_from','valid_through','available_at','value'))
            if lo>hi:raise ValueError('Invalid closed validity interval')
            if ready<=cut and (et is None or lo<=et<=hi):eligible.append((rid,lo,hi,value))
        pools.append(eligible)
    forbidden=set()
    for pair in _seq(forbidden_pairs,'forbidden pairs',empty=True):
        pair=_seq(pair,'pair')
        if len(pair)!=2 or pair[0]==pair[1] or any(_symbol(x) not in ids for x in pair):raise ValueError('Unknown or invalid forbidden version pair')
        forbidden.add(frozenset(pair))
    if any(not pool for pool in pools):
        return {'status':'NO_ELIGIBLE_RECORDS','count':0,'range':None,'witnesses':(),
                'missing_entities':tuple(k for k,pool in zip(keys,pools) if not pool)}
    if prod(map(len,pools))>MAX_SNAPSHOT_COMBINATIONS:raise ValueError('Outside finite snapshot helper scope')
    li,ri=keys.index(left),keys.index(right); rows=[]
    for choice in product(*pools):
        chosen=frozenset(r[0] for r in choice)
        lo,hi=max(r[1] for r in choice),min(r[2] for r in choice)
        if lo>hi or any(p<=chosen for p in forbidden):continue
        d=choice[li][3]-choice[ri][3]
        rows.append((tuple(r[0] for r in choice),(lo,hi),d))
    if not rows:return {'status':'INCONSISTENT_DECLARED_BASE','count':0,'range':None,'witnesses':()}
    ds=[r[2] for r in rows]
    status='NECESSARY_AGREEMENT' if all(d==0 for d in ds) else 'NECESSARY_DIFFERENCE' if all(d!=0 for d in ds) else 'UNRESOLVED'
    return {'status':status,'count':len(rows),'range':(min(ds),max(ds)),
            'signs':tuple(sorted({(d>0)-(d<0) for d in ds})),
            'witnesses':tuple(dict.fromkeys((min(rows,key=lambda r:r[2]),max(rows,key=lambda r:r[2]),next((r for r in rows if r[2]==0),min(rows,key=lambda r:r[2])))))}


def pooled_verification(costs_a,costs_b,threshold,pooled_total,*,cohort_id,horizon,cutoff):
    """Exact threshold decision of count in A for a fixed binary pending cohort.

    Every assignment with the exact independently reliable pooled count K is
    admitted. Positive per-record costs, exact reads, no grouped queries or
    other constraints. Cost of obtaining K excluded. Metadata asserts, not
    proves, reliability/independence, cohort identity and decision availability.
    """
    a=tuple(_cost(x,True) for x in _seq(costs_a,'A costs',empty=True));b=tuple(_cost(x,True) for x in _seq(costs_b,'B costs',empty=True))
    if not isinstance(pooled_total,dict) or not {'value','cohort_id','horizon','available_at','independently_reliable'}<=set(pooled_total):raise ValueError('Require reliable same-cohort exact total with timing')
    _symbol(cohort_id);_symbol(horizon);t=threshold
    if type(t) is not int:raise ValueError('Threshold must be integer')
    if pooled_total['cohort_id']!=cohort_id or pooled_total['horizon']!=horizon or pooled_total['independently_reliable'] is not True or rational(pooled_total['available_at'])>rational(cutoff):raise ValueError('Total is not admitted at this decision cutoff/cohort/horizon')
    K=_integer(pooled_total['value'],'pooled count');lo=max(0,K-len(b));hi=min(len(a),K)
    if lo>hi:return {'status':'INCONSISTENT_DECLARED_BASE','range':None,'cost':None,'verify':None}
    if t<=lo or t>hi:return {'status':'TRUE' if t<=lo else 'FALSE','range':(lo,hi),'cost':Fraction(0),'verify':()}
    ca,cb=sum(a,Fraction(0)),sum(b,Fraction(0));group='A' if ca<=cb else 'B'
    return {'status':'UNRESOLVED','range':(lo,hi),'cost':min(ca,cb),'verify':group,'full_cost':ca+cb}


def first_failure_review(costs, pass_marginals, precedence=(), *, stop_on_first_nonpass):
    """Exact best fixed legal serial order (<=8 checks), arbitrary dependence.

    All checks required if earlier checks pass; positive costs, exact pass
    marginals, ALL joint laws with those marginals admitted. No full-audit,
    retries, side effects or known extra distribution constraints. A nested
    common-uniform law attains prefix-min upper bound simultaneously.
    """
    if stop_on_first_nonpass is not True:raise ValueError('Not a full defect-discovery audit')
    c=tuple(_cost(x,True) for x in _seq(costs,'check costs',MAX_CHECKS));n=len(c)
    p=tuple(rational(x) for x in _seq(pass_marginals,'exact pass marginals'))
    if len(p)!=n or any(x<0 or x>1 for x in p):raise ValueError('Need exact probabilities for every check, not ordinal evidence scores')
    edges=[]
    for e in _seq(precedence,'precedence',empty=True):
        e=_seq(e,'edge')
        if len(e)!=2 or any(type(i) is not int or not 0<=i<n for i in e) or e[0]==e[1]:raise ValueError('Invalid precedence edge')
        edges.append(e)
    best=None;count=0
    for order in permutations(range(n)):
        pos={v:i for i,v in enumerate(order)}
        if any(pos[a]>=pos[b] for a,b in edges):continue
        reach=Fraction(1);v=Fraction(0)
        for j in order:v+=reach*c[j];reach=min(reach,p[j])
        count+=1
        if best is None or (v,order)<best:best=(v,order)
    if best is None:return {'cost':None,'order':None,'legal_orders':0}
    return {'cost':best[0],'order':best[1],'legal_orders':count}
