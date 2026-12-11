import copy, itertools, unittest
from cognitive_workspace import (digest, fact_ref, claim_ref, project, fork, compare,
                                 return_candidates, radar, plan, prepare, recheck, receive)


def fact(value, status='admitted', kind='local_observation'):
    return {'value':value,'source':'fixture-source','revision':'r1','status':status,'kind':kind}


def claim(contract,value,supports,level='reviewed'):
    return {'contract':contract,'value':value,'supports':supports,'level':level}


def fixture():
    s={'schema':1,'scope':{'project':'P','workspace':'W','goal':'G'},'branch':'main','mode':'actual','parent':None,
       'facts':{k:fact(v) for k,v in {'a':1,'b':2,'c':3,'language':'ar','shared':True}.items()},
       'claims':{},'effects':{'wait':{'status':'unknown','identity':'attempt-1'}},'planning':{},'rules':[]}
    f=lambda x:fact_ref(s,x)
    s['claims']['x']=claim('x',4,[[f('a'),f('b')],[f('c')]])
    s['claims']['y']=claim('y',8,[[claim_ref(s,'x')]])
    s['claims']['z']=claim('z','ar',[[f('language')]])
    s['claims']['hyp']=claim('hyp',9,[[f('a')]],'hypothesis')
    c='dossier:exact-v1'
    s['claims']['done']=claim({'operation':'dossier','contract':c,'inputs':[f('a')]},'completed',[[f('a')]])
    model={'costs':{'dossier':2,'tech':4,'test':4,'joint':5,'price':3,'wt':1,'we':1,'wc':1},
      'routes':{'T':[['dossier','tech','wt'],['dossier','joint','wt']], 'E':[['dossier','test','we'],['dossier','joint','we']], 'C':[['dossier','price','wc']]},
      'panels':[['dossier','tech','test','joint','price','wt','we','wc']]}
    ops={k:{'contract':k+':exact-v1','requires':[],'effects':[]} for k in model['costs']}
    ops['dossier']['requires']=[f('a')]; ops['dossier']['retain']=claim_ref(s,'done')
    ops['joint']['requires']=[f('shared')]
    s['planning']={'model':model,'operations':ops,'target_contracts':{k:k+':v1' for k in model['routes']}}
    s['rules']=[{'id':'transfer-x','source':[claim_ref(s,'x')],'target_requires':[f('b')], 'goal':'E','proposal':'use x in E','output_claim':'not_yet','output_contract':'not_yet','effects':[]},
                {'id':'transfer-hyp','source':[claim_ref(s,'hyp')],'target_requires':[],'goal':'E','proposal':'hypothesis','output_claim':'new','output_contract':'new','effects':[]},
                {'id':'wait-rule','source':[claim_ref(s,'x')],'target_requires':[],'goal':'E','proposal':'waiting','output_claim':'pending','output_contract':'pending','effects':['wait']}]
    return s


