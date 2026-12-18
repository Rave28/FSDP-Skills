"""Joint count tests, including an independently enumerated small universe."""
import itertools
import unittest
from opportunity_math import overlap_bounds

class OverlapTests(unittest.TestCase):
    def test_three_need_marginals_do_not_identify_joint_demand(self):
        spec={'features':['a','b','c'],'total':4,'constraints':[], 'target':{'a':1,'b':1,'c':1}}
        for k in spec['features']:spec['constraints'].append({'pattern':{k:1},'min':2,'max':2})
        for a,b in itertools.combinations(spec['features'],2):spec['constraints'].append({'pattern':{a:1,b:1},'min':1,'max':1})
        r=overlap_bounds(spec)
        self.assertEqual((r['minimum'],r['maximum']),(0,1))
        profiles=list(itertools.product((0,1),repeat=3)); compatible=set()
        for rows in itertools.product(profiles,repeat=4):
            if all(sum(row[i] for row in rows)==2 for i in range(3)) and all(sum(row[i]*row[j] for row in rows)==1 for i,j in itertools.combinations(range(3),2)):
                compatible.add(tuple(rows.count(p) for p in profiles))
        self.assertEqual(r['compatible_tables'],len(compatible))
        self.assertEqual((r['minimum'],r['maximum']),(min(t[-1] for t in compatible),max(t[-1] for t in compatible)))
        for field,key in [('minimum','min_witness'),('maximum','max_witness')]:
            self.assertEqual(r[key].get('111',0),r[field])
            self.assertEqual(sum(r[key].values()),4)

    def test_inconsistent_marginals(self):
        m={'features':['a'],'total':3,'constraints':[{'pattern':{'a':1},'min':3,'max':3},{'pattern':{'a':0},'min':1,'max':2}],'target':{'a':1}}
        self.assertEqual(overlap_bounds(m)['status'],'INFEASIBLE_DECLARED_COUNTS')

    def test_interval_and_zero_pattern(self):
        m={'features':['a','b'],'total':5,'constraints':[{'pattern':{'a':1},'min':2,'max':3},{'pattern':{'b':1},'min':4,'max':4}],'target':{'a':0,'b':1}}
        r=overlap_bounds(m);self.assertEqual((r['minimum'],r['maximum']),(1,3))

    def test_limit_not_false_bound(self):
        m={'features':['a','b'],'total':5,'constraints':[],'target':{'a':1}}
        r=overlap_bounds(m,max_nodes=1);self.assertEqual(r['status'],'LIMIT_EXCEEDED');self.assertIsNone(r['minimum'])

    def test_empty_total_is_explicit_zero_not_unknown(self):
        m={'features':['a'],'total':0,'constraints':[],'target':{'a':1}}
        self.assertEqual(overlap_bounds(m)['compatible_tables'],1)
        m['total']=None
        with self.assertRaises(ValueError):overlap_bounds(m)

    def test_reject_unknown_feature_and_bool(self):
        m={'features':['a'],'total':3,'constraints':[],'target':{'b':1}}
        with self.assertRaises(ValueError):overlap_bounds(m)
        m['target']={'a':True}
        with self.assertRaises(ValueError):overlap_bounds(m)

if __name__=='__main__':unittest.main()
