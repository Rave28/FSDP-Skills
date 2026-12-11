import copy, unittest
from cognitive_workspace import prepare, receive, digest
from intent_binding import receive_for_intent
from test_cognitive_workspace import fixture

class IntentBindingTests(unittest.TestCase):
    def setUp(self):
        self.s=fixture();self.p=prepare(self.s,['T'],20)
    def test_current_selection_is_independent(self):
        self.assertTrue(receive(self.p,self.p,self.s)['valid'])
        self.assertEqual(receive_for_intent(self.p,self.p,self.s,['E'])['status'],'CURRENT_GOALS_CHANGED')
    def test_same_set_reordered(self):
        p=prepare(self.s,['T','E'],20)
        self.assertTrue(receive_for_intent(p,p,self.s,['E','T'])['valid'])
    def test_unknown_or_duplicate_selection(self):
        for x in (None, [], ['T','T'], 'T', [1], [' '], {'T'}):
            self.assertFalse(receive_for_intent(self.p,self.p,self.s,x)['valid'])
    def test_malformed_expected(self):
        for x in (None,{}, {'goals':['T','T']}):
            self.assertFalse(receive_for_intent(x,x,self.s,['T'])['valid'])
    def test_exact_preview_match_still_required(self):
        p=copy.deepcopy(self.p);p['budget']+=1
        self.assertFalse(receive_for_intent(self.p,p,self.s,['T'])['valid'])
    def test_changed_target_contract(self):
        self.s['planning']['target_contracts']['T']='new-target'
        self.assertFalse(receive_for_intent(self.p,self.p,self.s,['T'])['valid'])
    def test_nonmaterial_change_and_no_mutation(self):
        self.s['facts']['language']['value']='fr';before=digest(self.s)
        r=receive_for_intent(self.p,self.p,self.s,['T']);self.assertTrue(r['valid']);self.assertEqual(r['external_effects'],'NONE');self.assertEqual(before,digest(self.s))
    def test_branch_or_unavailable_operation_is_not_saved_by_intent(self):
        self.s['branch']='different';self.assertFalse(receive_for_intent(self.p,self.p,self.s,['T'])['valid'])
        self.s=fixture();self.s['facts']['a']['status']='unadmitted';self.assertFalse(receive_for_intent(self.p,self.p,self.s,['T'])['valid'])

if __name__=='__main__':unittest.main()
