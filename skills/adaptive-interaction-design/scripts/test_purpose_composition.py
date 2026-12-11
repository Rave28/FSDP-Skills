import copy, json, hashlib, unittest
from pathlib import Path
import role_workfront as wf
import role_workbench as rw
import purpose_composition as pc
ROOT=Path(__file__).resolve().parents[1]

def fixture():
    role=json.loads((ROOT/'references/evidence-role-example.json').read_text())
    # Preserve the supplied role example's semantic exposure contract; normalize
    # its opaque revision tokens to SHA-256 and bind explicit item offers.
    evidence=role['evidence']
    for k,v in evidence.items():
        old=v['revision']; new=hashlib.sha256((k+':'+old).encode()).hexdigest(); v['revision']=new
        for spec in role['roles'].values():
            if spec['eligible'].get(k)==old: spec['eligible'][k]=new
    records={k:{'pin':v['revision'],'groups':v['roots']} for k,v in evidence.items()}
    items={k:{'pin':v['revision'],'state':{'held':'verified','offered':'prospective','unavailable':'unavailable'}[v['state']],
              'cost':0 if v['state']=='held' else 3,'source':'reviewed fixture '+k} for k,v in evidence.items()}
    goals={}; ids=[]
    import itertools
    for g,s in role['roles'].items():
        routes=[]
        for ks in itertools.combinations(sorted(s['eligible']),s['quota']):
            if not all(k in records for k in ks):continue
            r=g+':'+','.join(ks);ids.append(r)
            refs=[{'id':k,'pin':records[k]['pin']} for k in ks]
            routes.append({'id':r,'contract':'explicit sufficient role route','items':copy.deepcopy(refs),'records':refs,
                           'lineage_complete':True,'cost':0,'effects':[]})
        goals[g]={'contract':'role '+g,'routes':routes}
    m={'schema':1,'scope':{'project':'aid','workspace':'fixture','goal':'coupled roles'},'branch':'test','basis':'scenario',
       'unit':'cost units','complete_menu':True,'items':items,'records':records,'goals':goals,'joint_panels':[ids],
       'separations':[],'effects':{'prior':{'identity':'prior effect','status':'unknown'}}}
    return m,role,{k:k for k in records}

class JointTests(unittest.TestCase):
    def test_history_and_joint_exposure(self):
        m,c,b=fixture(); active=['analysis','reserve']; r=pc.analyze(m,c,b,active,0)
        self.assertEqual(r['status'],'DECLARED_PLAN_VIEW'); self.assertTrue(r['workfront']['phases']['ready']['full_within_budget'])
        self.assertEqual(r['workfront']['unresolved_effects'],['prior'])
        ready=r['workfront']['phases']['ready']['optimal_full_plans'][0]['routes']
        self.assertTrue(any('sealed-B' in k for k in ready));self.assertFalse(any('summary-A' in k for k in ready))
        c['as_of']+=1;c['history'].append({'evidence_id':'sealed-B','roots':c['evidence']['sealed-B']['roots'],'tag':c['roles']['reserve']['blocked_tags'][0],'at':c['as_of']})
        r=pc.analyze(m,c,b,active,2); self.assertIsNone(r['workfront']['phases']['ready']['minimum_full_cost']);self.assertEqual(r['workfront']['phases']['prospective']['minimum_full_cost'],3);self.assertFalse(r['workfront']['phases']['prospective']['full_within_budget'])
    def test_protected_role_not_silently_removed(self):
        m,c,b=fixture();c['locked']['reserve']=['sealed-B'];r=pc.analyze(m,c,b,['analysis'],9);self.assertEqual(r['status'],'HOLD_PROTECTED_ROLE')
    def test_coupled_lock_and_budget(self):
        m,c,b=fixture();c['locked']['reserve']=['sealed-B'];r=pc.analyze(m,c,b,['analysis','reserve'],0);self.assertTrue(all('reserve' in x['goals'] for x in r['workfront']['phases']['ready']['maximal_within_budget']))
    def test_incomplete_history_not_infeasible(self):
        m,c,b=fixture();c['history_complete']=False;self.assertEqual(pc.analyze(m,c,b,['analysis','reserve'],9)['status'],'HOLD_HISTORY_INCOMPLETE')
    def test_prospective_cannot_appear_ready(self):
        m,c,b=fixture();m['items']['offered-C']['state']='verified';m['items']['offered-C']['cost']=0
        r=pc.analyze(m,c,b,['analysis','reserve'],9);self.assertEqual(r['status'],'HOLD_BINDING')
    def test_preview_rechecks_current_history_without_reoptimization(self):
        m,c,b=fixture();active=['analysis','reserve'];a=pc.analyze(m,c,b,active,9);ids=a['workfront']['phases']['ready']['optimal_full_plans'][0]['routes'];p=pc.prepare(m,c,b,active,9,'ready',ids)
        other=copy.deepcopy(c);other['as_of']+=1;other['history'].append({'evidence_id':'sealed-B','roots':other['evidence']['sealed-B']['roots'],'tag':'nonblocking','at':other['as_of']})
        self.assertTrue(pc.receive(p,p,m,other,b,active,0,m['unit'])['valid'])
        other['history'][-1]['tag']=c['roles']['reserve']['blocked_tags'][0];self.assertFalse(pc.receive(p,p,m,other,b,active,9,m['unit'])['valid'])
    def test_preview_changed_contract_and_intent(self):
        m,c,b=fixture();active=['analysis','reserve'];ids=pc.analyze(m,c,b,active,9)['workfront']['phases']['ready']['optimal_full_plans'][0]['routes'];p=pc.prepare(m,c,b,active,9,'ready',ids)
        self.assertFalse(pc.receive(p,p,m,c,b,['analysis'],9,m['unit'])['valid']);c['contract_id']+='-changed';self.assertFalse(pc.receive(p,p,m,c,b,active,9,m['unit'])['valid'])
    def test_no_new_joint_menu_inferred(self):
        m,c,b=fixture();m['joint_panels']=[[r['id']] for g in m['goals'].values() for r in g['routes']];a=pc.analyze(m,c,b,['analysis','reserve'],9);self.assertIsNone(a['workfront']['phases']['prospective']['minimum_full_cost'])
    def test_unresolved_effects_visible_even_if_role_hold(self):
        m,c,b=fixture();c['history_complete']=False
        self.assertEqual(pc.analyze(m,c,b,['analysis','reserve'],9)['unresolved_effects'],['prior'])
        c['history_complete']=True;active=['analysis','reserve'];ids=pc.analyze(m,c,b,active,9)['workfront']['phases']['ready']['optimal_full_plans'][0]['routes'];p=pc.prepare(m,c,b,active,9,'ready',ids)
        c['history_complete']=False
        self.assertEqual(pc.receive(p,p,m,c,b,active,9,m['unit'])['unresolved_effects'],['prior'])
