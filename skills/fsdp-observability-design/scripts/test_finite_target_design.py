import itertools
import unittest
from finite_target_design import analyze

def xor_case():
    ids=['00','01','10','11']
    return {'models':[{'id':s,'target':int(s[0])^int(s[1])} for s in ids],
            'measurements':{name:{s:int(s[j]) for s in ids} for j,name in enumerate(['A','B'])}}

class FiniteTargetDesignTests(unittest.TestCase):
    def test_target_identified_without_state(self):
        r=analyze({'models':[{'id':'a','target':'positive'},{'id':'b','target':'positive'}]})
        self.assertEqual(r['status'],'TARGET_IDENTIFIED')
        self.assertEqual(len(r['feasible_models']),2)
        self.assertEqual(r['design']['minimum_count'],0)

    def test_joint_gain_with_zero_single_gain(self):
        p=xor_case();r=analyze(p)
        self.assertEqual(r['design']['minimum_count'],2)
        for name in ['A','B']:
            for outcome in [0,1]:
                r=analyze(dict(p,observations={name:outcome}))
                self.assertEqual(r['status'],'TARGET_AMBIGUOUS')
                self.assertEqual(r['design']['minimum_count'],1)
        for a,b in itertools.product([0,1],repeat=2):
            r=analyze(dict(p,observations={'A':a,'B':b}))
            self.assertEqual(r['target'],a^b)

    def test_direct_target_beats_two_components(self):
        p=xor_case();p['measurements']['target']={m['id']:m['target'] for m in p['models']}
        r=analyze(p)
        self.assertEqual(r['design']['measurements'],['target'])
        self.assertEqual(r['design']['minimum_count'],1)

    def test_offered_measurements_cannot_split_targets(self):
        p=xor_case();del p['measurements']['B']
        r=analyze(p)
        self.assertEqual(r['design']['status'],'IMPOSSIBLE_WITH_OFFERED_MEASUREMENTS')
        a,b=r['design']['indistinguishable_witness']
        self.assertEqual(p['measurements']['A'][a],p['measurements']['A'][b])

    def test_inconsistent_data_not_identified(self):
        p=xor_case();p['observations']={'A':2}
        r=analyze(p)
        self.assertEqual(r['status'],'INCONSISTENT_DATA')
        self.assertNotIn('target',r)
        self.assertEqual(r['target_values'],[])

    def test_search_limit_not_impossibility(self):
        p=xor_case();p['measurements']={str(j):{m['id']:m['target'] for m in p['models']} for j in range(17)}
        self.assertEqual(analyze(p)['design']['status'],'SEARCH_LIMIT')

    def test_typed_labels_do_not_collapse(self):
        r=analyze({'models':[{'id':'a','target':1},{'id':'b','target':True}]})
        self.assertEqual(r['status'],'TARGET_AMBIGUOUS')

    def test_invalid_inputs(self):
        bad=[{}, {'models':[]}, {'models':[{'id':'a','target':0.1}]},
             {'models':[{'id':'a','target':0},{'id':'a','target':1}]},
             dict(xor_case(),observations={'unknown':0}),
             dict(xor_case(),measurements={'bad':{'00':0}}),
             dict(xor_case(),unexpected='field')]
        for p in bad:
            with self.subTest(payload=p),self.assertRaises(ValueError):analyze(p)

    def test_minimum_against_independent_partition_enumeration(self):
        ids=['a','b','c'];binary=list(itertools.product([0,1],repeat=3))
        # Independent oracle groups models by complete selected observation tuples,
        # rather than constructing the implementation's target-pair cover.
        for targets in binary:
            for col0 in binary:
                for col1 in binary:
                    p={'models':[{'id':s,'target':targets[i]} for i,s in enumerate(ids)],
                       'measurements':{str(j):dict(zip(ids,col)) for j,col in enumerate([col0,col1])}}
                    optimum=None
                    for size in range(3):
                        for cols in itertools.combinations(range(2),size):
                            groups={}
                            for i,s in enumerate(ids):
                                observation=tuple([col0,col1][j][i] for j in cols)
                                groups.setdefault(observation,set()).add(targets[i])
                            if all(len(v)==1 for v in groups.values()):
                                optimum=size;break
                        if optimum is not None:break
                    r=analyze(p)
                    if optimum is None:
                        self.assertEqual(r['design']['status'],'IMPOSSIBLE_WITH_OFFERED_MEASUREMENTS')
                    else:self.assertEqual(r['design']['minimum_count'],optimum)

if __name__=='__main__':unittest.main()
