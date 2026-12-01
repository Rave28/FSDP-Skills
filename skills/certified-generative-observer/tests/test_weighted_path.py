import copy
import sys
import unittest
from fractions import Fraction as F
from itertools import product
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'scripts'))
from weighted_path import analyze


def signed():
    return {'initial':[1], 'features':['one','payoff'], 'terminal':[[1,0],[1,1]],
            'stages':[[{'a':{'p':['1/2','1/2'],'m':[1,-1]}}],
                      [{'a':{'p':[1],'m':[1]}},{'a':{'p':[1],'m':[1]}}],
                      [{'zero':{'p':[1,0],'m':[1,1]},'one':{'p':[0,1],'m':[1,1]}}]],
            'queries':{'payoff':[0,1],'mass':[1,0]}}


def zero_case():
    return {'initial':[1], 'features':['one','x','y','xy'],
            'terminal':[[1,0,0,0],[1,1,0,0],[1,0,1,0],[1,1,1,1]],
            'stages':[[{'go':{'p':['1/2','1/2'],'m':[2,0]}}],
                      [{'x':{'p':[0,1,0,0],'m':[1]*4},'y':{'p':[0,0,1,0],'m':[1]*4},'mix':{'p':['1/2',0,0,'1/2'],'m':[1]*4}},
                       {'zero':{'p':[1,0,0,0],'m':[1]*4},'both':{'p':[0,0,0,1],'m':[1]*4}}]],
            'queries':{'sum':[0,1,1,0],'x':[0,1,0,0],'xy':[0,0,0,1],'mass':[1,0,0,0]}}


def all_vectors(d):
    # Independently enumerate every contingent continuation by Cartesian product
    # of successor-history choices, not by state aggregation or signed DP.
    def rec(t,s):
        if t==len(d['stages']):return {tuple(map(F,d['terminal'][s]))}
        ans=set()
        for row in d['stages'][t][s].values():
            successors=[(F(p)*F(m),rec(t+1,j)) for j,(p,m) in enumerate(zip(row['p'],row['m'])) if F(p)]
            for vals in product(*(v for _,v in successors)):
                ans.add(tuple(sum(k*v[i] for (k,_),v in zip(successors,vals)) for i in range(len(d['features']))))
        return ans
    init=[(F(p),rec(0,s)) for s,p in enumerate(d['initial']) if F(p)]
    return {tuple(sum(p*v[i] for (p,_),v in zip(init,vals)) for i in range(len(d['features']))) for vals in product(*(v for _,v in init))}


def replay(d, policy, w):
    def rec(t,s,l):
        if not l:return F(0)
        if t==len(d['stages']):return l*sum(F(a)*F(b) for a,b in zip(d['terminal'][s],w))
        row=d['stages'][t][s][policy[t][s]['+' if l>0 else '-']]
        return sum(F(p)*rec(t+1,j,l*F(m)) for j,(p,m) in enumerate(zip(row['p'],row['m'])) if F(p))
    return sum(F(p)*rec(0,s,F(1)) for s,p in enumerate(d['initial']) if F(p))


class WeightedPathTests(unittest.TestCase):
    def verify_oracle(self,d):
        r=analyze(d);vs=all_vectors(d);n=len(d['features'])
        ref=tuple(map(F,r['reference_mean']));self.assertIn(ref,vs)
        # Exact exhaustive coefficient probes, including every reported basis row.
        for w in list(product((-1,0,1),repeat=n))+[tuple(map(F,w)) for w in r['invariant_basis']]:
            val={sum(a*b for a,b in zip(v,w)) for v in vs}
            fixed=all(sum(F(a)*b for a,b in zip(c['row'],w))==0 for c in r['constraints'])
            self.assertEqual(fixed,len(val)==1)
        for k,w in d['queries'].items():
            vals=[sum(a*F(b) for a,b in zip(v,w)) for v in vs];q=r['queries'][k]
            self.assertEqual(tuple(map(F,q['range'])),(min(vals),max(vals)))
            for label,v in [('minimum_policy',min(vals)),('maximum_policy',max(vals))]:
                self.assertEqual(replay(d,q[label],w),v)
        return r

    def test_zero_support_and_two_consequences(self):
        d=zero_case();r=self.verify_oracle(d)
        self.assertEqual(r['reachable'][1],[0]);self.assertEqual(r['invariant_rank'],2)
        self.assertEqual(r['queries']['sum']['range'],['1','1'])
        self.assertEqual(r['queries']['x']['range'],['0','1'])
        self.assertEqual(r['queries']['xy']['range'],['0','1/2'])
        self.assertEqual(r['queries']['mass']['range'],['1','1'])
    def test_positive_weight_restores_constraint(self):
        d=zero_case();d['stages'][0][0]['go']['m'][1]='1/10';r=self.verify_oracle(d)
        self.assertEqual(r['reachable'][1],[0,1]);self.assertEqual(r['queries']['sum']['range'],['1','11/10'])
    def test_signed_cancellation_and_history(self):
        d=signed();r=self.verify_oracle(d);self.assertEqual(r['reachable'][2],[0]);self.assertEqual(r['queries']['payoff']['range'],['-1/2','1/2'])
        self.assertEqual(r['queries']['mass']['range'],['0','0'])
        # Same action after merge makes signed prefix contributions cancel.
        for a in ('zero','one'):
            self.assertEqual(replay(d,[[{'+':'a','-':'a'}],[{'+':'a','-':'a'}]*2,[{'+':a,'-':a}]],[0,1]),0)
    def test_all_weight_zero(self):
        d=signed();d['stages'][0][0]['a']['m']=[0,0];r=self.verify_oracle(d)
        self.assertEqual(r['invariant_rank'],2);self.assertEqual(r['queries']['payoff']['range'],['0','0'])
    def test_unweighted_reduction(self):
        from policy_moments import analyze as ordinary
        d=zero_case();u=copy.deepcopy(d)
        for stage in d['stages']:
            for menu in stage:
                for row in menu.values():row['m']=[1]*len(row['m'])
        u['stages']=[ [{a:r['p'] for a,r in menu.items()} for menu in st] for st in d['stages'] ]
        r=self.verify_oracle(d);o=ordinary(u)
        self.assertEqual(r['invariant_rank'],o['invariant_rank'])
        self.assertEqual({k:v['range'] for k,v in r['queries'].items()},{k:v['range'] for k,v in o['queries'].items()})
    def test_small_exact_family(self):
        for a,b,c,e in product((-1,0,1),repeat=4):
            d=signed();d['stages'][0][0]['a']['m']=[a,b];d['stages'][1][0]['a']['m']=[c];d['stages'][1][1]['a']['m']=[e];self.verify_oracle(d)
    def test_bad_inputs(self):
        for p,m in [([1,1],[1,1]),([-1,2],[1,1]),([1,0],[1]),([1,0],[1.0,0])]:
            d=signed();d['stages'][0][0]['a']={'p':p,'m':m}
            with self.assertRaises(ValueError):analyze(d)
    def test_zero_horizon(self):
        d={'initial':['1/2','1/2'],'features':['x'],'terminal':[[0],[2]],'stages':[],'queries':{'x':[1]}}
        self.assertEqual(self.verify_oracle(d)['queries']['x']['range'],['1','1'])

if __name__=='__main__':unittest.main()
