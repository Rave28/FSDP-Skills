import copy, sys, unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from checkpoint_menu import evaluate
from dossier_contract import digest, seal
from test_dossier_itinerary import model, option, packet


def record_key(r): return [r['id'],r['revision'],r['source']]

def fixture():
    m=model()
    p=packet([option('attestation',[30,160])])
    q=packet([option('receipt',[30,160])])
    return {'logistics':m,'case_id':p['binding']['case_id'],'time_basis':p['binding']['time_basis'],'horizon':180,
      'filing_task':'file','preparation_tasks':['collect'],'world_ids':['A','B'],
      'prefixes':[{'id':'direct','stops':[],
       'worlds':[{'id':k,'observation':'same','expected':copy.deepcopy(x['binding']),'packet':x} for k,x in [('A',p),('B',q)]],
       'actions':[{'id':'hold','stops':[{'id':'visit','start':60}],'evidence':[]},
       *[{'id':k,'stops':[{'id':'visit','start':60},{'id':'file','start':100}], 'evidence':[record_key(x['options'][0]['selected'][0])]} for k,x in [('file-A',p),('file-B',q)]]]}]}

def run(d): return evaluate(d,digest(d))['prefixes'][0]
def row(d,i=0):return d['prefixes'][0]['worlds'][i]
def set_packet(w,p):w['packet']=p;w['expected']=copy.deepcopy(p['binding'])
def obs(d):return run(d)['cells']

class CheckpointTests(unittest.TestCase):
    def test_individual_filing_not_common(self):
        r=run(fixture());self.assertEqual(r['status'],'RECOVERY_POLICY');self.assertEqual(r['cells'][0]['common_filing'],[]);self.assertEqual(r['cells'][0]['common_safe'],['hold'])
    def test_discriminating_observation(self):
        d=fixture();d['prefixes'][0]['stops']=[{'id':'collect','start':40}];
        for w in d['prefixes'][0]['worlds']:
            p=w['packet'];p['binding']['cutoff']=50;p['binding']['input_sha256']=digest([w['id'],'new']);p['options'][0]['window'][0]=50;p['options'][0]['option_id']=digest({k:v for k,v in p['options'][0].items() if k!='option_id'});set_packet(w,seal(p));w['observation']=w['id']
        r=run(d);self.assertEqual(r['status'],'FILING_POLICY');self.assertEqual(r['filing_covered_worlds'],['A','B']);self.assertEqual(r['checkpoint']['now'],50);self.assertIn('collect',r['checkpoint']['completed'])
    def test_common_action_without_identification(self):
        d=fixture();set_packet(row(d,1),copy.deepcopy(row(d)['packet']));r=run(d);self.assertEqual(r['status'],'FILING_POLICY');self.assertEqual(r['cells'][0]['common_filing'],['file-A'])
    def test_partial_observation_with_safe_hold(self):
        d=fixture();set_packet(row(d,1),packet([],'ACK_UNKNOWN'));d['prefixes'][0]['stops']=[{'id':'collect','start':40}]
        for w in d['prefixes'][0]['worlds']:
            p=w['packet'];p['binding']['cutoff']=50
            for o in p['options']:
                o['window'][0]=50;o['option_id']=digest({k:v for k,v in o.items() if k!='option_id'})
            set_packet(w,seal(p));w['observation']=w['id']
        r=run(d);self.assertEqual(r['status'],'RECOVERY_POLICY');self.assertEqual(r['filing_covered_worlds'],['A'])
    def test_ack_unknown_rejects_filing(self):
        d=fixture();set_packet(row(d),packet([],'ACK_UNKNOWN'));self.assertEqual(run(d)['world_checks']['A']['file-A']['status'],'CASE_STATUS_REVIEW')
    def test_old_binding_even_resealed(self):
        d=fixture();w=row(d);w['packet']['binding']['input_sha256']='b'*64;w['packet']=seal(w['packet']);self.assertRaises(ValueError,run,d)
    def test_wrong_cutoff(self):
        d=fixture();d['prefixes'][0]['stops']=[{'id':'collect','start':40}];self.assertRaises(ValueError,run,d)
    def test_wrong_time_basis(self):
        d=fixture();d['time_basis']='other';self.assertRaises(ValueError,run,d)
    def test_wrong_intent_pin(self):self.assertRaises(ValueError,evaluate,fixture(),'b'*64)
    def test_observed_route_expires_during_filing(self):
        d=fixture();set_packet(row(d),packet([option('attestation',[30,105])]));self.assertEqual(run(d)['world_checks']['A']['file-A']['status'],'NO_SUPPORTED_DOSSIER')
    def test_exact_finish_boundary(self):
        d=fixture();set_packet(row(d),packet([option('attestation',[30,110])]));self.assertEqual(run(d)['world_checks']['A']['file-A']['status'],'FILING_PLAN')
    def test_planned_not_observed(self):
        d=fixture();set_packet(row(d),packet([option('attestation',[30,160],'collect')]));self.assertEqual(run(d)['world_checks']['A']['file-A']['status'],'ACQUISITION_PENDING')
    def test_same_id_wrong_revision(self):
        d=fixture();d['prefixes'][0]['actions'][1]['evidence'][0][1]='r9';self.assertEqual(run(d)['world_checks']['A']['file-A']['status'],'NO_SUPPORTED_DOSSIER')
    def test_preserve_protected_visit(self):
        d=fixture();d['prefixes'][0]['actions'][0]['stops']=[];r=run(d);self.assertEqual(r['status'],'NO_COMMON_SAFE_PLAN');self.assertEqual(r['world_checks']['A']['hold']['status'],'MISSING_COMMITMENT')
    def test_uncertain_occupancy_also_protected(self):
        d=fixture();d['logistics']['tasks'][1]['kind']='uncertain';d['prefixes'][0]['actions'][0]['stops']=[];self.assertEqual(run(d)['status'],'NO_COMMON_SAFE_PLAN')
    def test_fixed_protected_start(self):
        d=fixture();d['prefixes'][0]['actions'][0]['stops'][0]['start']=61;self.assertEqual(run(d)['world_checks']['A']['hold']['status'],'SCHEDULE_EXCLUDED')
    def test_missing_leg_is_not_free(self):
        d=fixture();d['logistics']['travel']=[r for r in d['logistics']['travel'] if not (r['from']=='library' and r['to']=='desk')];self.assertEqual(run(d)['world_checks']['A']['hold']['status'],'SCHEDULE_UNRESOLVED')
    def test_cannot_omit_filing_dependent_commitment(self):
        d=fixture();d['logistics']['tasks'].append(dict(id='afterfile',kind='required',location='office',duration=5,window=[110,140],fixed=None,after=['file']));d['prefixes'][0]['actions'][0]['stops'].append(dict(id='afterfile',start=110));self.assertEqual(run(d)['world_checks']['A']['hold']['status'],'MISSING_DEPENDENCY')
    def test_no_filing_before_observation(self):
        d=fixture();d['prefixes'][0]['stops']=[{'id':'file','start':100}];self.assertRaises(ValueError,run,d)
    def test_world_catalog_complete(self):
        d=fixture();d['prefixes'][0]['worlds'].pop();self.assertRaises(ValueError,run,d)
    def test_no_free_observation_at_empty_prefix(self):
        d=fixture();row(d,1)['observation']='B';self.assertRaises(ValueError,run,d)
    def test_no_empty_worlds(self):
        d=fixture();d['world_ids']=[];self.assertRaises(ValueError,run,d)
    def test_duplicate_action_identity(self):
        d=fixture();d['prefixes'][0]['actions'][1]['id']='hold';self.assertRaises(ValueError,run,d)
    def test_no_mutation(self):
        d=fixture();b=copy.deepcopy(d);run(d);self.assertEqual(d,b)
    def test_scope(self):
        r=evaluate(fixture(),digest(fixture()));self.assertEqual(r['execution'],'PLAN_ONLY');self.assertEqual(r['submission'],'NOT_PERFORMED')

