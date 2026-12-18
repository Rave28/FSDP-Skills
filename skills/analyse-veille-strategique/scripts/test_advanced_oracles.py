"""Independent, small, newly authored arithmetic oracles; exposed development tests."""
import itertools
import random
import unittest
from dynamic_policy import solve, best_fixed, replay
from offer_architecture import solve_offers, replay_offers
from test_offer_architecture import architecture

class AdvancedOracles(unittest.TestCase):
    def test_dynamic_transitions_against_explicit_history_tree_enumeration(self):
        # No memoization, no belief-state quotient, no imported solver internals.
        # The explicit latent-history lists may retain duplicate successors.
        rng=random.Random(20261212);checked=0
        for _ in range(72):
            ids=['s0','s1','s2']; ops=['q0','q1'];ts=['a','b','fallback']
            resources=lambda: {'cost':rng.randrange(5),'time':rng.randrange(1,3),'load':rng.randrange(2)}
            m={'states':{},'initial':['s0','s1'],'operations':{a:resources() for a in ops},
               'terminals':{a:resources() for a in ts},'deadline':rng.randrange(1,6),'capacity':rng.randrange(4)}
            for s in ids:
                row={'terminal':[a for a in ts if rng.randrange(2)],'observe':{}}
                for a in ops:
                    if rng.randrange(4):
                        edges={(rng.choice(['0','1','missing']),rng.choice(ids)) for j in range(rng.randrange(1,4))}
                        row['observe'][a]=[list(e) for e in sorted(edges)]
                m['states'][s]=row
            def oracle(histories,t,l,remaining,fixed=False):
                values=[]
                for a in ts:
                    r=m['terminals'][a]
                    if r['time']<=t and r['load']<=l and all(a in m['states'][h[-1]]['terminal'] for h in histories):values.append(r['cost'])
                for a in (remaining[:1] if fixed else remaining):
                    r=m['operations'][a]
                    if r['time']>t or r['load']>l or any(a not in m['states'][h[-1]]['observe'] for h in histories):continue
                    child={}
                    for h in histories:
                        for y,z in m['states'][h[-1]]['observe'][a]:child.setdefault(y,[]).append(h+(z,))
                    xs=[oracle(h,t-r['time'],l-r['load'],[b for b in remaining if b!=a],fixed) for h in child.values()]
                    if all(x is not None for x in xs):values.append(r['cost']+max(xs))
                return min(values) if values else None
            histories=[(s,) for s in m['initial']]
            expected=oracle(histories,m['deadline'],m['capacity'],ops)
            r=solve(m);self.assertEqual(r['cost'],expected)
            if expected is not None:self.assertEqual(replay(m,r['policy'])['worst_cost'],expected)
            fixed=[oracle(histories,m['deadline'],m['capacity'],list(o),True) for o in itertools.permutations(ops)]
            self.assertEqual(best_fixed(m)['cost'],min((x for x in fixed if x is not None),default=None));checked+=1
        self.assertEqual(checked,72)

    def test_staged_offers_against_direct_cartesian_policy_oracle(self):
        checked=0
        for overload,cap,cost,ambiguous in itertools.product((False,True),range(1,6),range(3),(False,True)):
            m=architecture(overload);m['budget']={'cost':cap,'load':4};m['interim_resource']['cost']=cost
            if ambiguous:
                for w in m['worlds']:w['observations']['1,1']=['common']
            else:
                for i,w in enumerate(m['worlds']):w['observations']['1,1']=[str(i)]
            prefix=[1,1]; labels=sorted({y for w in m['worlds'] for y in w['observations']['1,1']})
            offered=[list(a) for a in itertools.product((1,3),repeat=2)]
            vals=[]
            for choices in itertools.product(offered,repeat=len(labels)):
                table=dict(zip(labels,choices));valid=True;costs=[]
                for w in m['worlds']:
                    for y in w['observations']['1,1']:
                        a=table[y];c=sum(x.bit_count() for x in a)+cost
                        if c>cap or sum(x.bit_count() for x in a)>4 or any(a[i] not in w['qualified'][i] for i in range(2)):valid=False
                        costs.append(c)
                if valid:vals.append(max(costs))
            r=solve_offers(m,'staged');expect=min(vals,default=None);self.assertEqual(r['cost'],expect)
            if expect is not None:self.assertEqual(replay_offers(m,'staged',r['policy'])['worst_cost'],expect)
            checked+=1
        self.assertEqual(checked,60)

if __name__=='__main__':unittest.main()
