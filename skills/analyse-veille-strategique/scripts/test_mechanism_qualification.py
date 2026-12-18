"""Fresh declared technical worlds; no field data or engineering certification."""
import unittest
from mechanism_qualification import qualify_worlds

def term(c,*v):return {'coefficient':c,'factors':list(v)}
def constraint(i,terms,lo,hi):return {'id':i,'terms':terms,'lower':lo,'upper':hi}

class TechnicalTests(unittest.TestCase):
    def test_independent_balance_witnesses_are_not_joint(self):
        m={'variables':['x','y'],'worlds':[{'id':'one','values':{'x':1,'y':0}},{'id':'two','values':{'x':0,'y':1}}],
           'constraints':[constraint('a',[term(1,'x')],1,1),constraint('b',[term(1,'y')],1,1)],'target':[term(1,'x')]}
        r=qualify_worlds(m);self.assertEqual(r['status'],'INCONSISTENT_DECLARED_WORLDS')
        self.assertTrue(r['all_constraints_individually_supported']);self.assertEqual(r['compatible_worlds'],[])

    def test_shared_bias_can_preserve_balances(self):
        m={'variables':['inlet','outlet_a','outlet_b','c_in','c_a','c_b','gain','observed_inlet'],
           'worlds':[{'id':'nominal','values':{'inlet':10,'outlet_a':4,'outlet_b':6,'c_in':3,'c_a':0,'c_b':5,'gain':1,'observed_inlet':10}},
                     {'id':'common_gain','values':{'inlet':5,'outlet_a':2,'outlet_b':3,'c_in':3,'c_a':0,'c_b':5,'gain':2,'observed_inlet':10}}],
           'constraints':[constraint('mass',[term(1,'inlet'),term(-1,'outlet_a'),term(-1,'outlet_b')],0,0),
                          constraint('solute',[term(1,'inlet','c_in'),term(-1,'outlet_a','c_a'),term(-1,'outlet_b','c_b')],0,0),
                          constraint('meter',[term(1,'gain','inlet'),term(-1,'observed_inlet')],0,0)],
           'target':[term(1,'inlet')]}
        r=qualify_worlds(m);self.assertEqual(r['status'],'COMPATIBLE_DECLARED_WORLDS');self.assertEqual(r['target_range'],['5','10']);self.assertFalse(r['target_identified'])

    def test_finite_target_can_be_identified_without_state_identity(self):
        m={'variables':['x','nuisance'],'worlds':[{'id':'a','values':{'x':3,'nuisance':1}},{'id':'b','values':{'x':3,'nuisance':2}}], 'constraints':[], 'target':[term(1,'x')]}
        r=qualify_worlds(m);self.assertTrue(r['target_identified']);self.assertEqual(len(r['compatible_worlds']),2)

    def test_no_unknown_as_zero(self):
        m={'variables':['x'],'worlds':[{'id':'a','values':{'x':None}}], 'constraints':[], 'target':[term(1,'x')]}
        with self.assertRaises(ValueError):qualify_worlds(m)

    def test_rational_tolerance(self):
        m={'variables':['x'],'worlds':[{'id':'a','values':{'x':'3/10'}},{'id':'b','values':{'x':'2/5'}}], 'constraints':[constraint('band',[term(1,'x')],'1/4','1/3')], 'target':[term(1,'x')]}
        self.assertEqual(qualify_worlds(m)['compatible_worlds'],['a'])

    def test_reject_invalid_expression(self):
        m={'variables':['x'],'worlds':[{'id':'a','values':{'x':1}}], 'constraints':[], 'target':[term(1,'x','x','x')]}
        with self.assertRaises(ValueError):qualify_worlds(m)

if __name__=='__main__':unittest.main()
