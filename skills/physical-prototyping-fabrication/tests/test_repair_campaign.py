import copy, json, sys, unittest
from pathlib import Path
R=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(R/'scripts'))
from repair_campaign import solve
from build_packet import compile_plan,sha
D=json.loads((R/'examples/repair-campaign.json').read_text())

def case(): return copy.deepcopy(D)
def leaves(tree):
    if tree['action']=='stop': return [tree]
    return [x for b in tree['branches'] for x in leaves(b['next'])]
class Campaign(unittest.TestCase):
    def test_adaptive_spare_allocation(self):
        r=solve(case()); self.assertEqual(r['guaranteed_ready'],3); self.assertEqual(r['earliest_finish_tick'],5)
        self.assertEqual(r['policy']['action'],'inspect/A/scale-check')
        self.assertTrue(all(len(x['ready_kits'])==3 for x in leaves(r['policy'])))
    def test_fixed_assignment(self):
        for k in ('A','B'):
            d=case(); d['spares'][0]['kits']=[k]; self.assertEqual(solve(d)['guaranteed_ready'],2)
    def test_protected_kit(self):
        r=solve(case()); self.assertTrue(all('C' in x['ready_kits'] and x['installed']['C']==D['kits'][2]['installed'] for x in leaves(r['policy'])))
    def test_delayed_receipt(self):
        d=case();d['received_now']=[]
        for w in d['worlds']:w['arrivals']['S1']=2
        r=solve(d);self.assertEqual((r['guaranteed_ready'],r['earliest_finish_tick']),(3,5))
    def test_missing_stock(self):
        d=case();d['received_now']=[]
        for w in d['worlds']:w['arrivals']['S1']=None
        self.assertEqual(solve(d)['guaranteed_ready'],2)
    def test_too_short(self):
        d=case();d['horizon']=4;self.assertEqual(solve(d)['guaranteed_ready'],2)
    def test_future_receipt_not_current_stock(self):
        d=case();d['worlds'][1]['arrivals']['S1']=2;d['received_now']=None;r=solve(d)
        self.assertEqual(r['policy']['action'],'observe-stock');self.assertEqual(r['guaranteed_ready'],3)
    def test_stock_observation_filters(self):
        d=case();d['worlds'][1]['arrivals']['S1']=2;d['received_now']=[];r=solve(d)
        self.assertEqual(r['compatible_worlds'],['B-fault'])
    def test_history_retained(self):
        d=case();d['history']=[{'received':['S1'],'action':'inspect/A/scale-check','report':'FAIL'},{'received':['S1'],'action':'replace/A/scale/S1','report':None}]
        r=solve(d);self.assertEqual(r['state_now']['tick'],3);self.assertEqual(r['compatible_worlds'],['A-fault']);self.assertEqual(r['state_now']['installed']['A']['scale'],'S1');self.assertEqual(r['state_now']['checks']['A/scale-check'],'UNTESTED');self.assertEqual(r['state_now']['checks']['A/tag-check'],'PASS');self.assertEqual(r['state_now']['available_spares'],[]);self.assertEqual(r['guaranteed_ready'],3)
    def test_missing_recheck_never_verified(self):
        d=case();d['history']=[{'received':['S1'],'action':'replace/A/scale/S1','report':None}];d['horizon']=2;r=solve(d);self.assertEqual(r['state_now']['checks']['A/scale-check'],'UNTESTED');self.assertEqual(r['guaranteed_ready'],1)
    def test_no_double_consume(self):
        d=case();d['history']=[{'received':['S1'],'action':'replace/A/scale/S1','report':None},{'received':['S1'],'action':'replace/B/scale/S1','report':None}];self.assertRaises(ValueError,solve,d)
    def test_inconsistent_report(self):
        d=case();d['worlds']=d['worlds'][:1];d['history']=[{'received':['S1'],'action':'inspect/A/scale-check','report':'PASS'}];self.assertRaises(ValueError,solve,d)
    def test_history_future_spare(self):
        d=case();d['received_now']=[]
        for w in d['worlds']:w['arrivals']['S1']=2
        d['history']=[{'received':[],'action':'replace/A/scale/S1','report':None}];self.assertRaises(ValueError,solve,d)
    def test_protected_evidence_required(self):
        d=case();d['initial_evidence']=d['initial_evidence'][1:];self.assertRaises(ValueError,solve,d)
    def test_wrong_initial_binding(self):
        d=case();d['initial_evidence'][0]['binding']='0'*64;self.assertRaises(ValueError,solve,d)
    def test_incompatible_spare(self):
        d=case();d['spares'][0]['part_signature']='0'*64;self.assertRaises(ValueError,solve,d)
    def test_tool_unavailable(self):
        d=case();d['access']['tools']=[];r=solve(d);self.assertEqual(r['guaranteed_ready'],2);self.assertEqual(r['recipes'],{})
    def test_both_faults(self):
        d=case();d['worlds'][0]['bad_serials'].append('B-scale');self.assertEqual(solve(d)['guaranteed_ready'],2)
    def test_spare_failure(self):
        d=case();d['worlds'][0]['bad_serials'].append('S1');self.assertEqual(solve(d)['guaranteed_ready'],2)
    def test_inconclusive_measurement_not_pass(self):
        d=case();d['worlds'][0]['inconclusive_checks']=['A/scale-check'];self.assertEqual(solve(d)['guaranteed_ready'],2)
    def test_duplicate_serial(self):
        d=case();d['kits'][1]['installed']['scale']='A-scale';self.assertRaises(ValueError,solve,d)
    def test_unknown_field(self):
        d=case();d['approve']=True;self.assertRaises(ValueError,solve,d)
    def test_search_limit(self):
        d=case();d['max_states']=1;r=solve(d);self.assertEqual(r['status'],'SEARCH_LIMIT');self.assertNotIn('guaranteed_ready',r)
    def test_temporary_disassembly_invalidates_unchanged_serial(self):
        d=case();d['kits'][0]['protect']=[]
        for op in d['access']['operations']:
            if op['part']=='scale':op['absent']=['tag']
        d['horizon']=6;d['history']=[{'received':['S1'],'action':'replace/A/scale/S1','report':None}]
        r=solve(d);self.assertEqual(r['state_now']['tick'],4);self.assertEqual(r['state_now']['installed']['A']['tag'],'A-tag');self.assertEqual(r['state_now']['checks']['A/tag-check'],'UNTESTED');self.assertEqual(r['state_now']['disturbance_epochs']['A']['tag'],1)
        self.assertNotEqual(r['state_now']['check_bindings']['A/tag-check'],next(e['binding'] for e in d['initial_evidence'] if e['kit']=='A'))
    def test_protected_access_blocks_shared_spare(self):
        d=case()
        for op in d['access']['operations']:
            if op['part']=='scale':op['absent']=['tag']
        r=solve(d);self.assertEqual(r['recipes'],{});self.assertEqual(r['guaranteed_ready'],2)
    def test_no_spares(self):
        d=case();d['spares']=[];d['received_now']=[]
        for w in d['worlds']:w['arrivals']={}
        self.assertEqual(solve(d)['guaranteed_ready'],2)
    def test_future_history_not_observed_current_stock(self):
        d=case();d['history']=[{'received':['S1'],'action':'inspect/A/scale-check','report':'FAIL'}];d['received_now']=None;self.assertRaises(ValueError,solve,d)
    def test_malformed_history_noninspection_report(self):
        d=case();d['history']=[{'received':['S1'],'action':'replace/A/scale/S1','report':'PASS'}];self.assertRaises(ValueError,solve,d)
    def test_initial_failed_check_filters_worlds(self):
        d=case();m=compile_plan(d['design']);deps=m['checks']['scale-check']['depends_on'];ins=d['kits'][0]['installed'];b=sha({'signature':m['checks']['scale-check']['signature'],'serials':{p:ins[p] for p in deps},'epochs':{p:0 for p in deps}})
        d['initial_evidence'].append({'id':'A-fail','kit':'A','check':'scale-check','binding':b,'result':'FAIL','source':'synthetic current check'});r=solve(d);self.assertEqual(r['compatible_worlds'],['A-fault']);self.assertEqual(r['earliest_finish_tick'],4)
    def test_opportunity_beyond_guaranteed_floor(self):
        d=case();d['worlds'][0]['arrivals']['S1']=None;d['received_now']=None;d['explore_opportunity']=True
        r=solve(d);self.assertEqual(r['guaranteed_ready'],2);a=r['opportunity'];self.assertEqual(a['status'],'EXACT_ALTERNATIVE');self.assertEqual(a['guaranteed_ready'],2);self.assertEqual(a['possible_ready'],3)
        outcomes=[len(x['ready_kits']) for x in leaves(a['policy'])];self.assertEqual((min(outcomes),max(outcomes)),(2,3))
    def test_opportunity_not_forced_when_no_gain(self):
        d=case();d['explore_opportunity']=True;r=solve(d);self.assertEqual(r['opportunity']['status'],'NO_ADDITIONAL_READINESS_FOUND')
if __name__=='__main__':unittest.main()
