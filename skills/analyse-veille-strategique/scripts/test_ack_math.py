"""New finite contract/regression tests; no behavioral model arms or field data."""
import unittest
from itertools import product, combinations, permutations
from collections import defaultdict
from fractions import Fraction as F
from functools import lru_cache
from ack_math import (minimal_obstructions, certify_acquisition, least_cost_acquisition,
                      certify_retention, hybrid_policy, joint_snapshot_contrast,
                      pooled_verification, first_failure_review)

ACTIONS = [['A','B'],['B','C'],['A','C']]
OBS = [[1,0,0],[0,1,0],[0,0,1]]
DOM = ['d0','d1','d2']


def subsets(xs):
    return [s for k in range(len(xs)+1) for s in combinations(xs,k)]


def direct(accepted, obs, domains, chosen, r, tags=None):
    """Independent surviving-cell enumeration, without obstruction criterion."""
    for loss in subsets(tuple(dict.fromkeys(domains[j] for j in chosen))):
        if len(loss)>r:continue
        cells=defaultdict(list)
        for w,actions in enumerate(accepted):
            key=(0 if tags is None else tags[w],)+tuple(obs[j][w] for j in chosen if domains[j] not in loss)
            cells[key].append(set(actions))
        if any(not set.intersection(*cell) for cell in cells.values()):return False
    return True


class AcquisitionTests(unittest.TestCase):
    def test_pairwise_triple(self):
        self.assertTrue(all(set(ACTIONS[i])&set(ACTIONS[j]) for i,j in combinations(range(3),2)))
        self.assertEqual(minimal_obstructions(ACTIONS),((0,1,2),))
        self.assertFalse(certify_acquisition(ACTIONS,OBS,DOM,[])['valid'])
    def test_bad_singleton(self):
        x=least_cost_acquisition([[],['A'],['B']],OBS,DOM,[1,1,1])
        self.assertIsNone(x['cost']);self.assertTrue(x['certificate']['witness']['singleton_impossible'])
    def test_two_probes_suffice_under_one_erasure(self):
        x=least_cost_acquisition(ACTIONS,OBS,DOM,[1,1,1],1)
        self.assertEqual(x['cost'],2);self.assertTrue(x['certificate']['valid'])
        self.assertEqual(x['chosen'],(0,1))
    def test_identity_requires_three(self):
        self.assertEqual(least_cost_acquisition([['A'],['B'],['C']],OBS,DOM,[1,1,1],1)['cost'],3)
    def test_shared_domain(self):
        x=certify_acquisition(ACTIONS,OBS,['s','s','t'],[0,1],1)
        self.assertFalse(x['valid']); self.assertEqual(x['witness']['lost_domains'],('s',))
        self.assertEqual(set(x['witness']['worlds']),{0,1,2})
    def test_cost_weight_not_slot_count(self):
        x=least_cost_acquisition(ACTIONS,OBS,DOM,[100,1,'1/2'],1)
        self.assertEqual((x['cost'],x['chosen']),(F(3,2),(1,2)))
    def test_empty_worlds(self):
        with self.assertRaises(ValueError):minimal_obstructions([])
    def test_no_extra_search_for_common_action(self):
        self.assertEqual(least_cost_acquisition([['H'],['H']],[[1,0]],['q'],[10],1)['chosen'],())
    def test_reject_unknown_domains(self):
        for d in [[],['a',None,'c']]:
            with self.assertRaises(ValueError):certify_acquisition(ACTIONS,OBS,d,[0])
    def test_corruption_not_erasure(self):
        with self.assertRaises(ValueError):certify_acquisition(ACTIONS,OBS,DOM,[0,1],1,corruption_budget=1)
    def test_bad_input(self):
        for chosen in [[0,0],[3],[True],[-1]]:
            with self.assertRaises(ValueError):certify_acquisition(ACTIONS,OBS,DOM,chosen)
        with self.assertRaises(ValueError):certify_acquisition(ACTIONS,[[1,2]],['a'],[0])
        with self.assertRaises(ValueError):least_cost_acquisition(ACTIONS,OBS,DOM,[1,-1,1])
        with self.assertRaises(ValueError):certify_acquisition(ACTIONS,OBS,DOM,[0],-1)
    def test_direct_oracle_exhaustive(self):
        # All 512 action assignments, 8 menus, 3 budgets, 3 domain partitions.
        # Independent direct cell oracle, including empty singleton action sets.
        allowed=subsets(('A','B','C'));count=0
        for actions in product(allowed,repeat=3):
            for domains in (DOM,['x','x','y'],['x','x','x']):
                for chosen in subsets(range(3)):
                    for r in range(3):
                        actual=certify_acquisition(actions,OBS,domains,chosen,r)
                        self.assertEqual(actual['valid'],direct(actions,OBS,domains,chosen,r))
                        if not actual['valid']:
                            w=actual['witness'];self.assertLessEqual(len(w['lost_domains']),r)
                            self.assertFalse(set.intersection(*(set(actions[i]) for i in w['worlds'])))
                        count+=1
        self.assertEqual(count,36864)
    def test_condition_on_actual_tags(self):
        self.assertEqual(minimal_obstructions(ACTIONS,[0,0,1]),())
        self.assertTrue(certify_acquisition(ACTIONS,OBS,DOM,[],tags=[0,0,1])['valid'])


