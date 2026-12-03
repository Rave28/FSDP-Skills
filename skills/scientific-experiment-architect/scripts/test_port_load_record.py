import unittest
from fractions import Fraction as Q
from port_load_record import analyze


def dual_fixture(k1=3,k2=3):
    # A two-node passive RC/thermal port: Y=2s+4-1/(s+2).
    # Normalized arbitrary common positive transfer, with known loads.
    rows=[]
    for s in map(Q,range(1,7)):
        Y=2*s+4-1/(s+2)
        base=1/((1+s)*(1+2*s))
        loads=[base/(1+1/(Y*(1/Q(k)+1/(s*m)))) for k,m in ((k1,1),(k2,4))]
        rows.append([str(x) for x in [s,base,*loads]])
    return {'mode':'dual','masses':['1','4'],'samples':rows}

class PortRecordTests(unittest.TestCase):
    def test_dual_recovery_and_conditional_rank(self):
        x=analyze(dual_fixture())
        self.assertEqual(x['status'],'CONDITIONAL_RESULT')
        self.assertEqual(x['contact'],'3')
        self.assertEqual(x['points'][0]['Y'],'17/3')
        self.assertEqual(x['visible_hidden_rates'],{'count':1,'lower_bound_only':False})
        self.assertFalse(x['physical_admission'])
    def test_contact_mismatch_no_rank(self):
        x=analyze(dual_fixture(3,4))
        self.assertEqual(x['status'],'CONTACT_MISMATCH')
        self.assertNotIn('visible_hidden_rates',x)
    def test_reversed_loads(self):
        d=dual_fixture(); a=analyze(d);d['masses'].reverse()
        for r in d['samples']:r[2],r[3]=r[3],r[2]
        self.assertEqual(analyze(d),a)
    def test_duplicate_frequencies(self):
        d=dual_fixture();d['samples'][1][0]=d['samples'][0][0]
        with self.assertRaises(ValueError):analyze(d)
    def test_nonpositive_record(self):
        d=dual_fixture();d['samples'][0][2]='0'
        with self.assertRaises(ValueError):analyze(d)
    def test_float_and_boolean_rejected(self):
        for v in (1.0,True):
            d=dual_fixture();d['samples'][0][0]=v
            with self.assertRaises(ValueError):analyze(d)
    def test_unknown_fields_rejected(self):
        d=dual_fixture();d['admitted']=True
        with self.assertRaises(ValueError):analyze(d)
    def test_ideal_lumped(self):
        rows=[]
        for s in map(Q,[1,2,3,4]):
            B=1/(1+s); L=B/(1+s/(s+2))
            rows.append([str(x) for x in (s,B,L)])
        x=analyze({'mode':'ideal','lambda':'2','samples':rows})
        self.assertEqual(x['visible_hidden_rates'],{'count':0,'lower_bound_only':False})
    def test_hybrid_example(self):
        d={'mode':'hybrid','lambda':'2','samples':[['1','3/20','4/35','6/25'],['2','3/70','9/308','37/350'],['4','3/385','1/209','3/77'],['7','1/680','4/4743','27/1700']]}
        x=analyze(d)
        self.assertEqual(x['parameters'],dict(zip(('a','b','cd','heater_time','sensor_time','local_area_fraction'),['3/2','5/2','3/4','1/2','2/3','2/5'])))
    def test_odd_count_uses_explicit_even_subset(self):
        d=dual_fixture();d['samples'].pop();x=analyze(d)
        self.assertEqual(x['rank_sample_count'],4)
        self.assertEqual(x['visible_hidden_rates'],{'count':1,'lower_bound_only':True})

if __name__=='__main__':unittest.main()
