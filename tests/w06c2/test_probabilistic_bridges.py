"""Synthetic exact contrasts only: no population fit or individual inference."""
import itertools
import json
import subprocess
import sys
import tempfile
import unittest
from fractions import Fraction as Q
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2] / 'skills'
BAYES = 'bayesian-model-construction-and-criticism'
CAL = 'uncertainty-calibration-abstention'
MEAS = 'human-and-social-measurement'


def invoke(owner, script, data, valid=True):
    with tempfile.TemporaryDirectory() as tmp:
        p = Path(tmp) / 'input.json'
        p.write_text(json.dumps(data), encoding='utf-8')
        r = subprocess.run([sys.executable, '-B', str(ROOT / owner / 'scripts' / script), str(p)],
                           capture_output=True, text=True, timeout=30)
        if not valid:
            if r.returncode != 2:
                raise AssertionError((r.returncode, r.stdout, r.stderr))
            return None
        if r.returncode:
            raise AssertionError((r.returncode, r.stdout, r.stderr))
        return json.loads(r.stdout)


class ProbabilisticBridges(unittest.TestCase):
    def test_fiber_extrema_independent_enumeration(self):
        groups = [{'prior':'1/2','likelihood':'1/4','targets':[0,1]},
                  {'prior':'1/2','likelihood':'3/4','targets':['1/3','2/3']}]
        r = invoke(BAYES,'bayes_criticism.py',{'mode':'fiber','groups':groups})
        e = sum(Q(g['prior'])*Q(g['likelihood']) for g in groups)
        w = [Q(g['prior'])*Q(g['likelihood'])/e for g in groups]
        vals = [sum(a*Q(g['targets'][i]) for a,g,i in zip(w,groups,idx))
                for idx in itertools.product(*(range(len(g['targets'])) for g in groups))]
        self.assertEqual(list(map(Q,r['posterior_class_masses'])),w)
        self.assertEqual((Q(r['lower']),Q(r['upper'])),(min(vals),max(vals)))
        self.assertEqual((min(vals),max(vals)),(Q(1,4),Q(3,4)))
        for key,expected in [('lower_witness_indices',min(vals)),('upper_witness_indices',max(vals))]:
            self.assertEqual(sum(a*Q(g['targets'][i]) for a,g,i in zip(w,groups,r[key])),expected)
        invoke(BAYES,'bayes_criticism.py',{'mode':'fiber','groups':[{'prior':1,'likelihood':0,'targets':[0,1]}]},False)

    def test_equal_likelihood_does_not_identify_target(self):
        for n in (1,1000,1000000):
            r=invoke(BAYES,'bayes_criticism.py',{'mode':'bridge','n':n,'mean':1,'tau':'1/50'})
            self.assertEqual(Q(r['training_bayes_factor']),1)
            self.assertEqual(Q(r['plus_target_mean']),Q(n,n+1))
            self.assertEqual(Q(r['minus_target_mean']),-Q(n,n+1))
            self.assertEqual(Q(r['target_variance']),Q(1,2500)+Q(1,n+1))

    def test_nuisance_projection_not_omnibus_check(self):
        d={'mode':'contrast','A':[[1,2],[1,2],[1,2]],'d':[1,-1,0],'variance':[1,1,1]}
        r=invoke(BAYES,'bayes_criticism.py',d); w=list(map(Q,r['weights']))
        self.assertEqual(r['nuisance_rank'],1)
        self.assertEqual(w,[1,-1,0]);self.assertEqual(sum(w),0)
        self.assertEqual(Q(r['noncentrality_squared']),2)
        self.assertEqual(sum(a*b for a,b in zip(w,[1,1,-2])),0)
        self.assertEqual(invoke(BAYES,'bayes_criticism.py',dict(d,d=[1,1,1]))['status'],'NO_NUISANCE_FREE_SIGNAL')
        free=invoke(BAYES,'bayes_criticism.py',dict(d,A=[[],[],[]]))
        self.assertEqual(free['nuisance_rank'],0);self.assertEqual(list(map(Q,free['weights'])),w)

    def test_unknown_outcomes_keep_fixed_roster(self):
        rows=[{'id':str(i),'p':'3/4','label':y} for i,y in enumerate([1,0,None,None])]
        r=invoke(CAL,'calibration.py',{'mode':'probability-audit','bins':[0,1],'rows':rows})
        loss=[sum((Q(3,4)-y)**2 for y in (1,0,*xs))/4 for xs in itertools.product((0,1),repeat=2)]
        self.assertEqual(r['n'],4);self.assertEqual(r['bins'][0]['frequency_bounds'],['1/4','3/4'])
        self.assertEqual((Q(r['brier_lower']),Q(r['brier_upper'])),(min(loss),max(loss)))
        d={'mode':'policy-audit','policies':['p'],'groups':['g'],'risk_limit':'1/20','coverage_floor':'1/2','failure_budget':'1/20',
           'rows':[{'id':str(i),'group':'g','outcomes':{'p':'ok' if i<99 else 'unknown'}} for i in range(100)]}
        z=invoke(CAL,'calibration.py',d)['results'][0]
        self.assertEqual((z['n'],z['accepted'],z['errors_lower'],z['errors_upper']),(100,100,0,1))
        self.assertFalse(z['risk_criterion_met'])
        complete=dict(d,rows=[dict(row,outcomes={'p':'ok'}) for row in d['rows']])
        self.assertTrue(invoke(CAL,'calibration.py',complete)['results'][0]['risk_criterion_met'])
        self.assertLessEqual(Q(19,20)**100,Q(1,80))
        self.assertGreater(Q(19,20)**100+100*Q(1,20)*Q(19,20)**99,Q(1,80))
        invoke(CAL,'calibration.py',dict(d,rows=d['rows']+[d['rows'][0]]),False)

    def test_conformal_rank_and_shift_sharp_witness(self):
        r=invoke(CAL,'calibration.py',{'mode':'conformal','scores':[0,1,[1,2],3],'alpha':'1/5'})
        self.assertEqual((r['rank'],r['threshold']),(4,'3'))
        self.assertIsNone(invoke(CAL,'calibration.py',{'mode':'conformal','scores':[0,1,2,3],'alpha':'1/10'})['threshold'])
        r=invoke(CAL,'calibration.py',{'mode':'shift','risk_upper':'1/20','coverage_lower':'4/5','tv_upper':'1/25'})
        p=[Q(1,25),Q(19,25),Q(1,5)];q=[Q(2,25),Q(18,25),Q(1,5)]
        self.assertEqual(sum(abs(a-b) for a,b in zip(p,q))/2,Q(1,25))
        self.assertEqual(q[0]/sum(q[:2]),Q(r['target_risk_upper']))
        self.assertEqual(Q(r['target_risk_upper']),Q(1,10))

    def test_sequential_stopping_requires_predictable_bet(self):
        args={'mode':'test','null_mean':'1/2','bet_fractions':[],'adaptive':True,'alpha':'1/5'}
        a=invoke(CAL,'sequential_inference.py',dict(args,observations=[1,1,0,1,1]))
        b=invoke(CAL,'sequential_inference.py',dict(args,observations=[1,1,0,1,0]))
        self.assertEqual(a['trace'][:4],b['trace'][:4]);self.assertEqual(a['trace'][4]['bets'],b['trace'][4]['bets'])
        # Retrospectively choosing a winning sign at each step would yield 2^5,
        # even under a fair coin. That strategy is not predictable.
        self.assertEqual(Q(2)**5,32)
        self.assertEqual(Q(a['max_e']),2);self.assertEqual(Q(a['anytime_p_upper']),Q(1,2))

    def test_measurement_rivals_same_observables_distinct_posterior(self):
        box={'sensitivity':['4/5',1],'false_positive':[0,'1/5']}
        d={'mode':'separate_calibration','observed':['1/2','3/5'],'group_a':box,'group_b':box}
        r=invoke(MEAS,'measurement.py',d)
        lo,hi=map(Q,r['latent_prevalence_b_minus_a']);self.assertEqual((lo,hi),(Q(-1,8),Q(3,8)))
        for key,delta in [('lower_witness',lo),('upper_witness',hi)]:
            a,b=r[key]
            for z,y in zip((a,b),(Q(1,2),Q(3,5))):
                s,f,p=map(Q,[z['sensitivity'],z['false_positive'],z['prevalence']]);self.assertEqual(f+(s-f)*p,y)
            self.assertEqual(Q(b['prevalence'])-Q(a['prevalence']),delta)
        shared=invoke(MEAS,'measurement.py',dict(box,mode='shared_calibration',observed=d['observed']))
        self.assertEqual(shared['latent_prevalence_b_minus_a'],['1/10','1/6'])
        # Two point-prior alternatives in a single equal-likelihood fiber.
        r=invoke(BAYES,'bayes_criticism.py',{'mode':'fiber','groups':[{'prior':1,'likelihood':1,'targets':[str(lo),str(hi)]}]})
        self.assertEqual((Q(r['lower']),Q(r['upper'])),(lo,hi))
        e=invoke(BAYES,'bayes_criticism.py',{'mode':'fiber','groups':[{'prior':1,'likelihood':1,'targets':[0,1]}]})
        self.assertEqual((e['lower'],e['upper']),('0','1'))

    def test_disconnected_anchor_set_cannot_be_replaced_by_hull(self):
        r=invoke(MEAS,'measurement.py',{'mode':'anchor_ambiguity','at_least_valid':2,
             'items':[{'a':'1/2','b':b,'dif_multiplier':[1,1]} for b in ['1/3','1/3','2/3','2/3']]})
        intervals=[tuple(map(Q,x)) for x in r['common_odds_factor_set']]
        self.assertEqual(intervals,[(Q(1,2),Q(1,2)),(Q(2),Q(2))]);self.assertFalse(any(a<=1<=b for a,b in intervals))


if __name__=='__main__':unittest.main()