class RetentionTests(unittest.TestCase):
    def setUp(self):
        self.worlds=tuple(product((0,1),repeat=2)); self.obs=tuple(tuple(w[j] for w in self.worlds) for j in range(2));self.tags=[(x+y)%2 for x,y in self.worlds]
        self.req=[{'accepted':[[w[j]] for w in self.worlds],'chosen':[0,1]} for j in range(2)]
    def call(self,**kw):
        arg=dict(encoder_information=list(range(4)),tags=self.tags,tag_budget=2,requests=self.req,observations=self.obs,domains=['a','b'],erasures=1,storage_allowed=True)
        arg.update(kw);return certify_retention(**arg)
    def test_parity(self):self.assertTrue(self.call()['valid'])
    def test_missing_later_access(self):
        self.assertFalse(self.call(requests=[dict(q,chosen=[0]) for q in self.req])['valid'])
    def test_shared_outage(self):self.assertFalse(self.call(domains=['a','a'])['valid'])
    def test_only_summary(self):self.assertFalse(self.call(requests=[dict(q,chosen=[]) for q in self.req])['valid'])
    def test_only_queries(self):self.assertFalse(self.call(tags=[0]*4)['valid'])
    def test_unknown_or_illegal_storage(self):
        for flag in (None,False,1):
            with self.assertRaises(ValueError):self.call(storage_allowed=flag)
    def test_hidden_encoder_bit(self):
        with self.assertRaises(ValueError):self.call(encoder_information=[0,0,1,1])
    def test_budget(self):
        with self.assertRaises(ValueError):self.call(tag_budget=1)
    def test_undeclared_future_question(self):
        new={'accepted':[[i] for i in range(4)],'chosen':[]}
        self.assertFalse(self.call(requests=self.req+[new])['valid'])
    def test_direct_all_binary_tags(self):
        for tag in product((0,1),repeat=4):
            self.assertEqual(self.call(tags=tag)['valid'],all(direct(q['accepted'],self.obs,['a','b'],[0,1],1,tag) for q in self.req))
        self.assertEqual(sum(self.call(tags=tag)['valid'] for tag in product((0,1),repeat=4)),2)


