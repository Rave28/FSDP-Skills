"""Exact fixed-probe design with adversarial corruption of whole readout domains."""
import itertools
import json
import sys


def analyze(d):
    probes = d['probes']; worlds = d['worlds']; e = d['error_domains']; budget = d['budget']
    if type(e) is not int or e < 0 or type(budget) is not int or budget < 0:
        raise ValueError('nonnegative integer error_domains and budget required')
    if not 0 <= len(probes) <= 16 or not 1 <= len(worlds) <= 64:
        raise ValueError('bounded design: at most 16 probes and 1..64 worlds')
    ids = [p['id'] for p in probes]
    if any(not isinstance(x,str) or not x for x in ids) or len(set(ids)) != len(ids):
        raise ValueError('unique probe identifiers required')
    for p in probes:
        if not isinstance(p['domain'],str) or not p['domain'] or type(p['effort']) is not int or p['effort'] <= 0:
            raise ValueError('nonempty domain and positive integer effort required')
    wids = [w['id'] for w in worlds]
    if any(not isinstance(x,str) or not x for x in wids) or len(set(wids)) != len(wids):
        raise ValueError('unique world identifiers required')
    for w in worlds:
        if not isinstance(w['target'],str) or not w['target'] or set(w['readings']) != set(ids) or any(not isinstance(x,str) for x in w['readings'].values()):
            raise ValueError('each world must give a target and complete categorical probe readings')
    domains = sorted({p['domain'] for p in probes})
    group_masks = []
    for a,b in itertools.combinations(worlds,2):
        if a['target'] == b['target']: continue
        masks = tuple(sum(1<<i for i,p in enumerate(probes) if p['domain']==g and a['readings'][p['id']]!=b['readings'][p['id']]) for g in domains)
        group_masks.append((a,b,masks))
    def separation(mask):
        return min((sum(bool(x&mask) for x in ms) for _,_,ms in group_masks),default=None)
    def collision(mask):
        for a,b,ms in group_masks:
            differing = [g for g,m in zip(domains,ms) if m&mask]
            if len(differing) <= 2*e:
                # Choose all selected coordinates in a corrupted domain together.
                use_b = set(differing[:e]); use_a = set(differing[e:])
                t = {p['id']:(b if p['domain'] in use_b else a)['readings'][p['id']] for i,p in enumerate(probes) if mask&(1<<i)}
                return {'left':a['id'],'right':b['id'],'transcript':t,'left_corrupted_domains':sorted(use_b),'right_corrupted_domains':sorted(use_a)}
        return None
    best = None; widest = None; checked = 0
    for mask in range(1<<len(probes)):
        effort = sum(p['effort'] for i,p in enumerate(probes) if mask&(1<<i))
        if effort>budget: continue
        checked += 1
        distance = separation(mask)
        sel = [p['id'] for i,p in enumerate(probes) if mask&(1<<i)]
        if distance is None or distance >= 2*e+1:
            key = (effort,len(sel),tuple(sel))
            if best is None or key<best[0]: best=(key,mask,distance)
        elif widest is None or (distance,-effort)>widest[:2]:
            widest=(distance,-effort,mask)
    common={'checked_budget_feasible_subsets':checked,'required_domain_distance':2*e+1}
    if best is not None:
        key,mask,dist=best
        return dict(common,status='OPTIMAL_IN_MODEL',selected=list(key[2]),effort=key[0],minimum_domain_distance=dist)
    mask=widest[2]
    return dict(common,status='NO_FEASIBLE_DESIGN',best_achievable_minimum_distance=widest[0],best_achievable_selection=[p['id'] for i,p in enumerate(probes) if mask&(1<<i)],collision=collision(mask),full_menu_collision=collision((1<<len(probes))-1))

def unique_object(pairs):
    result={}
    for k,v in pairs:
        if k in result:raise ValueError('duplicate JSON key: '+k)
        result[k]=v
    return result


def invalid_constant(value):
    raise ValueError('nonfinite JSON constant: '+value)


def read_model(path):
    with open(path,'rb') as f:data=f.read(4_000_001)
    if len(data)>4_000_000:raise ValueError('input exceeds 4 MB bound')
    return json.loads(data,object_pairs_hook=unique_object,parse_constant=invalid_constant)


if __name__=='__main__':
    try:
        result=analyze(read_model(sys.argv[1]))
        print(json.dumps(result,indent=2,sort_keys=True))
    except (ValueError,KeyError,TypeError,IndexError) as ex:
        print(f'Invalid input: {ex}',file=sys.stderr);sys.exit(2)