class WorkspaceTests(unittest.TestCase):
    def test_alternative_supports_and_transitive_preservation(self):
        s=fixture(); b=fork(s,'changed',{'a':9})
        p=project(b); self.assertEqual(p['x']['status'],'SUPPORTED'); self.assertEqual(p['x']['surviving'],[1]); self.assertEqual(p['y']['status'],'SUPPORTED'); self.assertEqual(p['done']['status'],'HOLD')
        c=fork(s,'changed2',{'a':9,'c':5}); self.assertEqual(project(c)['y']['status'],'HOLD')
    def test_unrelated_change_and_branch_isolation(self):
        s=fixture(); before=digest(s); b=fork(s,'fr',{'language':'fr'}); self.assertEqual(digest(s),before); self.assertEqual(b['effects'],s['effects']); self.assertEqual(compare(s,b)['lost'],['z']); self.assertEqual(b['parent'],before)
    def test_hypothesis_not_evidence(self):
        s=fixture(); s['claims']['huser']=claim('huser',1,[[claim_ref(s,'hyp')]]); self.assertEqual(project(s)['huser']['status'],'HOLD')
    def test_unadmitted_fact_holds(self):
        s=fixture(); s['facts']['c']['status']='unadmitted'; s['facts']['a']['value']=8; self.assertEqual(project(s)['x']['status'],'HOLD')
    def test_empty_support_does_not_certify(self):
        s=fixture(); s['claims']['empty']=claim('empty',1,[[]]); self.assertRaises(ValueError,project,s)
    def test_cycles_rejected(self):
        s=fixture(); s['claims']['x']['supports']=[[claim_ref(s,'y')]]; self.assertRaises(ValueError,project,s)
    def test_changed_claim_contract_holds_consumer(self):
        s=fixture(); s['claims']['x']['value']=17; self.assertEqual(project(s)['y']['status'],'HOLD')
    def test_actual_mode_cannot_admit_hypothetical_fact(self):
        s=fixture(); s['facts']['a']['kind']='hypothetical'; self.assertRaises(ValueError,project,s)
    def test_plan_reuse_joint_and_budget(self):
        s=fixture(); r=plan(s,['T','E','C'],11); self.assertEqual(r['minimum_full_cost'],11); self.assertEqual(r['best_union_of_individual_minima'],14); self.assertEqual(r['retained'],['dossier']); self.assertTrue(r['full_within_budget'])
        b=fork(s,'no-shared',{'shared':False}); r=plan(b,['T','E','C'],11); self.assertEqual(r['minimum_full_cost'],14); self.assertFalse(r['full_within_budget']); self.assertEqual(len(r['maximal_within_budget']),3)
    def test_retain_pin_invalidated_no_false_free_work(self):
        s=fixture(); s['planning']['operations']['dossier']['retain']['pin']='0'*64; r=plan(s,['T','E','C'],13); self.assertEqual(r['retained'],[]); self.assertEqual(r['minimum_full_cost'],13)
    def test_retention_requires_correct_operation_contract(self):
        s=fixture(); s['planning']['operations']['tech']['retain']=claim_ref(s,'done'); self.assertNotIn('tech',plan(s,['T'],10)['retained'])
    def test_unknown_effect_stops_only_bound_operations(self):
        s=fixture(); s['planning']['operations']['joint']['effects']=['wait']; r=plan(s,['T','E','C'],20); self.assertEqual(r['minimum_full_cost'],14); self.assertIn('joint',r['blocked_operations']); self.assertIn('wait',r['unresolved_effects'])
    def test_radar_separates_source_gap_target_gap_effect(self):
        s=fixture(); result={v['id']:v['status'] for v in radar(s,['E'])}; self.assertEqual(result,{'transfer-x':'CANDIDATE_FOR_REVIEW','transfer-hyp':'SOURCE_UNSUPPORTED','wait-rule':'EFFECT_UNRESOLVED'})
        b=fork(s,'change-b',{'b':99}); r={v['id']:v['status'] for v in radar(b,['E'])}; self.assertEqual(r['transfer-x'],'TARGET_PREMISE_MISSING')
    def test_radar_filters_and_suppresses_valid_output(self):
        s=fixture(); self.assertEqual(radar(s,['T']),[]); s['rules'][0]['output_claim']='y'; s['rules'][0]['output_contract']='y'; self.assertEqual(radar(s,['E'])[0]['status'],'ALREADY_SUPPORTED')
    def test_return_only_base_supported_draft(self):
        s=fixture(); b=fork(s,'alt',{'language':'fr'}); b['claims']['portable']=claim('p',12,[[claim_ref(b,'x')]]); b['claims']['branch-only']=claim('only','fr',[[fact_ref(b,'language')]])
        before=digest(s); r=return_candidates(s,s,b,['portable','branch-only']); self.assertEqual({v['id']:v['status'] for v in r['candidates']},{'portable':'ELIGIBLE_FOR_REVIEW','branch-only':'TARGET_SUPPORT_MISSING'}); self.assertEqual(digest(s),before); self.assertEqual(r['effects_unchanged'],True)
    def test_return_conflict_and_cross_scope(self):
        s=fixture(); b=fork(s,'alt',{}); b['claims']['x']['value']=7; self.assertEqual(return_candidates(s,s,b,['x'])['candidates'][0]['status'],'CONFLICT'); b['scope']['project']='different'; self.assertRaises(ValueError,return_candidates,s,s,b,['x'])
    def test_return_can_consume_selected_parent_candidate(self):
        s=fixture(); b=fork(s,'alt',{}); b['claims']['n1']=claim('n1',1,[[fact_ref(b,'b')]]); b['claims']['n2']=claim('n2',2,[[claim_ref(b,'n1')]]); r=return_candidates(s,s,b,['n2','n1']); self.assertEqual({v['status'] for v in r['candidates']},{'ELIGIBLE_FOR_REVIEW'}); self.assertNotIn('n1',s['claims']); self.assertEqual(return_candidates(s,s,b,['n2'])['candidates'][0]['status'],'TARGET_SUPPORT_MISSING')
    def test_return_changed_pending_effects_held(self):
        s=fixture(); b=fork(s,'alt',{}); b['effects']={}; self.assertRaises(ValueError,return_candidates,s,s,b,[])
    def test_preview_recheck_unrelated_change(self):
        s=fixture(); p=prepare(s,['T','E','C'],11); t=copy.deepcopy(s); t['facts']['language']['value']='fr'; self.assertTrue(recheck(p,t)['valid']); self.assertEqual(recheck(p,t)['external_effects'],'NONE')
    def test_preview_stale_when_reuse_or_joint_lost(self):
        s=fixture(); p=prepare(s,['T','E','C'],11); t=copy.deepcopy(s); t['facts']['shared']['value']=False; self.assertFalse(recheck(p,t)['valid']); t=copy.deepcopy(s); t['claims']['done']['value']='different'; self.assertFalse(recheck(p,t)['valid'])
    def test_preview_tampering_and_branch_mismatch(self):
        s=fixture(); p=prepare(s,['T'],10); tampered=copy.deepcopy(p); tampered['budget']=99; self.assertFalse(recheck(tampered,s)['valid']); self.assertFalse(recheck(p,fork(s,'other',{}))['valid'])
    def test_receive_exact_expected_preview_not_self_assertion(self):
        s=fixture(); a=prepare(s,['T'],9); b=prepare(s,['E'],9); self.assertTrue(receive(a,a,s)['valid']); self.assertFalse(receive(a,b,s)['valid']); self.assertTrue(recheck(b,s)['valid'])
    def test_output_id_collision_not_already_supported(self):
        s=fixture(); s['rules'][0]['output_claim']='y'; self.assertEqual(radar(s,['E'])[0]['status'],'OUTPUT_CONFLICT')
    def test_retention_dependencies_not_operation_eligibility(self):
        s=fixture(); op=s['planning']['operations']['dossier']; extra=fact_ref(s,'language'); op['retention_dependencies']=[extra]
        s['claims']['done']['contract']['inputs']=[*op['requires'],extra]; s['claims']['done']['supports']=[[*op['requires'],extra]];op['retain']=claim_ref(s,'done')
        self.assertIn('dossier',plan(s,['T'],9)['retained']); b=fork(s,'language',{'language':'fr'}); r=plan(b,['T'],9);self.assertNotIn('dossier',r['retained']);self.assertNotIn('dossier',r['blocked_operations']);self.assertEqual(r['minimum_full_cost'],7)
    def test_or_support_against_explicit_boolean_reference(self):
        for a,b,c,lang in itertools.product((False,True),repeat=4):
            s=fixture(); changes={k:99 for k,v in [('a',a),('b',b),('c',c)] if v}
            if lang: changes['language']='fr'
            p=project(fork(s,'case',changes));expected=(not a and not b) or not c
            self.assertEqual(p['x']['status']=='SUPPORTED',expected);self.assertEqual(p['y']['status']=='SUPPORTED',expected);self.assertEqual(p['z']['status']=='SUPPORTED',not lang)
    def test_preview_survives_one_support_loss(self):
        s=fixture();s['planning']['operations']['wt']['requires']=[claim_ref(s,'x')];p=prepare(s,['T'],9)
        t=copy.deepcopy(s);t['facts']['c']['value']=99;self.assertTrue(recheck(p,t)['valid']); t['facts']['b']['value']=99;self.assertFalse(recheck(p,t)['valid'])
    def test_retain_inputs_must_be_exact(self):
        s=fixture(); s['claims']['done']['contract']['inputs']=[]; s['planning']['operations']['dossier']['retain']=claim_ref(s,'done'); self.assertNotIn('dossier',plan(s,['T'],10)['retained'])
    def test_no_budget_plan_no_preview(self):
        self.assertRaises(ValueError,prepare,fixture(),['T','E','C'],1)
    def test_changed_goal_contract_rejected(self):
        s=fixture(); p=prepare(s,['T'],8); s['planning']['target_contracts']['T']='T:v2'; self.assertFalse(recheck(p,s)['valid'])
    def test_changed_operation_contract_rejected(self):
        s=fixture(); p=prepare(s,['T'],8); s['planning']['operations']['wt']['contract']='wt:v2'; self.assertFalse(recheck(p,s)['valid'])
    def test_multiple_individually_eligible_panels_not_joint(self):
        s=fixture(); s['planning']['model']['panels']=[['dossier','tech','test','wt','we'],['dossier','tech','price','wt','wc'],['dossier','test','price','we','wc']]; r=plan(s,['T','E','C'],50); self.assertIsNone(r['minimum_full_cost']); self.assertEqual(len(r['maximal_within_budget']),3)
    def test_revision_pin_is_identity_not_label(self):
        s=fixture(); t=copy.deepcopy(s); t['facts']['c']['revision']='r2'; t['facts']['a']['value']=99; self.assertEqual(project(t)['x']['status'],'HOLD')

if __name__=='__main__': unittest.main()
