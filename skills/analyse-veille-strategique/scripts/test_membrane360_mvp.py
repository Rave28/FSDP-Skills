import unittest, copy
from fractions import Fraction as F
from membrane360 import assess, choose_panel

def row(**kw):
    x=dict(configuration='train-A/rev1', boundary='ro-A', coefficient_basis='synthetic-reference', steady=True, qf=200,qp=90,qc=110,cf=35000,cp=200,cc="698200/11",pf=60,pc=58,pp=1,delta_pi=38,tcf=1,power=315,quality_limit=300)
    x.update(kw); return x

class Model(unittest.TestCase):
    def test_reference(self):
        a=assess(row(),row()); self.assertEqual(a['status'],'SCREENED'); self.assertEqual(a['relative_performance'],[1.0,1.0]); self.assertEqual(a['sec_kwh_m3'],[3.5,3.5])
    def test_temperature_counterexample(self):
        a=assess(row(),row(qp=72,qc=128,cc=54575,tcf=.8,power=252)); self.assertEqual(a['relative_performance'],[1.,1.]); self.assertEqual(a['performance_flag'],'NOT_BELOW_SCREEN')
    def test_pressure_counterexample(self):
        a=assess(row(),row(qp=72,qc=128,cc=54575,pf=56,pc=54,power=252)); self.assertEqual(a['relative_performance'],[1.,1.])
    def test_degradation(self):
        a=assess(row(),row(qp=72,qc=128,cc=54575)); self.assertEqual(a['performance_flag'],'BELOW_SCREEN')
    def test_flow_inconsistent(self):
        self.assertEqual(assess(row(),row(qp=70))['status'],'BALANCE_INCONSISTENT')
    def test_salt_inconsistent(self):
        self.assertEqual(assess(row(),row(cc=50000))['status'],'BALANCE_INCONSISTENT')
    def test_joint_balance_counterexample(self):
        # Water closure forces qp=90; salt closure forces qp=70.
        a=assess(row(),row(qp=[70,90],cc="698600/11"))
        self.assertEqual(a['status'],'BALANCE_INCONSISTENT')
    def test_joint_balance_possible(self):
        a=assess(row(),row(qp=[70,90],cc=["698200/11","698600/11"]))
        self.assertEqual(a['status'],'SCREENED')
        self.assertEqual(a['joint_balance_scope'],'EXACT_FOR_DECLARED_BOX_BALANCES_ONLY')
    def test_energy_same_sec_different_partition(self):
        a=assess(row(),row(pump_power=225,pump_flow=120,pump_head=54))
        b=assess(row(),row(pump_power=300,pump_flow=120,pump_head=54))
        self.assertEqual(a['sec_kwh_m3'],b['sec_kwh_m3'])
        self.assertEqual(b['pump_efficiency'],[.6,.6])
        self.assertEqual(b['remaining_power_kw'],[15.,15.])
    def test_revision(self):
        self.assertEqual(assess(row(),row(configuration='train-A/rev2'))['status'],'NOT_COMPARABLE')
    def test_boundary(self):
        self.assertEqual(assess(row(),row(boundary='whole-plant'))['status'],'NOT_COMPARABLE')
    def test_basis(self):
        self.assertEqual(assess(row(),row(coefficient_basis='unknown'))['status'],'NOT_COMPARABLE')
    def test_transient(self):
        self.assertEqual(assess(row(),row(steady=False))['status'],'NOT_COMPARABLE')
    def test_ndp(self):
        self.assertEqual(assess(row(),row(delta_pi=[55,65]))['status'],'INVALID_INPUT')
    def test_ambiguous(self):
        a=assess(row(),row(qp=[79,84],qc=[116,121],cc=[57800,60500],tcf=1)); self.assertEqual(a['performance_flag'],'UNRESOLVED')
    def test_quality(self):
        a=assess(row(),row(cp=400,cc="696400/11")); self.assertEqual(a['quality_flag'],'ABOVE_DECLARED_LIMIT')
    def test_quality_overlap(self):
        a=assess(row(),row(cp=[250,350],cc=[63300,63500])); self.assertEqual(a['quality_flag'],'UNRESOLVED')
    def test_no_quality_limit(self):
        self.assertEqual(assess(row(),row(quality_limit=None))['quality_flag'],'NOT_SPECIFIED')
    def test_missing(self):
        x=row(); del x['power']; self.assertEqual(assess(row(),x)['status'],'INVALID_INPUT')
    def test_nonfinite(self):
        self.assertEqual(assess(row(),row(power=float('nan')))['status'],'INVALID_INPUT')
    def test_bad_bounds(self):
        self.assertEqual(assess(row(),row(qp=[100,90]))['status'],'INVALID_INPUT')
    def test_energy_same(self):
        a=assess(row(),row(pump_power=225,pump_flow=120,pump_head=54)); self.assertEqual(a['pump_efficiency'],[.8,.8]); self.assertEqual(a['remaining_power_kw'],[90.,90.])
    def test_energy_impossible(self):
        self.assertEqual(assess(row(),row(pump_power=100,pump_flow=120,pump_head=54))['status'],'INVALID_INPUT')
    def test_partial_pump(self):
        self.assertEqual(assess(row(),row(pump_power=225))['status'],'INVALID_INPUT')
    def test_shared_gain_witness(self):
        # Same gain on all three meters preserves both balances, but cannot establish calibration.
        a=assess(row(),row(qf=180,qp=81,qc=99,power=315)); self.assertEqual(a['status'],'SCREENED'); self.assertEqual(a['relative_performance'],[.9,.9]); self.assertEqual(a['balance_scope'],'NECESSARY_ONLY')

class Panel(unittest.TestCase):
    def setUp(self):
        self.w=[{'id':'M','actions':['meter_review'],'obs':{'flow':'low','coupon':'normal'}},{'id':'R','actions':['lab_review'],'obs':{'flow':'normal','coupon':'low'}},{'id':'D','actions':['integrity_review'],'obs':{'flow':'normal','coupon':'normal'}}]
    def test_joint(self):
        self.assertEqual(choose_panel(self.w,[[],['flow'],['coupon'],['flow','coupon']],{'flow':2,'coupon':3})['cost'],5)
    def test_not_offered(self):
        self.assertEqual(choose_panel(self.w,[[],['flow'],['coupon']],{'flow':2,'coupon':3})['status'],'NO_SUFFICIENT_PANEL')
    def test_common_action(self):
        for w in self.w: w['actions'].append('review')
        self.assertEqual(choose_panel(self.w,[[],['flow']],{'flow':2})['cost'],0)
    def test_nonpairwise(self):
        w=[{'id':str(i),'actions':a,'obs':{}} for i,a in enumerate([['a','b'],['b','c'],['a','c']])]; self.assertEqual(choose_panel(w,[[]],{})['status'],'NO_SUFFICIENT_PANEL')
    def test_missing_observation(self):
        del self.w[0]['obs']['flow']; self.assertEqual(choose_panel(self.w,[['flow']],{'flow':2})['status'],'INVALID_INPUT')
    def test_empty_worlds(self):
        self.assertEqual(choose_panel([], [[]],{})['status'],'INVALID_INPUT')
    def test_negative_cost(self):
        self.assertEqual(choose_panel(self.w,[['flow']],{'flow':-1})['status'],'INVALID_INPUT')
if __name__=='__main__': unittest.main()