class HybridTests(unittest.TestCase):
    def test_hybrid_vs_pure(self):
        losses=[[0,None,None],[None,0,None],[None,None,0],[None,4,4],[8,8,8]]
        obs=[[0,1,1],[0,0,1]];cost=[1,10]
        val,tree=hybrid_policy(losses,obs,cost)
        self.assertEqual(val,5);self.assertEqual(hybrid_policy(losses[:3],obs,cost)[0],11)
        self.assertEqual(hybrid_policy(losses,[],[])[0],8)
        def replay(w,t):
            if 'act' in t:return losses[t['act']][w]
            j=t['probe'];return cost[j]+replay(w,dict(t['branches'])[obs[j][w]])
        self.assertEqual([replay(w,tree) for w in range(3)],[1,5,5])
    def test_infeasible(self):self.assertEqual(hybrid_policy([[0,None]],[[0,1]],[1]),(None,None))
    def test_no_improvement(self):self.assertEqual(hybrid_policy([[1,1]],[[0,1]],[0]),(1,{'act':0}))
    def test_unknown_not_free(self):
        with self.assertRaises(ValueError):hybrid_policy([[0,1]],[[0,1]],[None])
    def test_negative_cost(self):
        with self.assertRaises(ValueError):hybrid_policy([[0,1]],[[0,1]],[-1])
    def test_small_direct_policy_oracle(self):
        # Enumerate every policy, without the optimization recurrence or pruning.
        # Two worlds, two queries, two actions. Query costs in {0,1}.
        n=2;obs=[[0,1],[1,1]];count=0
        def all_policies(rows,cell,remaining,costs):
            for row in rows:
                if all(row[w] is not None for w in cell):yield max(row[w] for w in cell)
            for j in remaining:
                parts=[tuple(w for w in cell if obs[j][w]==v) for v in sorted(set(obs[j][w] for w in cell))]
                for choices in product(*(tuple(all_policies(rows,p,tuple(k for k in remaining if k!=j),costs)) for p in parts)):
                    yield costs[j]+max(choices)
        for vals in product((None,0,2),repeat=4):
            rows=[vals[:2],vals[2:]]
            for costs in product((0,1),repeat=2):
                allv=list(all_policies(rows,tuple(range(n)),(0,1),costs));expected=min(allv) if allv else None
                self.assertEqual(hybrid_policy(rows,obs,costs)[0],expected);count+=1
        self.assertEqual(count,324)


class SnapshotTests(unittest.TestCase):
    def setUp(self):
        self.ctx={'metric':'price','unit':'DA','scope':'same offer terms'}
        self.g={ 'A':[self.row('a0','A',100,0,1,0),self.row('a1','A',120,2,3,2)],
                 'B':[self.row('b0','B',110,0,1,0),self.row('b1','B',100,2,3,2)] }
    def row(self,id,entity,value,lo,hi,ready):
        return dict(id=id,entity=entity,context=self.ctx.copy(),value=value,valid_from=lo,valid_through=hi,available_at=ready)
    def call(self,**kw):
        args=dict(groups=self.g,left='A',right='B',context=self.ctx,cutoff=3);args.update(kw);return joint_snapshot_contrast(**args)
    def test_mixed_snapshots(self):
        r=self.call();self.assertEqual((r['status'],r['count'],r['range'],r['signs']),('NECESSARY_DIFFERENCE',2,(-10,20),(-1,1)))
    def test_cutoff_and_effective_time(self):
        self.assertEqual(self.call(cutoff=1)['range'],(-10,-10));self.assertEqual(self.call(effective_at=2)['range'],(20,20))
        self.assertEqual(self.call(cutoff=1,effective_at=2)['status'],'NO_ELIGIBLE_RECORDS')
    def test_absent_eligible_record_not_contradiction(self):
        self.g['C']=[]
        r=self.call();self.assertEqual(r['status'],'NO_ELIGIBLE_RECORDS');self.assertEqual(r['missing_entities'],('C',))
    def test_agreement_and_unresolved(self):
        self.g['B'][0]['value']=100;self.assertEqual(self.call()['status'],'UNRESOLVED')
        self.g['B'][1]['value']=120;self.assertEqual(self.call()['status'],'NECESSARY_AGREEMENT')
    def test_wrong_context(self):
        self.g['B'][0]['context']['unit']='EUR'
        with self.assertRaises(ValueError):self.call()
    def test_unknown_date(self):
        self.g['B'][0]['available_at']=None
        with self.assertRaises(ValueError):self.call()
    def test_inconsistent_base(self):
        self.assertEqual(self.call(forbidden_pairs=[('a0','b0'),('a1','b1')])['count'],0)
    def test_third_group_changes_projection(self):
        self.g['C']=[self.row('c0','C',0,2,3,0)]
        self.assertEqual(self.call()['range'],(20,20))
    def test_duplicate_id(self):
        self.g['B'][0]['id']='a0'
        with self.assertRaises(ValueError):self.call()


