import copy,unittest
from fractions import Fraction as F
from evidence_acquisition import analyse,decode,dot


def make(rows,targets,panels=None):
    return {'schema':1,'binding':'same state','unit':'mm','axes':['a','b'][:len(next(iter(rows.values()))[0])], 'reviewed_model_pin':'a'*64,'rows':{k:{'binding':'same state','unit':'mm','coefficients':list(v[0]),'error':v[1]} for k,v in rows.items()},'targets':{k:{'binding':'same state','unit':'mm','coefficients':list(v[0]),'tolerance':v[1]} for k,v in targets.items()},'maximal_panels':panels if panels is not None else [sorted(rows)]}

class EvidenceAcquisitionTests(unittest.TestCase):
    def test_shared_evidence_not_individual_labels(self):
        m=make({'sum':([1,1],'1/10'),'diff':([1,-1],'1/10')},{'a':([1,0],'1/10'),'b':([0,1],'1/10')})
        r=analyse(m);self.assertEqual(r['minimum_count'],2);self.assertEqual(r['optimal_panels'],[['diff','sum']]);self.assertIsNone(analyse(m,1)['minimum_count'])
        s=next(x for x in r['certificates'] if x['panel']==['sum']);self.assertEqual(s['targets']['a']['status'],'UNIDENTIFIABLE')
    def test_partial_target_without_full_state(self):
        m=make({'r':([1,1],'1/20')},{'sum':([1,1],'1/20'),'a':([1,0],'1/20')})
        r=analyse(m);self.assertIsNone(r['minimum_count']);self.assertEqual(r['routes']['sum'],[['r']]);self.assertEqual(r['routes']['a'],[])
    def test_known_erasure_and_unoffered_combination(self):
        m=make({'a1':([1],'1/20'),'a2':([1],'1/10')},{'a':([1],'1/10')})
        self.assertEqual(analyse(m,1)['optimal_panels'],[['a1','a2']]);m['maximal_panels']=[['a1'],['a2']];self.assertIsNone(analyse(m,1)['minimum_count'])
    def test_duplicate_rows_different_quality(self):
        m=make({'precise':([1],'1/20'),'rough':([1],'1/5')},{'a':([1],'1/10')})
        self.assertEqual(analyse(m)['optimal_panels'],[['precise']]);self.assertIsNone(analyse(m,1)['minimum_count'])
    def test_exact_bounds_witness_and_decode(self):
        m=make({'sum':([1,1],'1/10'),'diff':([1,-1],'1/5')},{'a':([1,0],'3/20')})
        r=analyse(m);c=next(x['targets']['a'] for x in r['certificates'] if x['panel']==['diff','sum']);self.assertEqual(c['radius'],'3/20');self.assertEqual(c['decoder'],{'diff':'1/2','sum':'1/2'})
        d=decode(m,r,['sum','diff'],{'sum':'4','diff':'2'},'a');self.assertEqual(d['center'],'3');self.assertEqual(d['interval'],['57/20','63/20'])
        bad=copy.deepcopy(r);bad['model_pin']='b'*64
        with self.assertRaises(ValueError):decode(m,bad,['sum','diff'],{'sum':'4','diff':'2'},'a')
    def test_zero_goal_and_rank_deficient_zero_row(self):
        m=make({'zero':([0,0],'1/10')},{'zero':([0,0],0),'not_zero':([1,0],1)})
        r=analyse(m,1);self.assertEqual(r['routes']['zero'],[[]]);self.assertEqual(r['routes']['not_zero'],[])
    def test_incompatible_scope_and_errors(self):
        m=make({'a':([1],'1/10')},{'a':([1],1)})
        for field,value in [('binding','different'),('unit','m'),('error',0),('error',0.1),('coefficients',[1,2])]:
            a=copy.deepcopy(m);a['rows']['a'][field]=value
            with self.assertRaises(ValueError):analyse(a)
        with self.assertRaises(ValueError):analyse(m,2)
    def test_rational_grid_vs_closed_form(self):
        for i in range(1,9):
            for j in range(1,9):
                e,f=F(i,100),F(j,100);m=make({'sum':([1,1],str(e)),'diff':([1,-1],str(f))},{'a':([1,0],str((e+f)/2)),'b':([0,1],str((e+f)/2))})
                r=analyse(m);self.assertEqual(r['minimum_count'],2);c=next(x['targets'] for x in r['certificates'] if x['panel']==['diff','sum']);self.assertTrue(all(F(v['radius'])==(e+f)/2 for v in c.values()))

if __name__=='__main__':unittest.main()