class JointMenuTests(unittest.TestCase):
    def test_pairwise_intersection_is_not_joint(self):
        d=fixture();d['world_ids'].append('C');p=d['prefixes'][0]
        opts={k:option(k,[30,160]) for k in 'abc'};expected=copy.deepcopy(p['worlds'][0]['expected'])
        p['worlds']=[dict(id=w,observation='same',expected=copy.deepcopy(expected),packet=packet([opts[k] for k in allowed])) for w,allowed in [('A','ab'),('B','bc'),('C','ac')]]
        p['actions']=[dict(id=k,stops=[dict(id='visit',start=60),dict(id='file',start=100)],evidence=[record_key(opts[k]['selected'][0])]) for k in 'abc']
        r=run(d);menus=[set(v) for v in r['cells'][0]['individual_safe'].values()];self.assertTrue(all(menus[i]&menus[j] for i in range(3) for j in range(i+1,3)));self.assertEqual(r['status'],'NO_COMMON_SAFE_PLAN')
    def test_no_unsupported_prefix_as_policy(self):
        d=fixture();p=d['prefixes'][0];p['stops']=[dict(id='collect',start=50)]
        for w in p['worlds']:
            t=w['packet'];t['binding']['cutoff']=60
            for o in t['options']:
                o['window'][0]=60;o['option_id']=digest({k:v for k,v in o.items() if k!='option_id'})
            set_packet(w,seal(t))
        r=run(d);self.assertEqual(r['status'],'PREFIX_SCHEDULE_EXCLUDED');self.assertFalse(r['filing_covered_worlds']);self.assertIsNone(r['cells'][0]['selected_proposal'])
    def test_no_partial_selection_as_global_policy(self):
        d=fixture();p=d['prefixes'][0];p['stops']=[dict(id='collect',start=40)];p['actions']=p['actions'][1:2]
        for w in p['worlds']:
            t=w['packet'];t['binding']['cutoff']=50
            for o in t['options']:
                o['window'][0]=50;o['option_id']=digest({k:v for k,v in o.items() if k!='option_id'})
            set_packet(w,seal(t));w['observation']=w['id']
        r=run(d);self.assertEqual(r['status'],'NO_COMMON_SAFE_PLAN');self.assertEqual(r['cells'][0]['common_filing'],['file-A']);self.assertTrue(all(c['selected_proposal'] is None for c in r['cells']))

if __name__=='__main__':unittest.main()