class PooledTests(unittest.TestCase):
    def call(self,**kw):
        args=dict(costs_a=[2]*5,costs_b=[1]*3,threshold=4,pooled_total=dict(value=5,cohort_id='C',horizon='H',available_at=3,independently_reliable=True),cohort_id='C',horizon='H',cutoff=3);args.update(kw);return pooled_verification(**args)
    def test_pooled(self):
        r=self.call();self.assertEqual((r['range'],r['cost'],r['verify'],r['full_cost']),((2,5),3,'B',13))
    def test_decided(self):
        self.assertEqual(self.call(threshold=2)['status'],'TRUE');self.assertEqual(self.call(threshold=6)['status'],'FALSE');self.assertEqual(self.call(threshold=6)['cost'],0)
    def test_missing_late_wrong_cohort(self):
        for x in (None,{},dict(value=5,cohort_id='other',horizon='H',available_at=3,independently_reliable=True),dict(value=5,cohort_id='C',horizon='H',available_at=4,independently_reliable=True),dict(value=5,cohort_id='C',horizon='other',available_at=3,independently_reliable=True),dict(value=5,cohort_id='C',horizon='H',available_at=3,independently_reliable=False)):
            with self.assertRaises(ValueError):self.call(pooled_total=x)
    def test_inconsistent_total(self):
        self.assertEqual(self.call(pooled_total=dict(value=9,cohort_id='C',horizon='H',available_at=3,independently_reliable=True))['status'],'INCONSISTENT_DECLARED_BASE')
    def test_cheapest_not_smallest(self):
        r=self.call(costs_a=[1]*6,costs_b=[2]*4,threshold=3);self.assertEqual((r['cost'],r['verify']),(6,'A'))
    def test_zero_cost_rejected(self):
        with self.assertRaises(ValueError):self.call(costs_b=[0]*3)
    def test_adaptive_direct_oracle(self):
        # Fresh small family, direct decision-tree oracle on all binary worlds.
        count=0
        for a,b in product(range(1,4),repeat=2):
            for K in range(a+b+1):
                worlds=tuple(w for w in product((0,1),repeat=a+b) if sum(w)==K)
                for t in range(a+2):
                    for ca,cb in [(1,2),(3,1)]:
                        costs=(ca,)*a+(cb,)*b
                        @lru_cache(None)
                        def solve(cell):
                            if len({sum(worlds[i][:a])>=t for i in cell})==1:return 0
                            opts=[]
                            for j,c in enumerate(costs):
                                kids=[tuple(i for i in cell if worlds[i][j]==v) for v in (0,1)]
                                if all(kids):opts.append(c+max(map(solve,kids)))
                            return min(opts)
                        r=self.call(costs_a=[ca]*a,costs_b=[cb]*b,threshold=t,pooled_total=dict(value=K,cohort_id='C',horizon='H',available_at=0,independently_reliable=True))
                        self.assertEqual(r['cost'],solve(tuple(range(len(worlds)))));count+=1
        self.assertEqual(count,372)


class ReviewTests(unittest.TestCase):
    def test_minimax_order(self):
        r=first_failure_review(['7/2',1,1],['1/4','3/4',1],stop_on_first_nonpass=True)
        self.assertEqual((r['cost'],r['order'],r['legal_orders']),(F(31,8),(1,0,2),6))
    def test_precedence(self):
        r=first_failure_review(['7/2',1,1],['1/4','3/4',1],[(0,1)],stop_on_first_nonpass=True)
        self.assertEqual((r['cost'],r['legal_orders']),(4,3))
    def test_cycle(self):self.assertEqual(first_failure_review([1,1],[1,1],[(0,1),(1,0)],stop_on_first_nonpass=True)['legal_orders'],0)
    def test_full_audit(self):
        with self.assertRaises(ValueError):first_failure_review([1],[1],stop_on_first_nonpass=False)
    def test_invalid_probabilities(self):
        for p in (None,5,0.4,True):
            with self.assertRaises(ValueError):first_failure_review([1],[p],stop_on_first_nonpass=True)
    def test_exact_nested_law_oracle(self):
        count=0
        for p in product((F(0),F(1,3),F(2,3),F(1)),repeat=3):
            for c in product((1,3),repeat=3):
                cuts=sorted({F(0),F(1),*p});rows=[]
                for order in permutations(range(3)):
                    total=F(0)
                    for lo,hi in zip(cuts,cuts[1:]):
                        u=(lo+hi)/2;path=0
                        for i in order:
                            path+=c[i]
                            if u>p[i]:break
                        total+=(hi-lo)*path
                    rows.append((total,order))
                r=first_failure_review(c,p,stop_on_first_nonpass=True)
                self.assertEqual((r['cost'],r['order']),min(rows));count+=1
        self.assertEqual(count,512)


if __name__=='__main__':unittest.main()
