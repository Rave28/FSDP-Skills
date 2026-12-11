import copy, hashlib, unittest
import consumer_projection as cp

def fixture():
    h=lambda x:hashlib.sha256(x.encode()).hexdigest()
    return {'schema':1,'source':{'family':'modeled overlaps','revision':h('r1')},'scalar':'longest connected overlap','unit':'seconds','maximum':12,
            'rows':{'a':{'semantic_pin':h('a'), 'bounds':[2,6],'support_pin':h('proof-a')},'b':{'semantic_pin':h('b'),'bounds':[6,6],'support_pin':h('proof-b')},'c':{'semantic_pin':h('c'),'bounds':[0,2],'support_pin':h('proof-c')}},
            'targets':{'long':{'scalar':'longest connected overlap','unit':'seconds','ranges':[[5,12]]},'band':{'scalar':'longest connected overlap','unit':'seconds','ranges':[[3,5]]},'whole':{'scalar':'longest connected overlap','unit':'seconds','ranges':[[0,12]]}}}

class ConsumerTests(unittest.TestCase):
    def test_unknown_distinct_from_false_and_shared_requests(self):
        c=fixture();r=cp.project(c,['long','band']);self.assertEqual(r['results']['long']['states'],{'a':'UNKNOWN','b':'PROVED_TRUE','c':'PROVED_FALSE'});self.assertEqual(len(r['requests']),1);self.assertEqual(r['requests'][0]['targets'],['band','long'])
    def test_wrong_consumer(self):
        c=fixture();c['targets']['long']['scalar']='total overlap';self.assertEqual(cp.project(c,['long'])['status'],'HOLD_CONSUMER_CONTRACT')
    def test_exact_direct_and_interval_union(self):
        c=fixture();c['targets']['whole']['ranges']=[[0,4],[5,12]];r=cp.project(c,['whole']);self.assertEqual(r['mode'],'DIRECT_SUFFICIENT');self.assertFalse(r['requests'])
    def test_nonconvex_shared_scalar(self):
        c=fixture();c['targets']['band']['ranges']=[[0,2],[6,12]];r=cp.project(c,['band']);self.assertEqual(r['results']['band']['states']['a'],'UNKNOWN')
    def test_invalid_bounds_hold(self):
        c=fixture();c['rows']['a']['bounds']=[6,2];self.assertEqual(cp.project(c,['long'])['status'],'HOLD_INVALID_INPUT')
    def test_optional_fek_matches_direct_and_budget(self):
        c=fixture();r=cp.project(c,['long','band'],use_fek=True,max_rows=0);self.assertEqual(r['mode'],'FEK_PLAN');self.assertEqual(r['requests'],[]);self.assertEqual(r['unresolved_rows'],1)
        r=cp.project(c,['long','band'],use_fek=True);self.assertEqual(r['requests'],cp.project(c,['long','band'])['requests']);self.assertEqual(r['results'],cp.project(c,['long','band'])['results'])
    def test_refine_preserves_old_case(self):
        c=fixture();old=copy.deepcopy(c);p=cp.project(c,['long','band']);req=p['requests'][0];r=cp.refine(c,p,{'a':{'semantic_pin':req['semantic_pin'],'value':5,'receipt_sha256':hashlib.sha256(b'read').hexdigest()}},['long','band']);self.assertEqual(r['status'],'REFINED_VIEW');self.assertEqual(r['view']['results']['long']['states']['a'],'PROVED_TRUE');self.assertEqual(c,old)
    def test_stale_or_inconsistent_refinement(self):
        c=fixture();p=cp.project(c,['long','band']);row=p['requests'][0];v={'a':{'semantic_pin':row['semantic_pin'],'value':7,'receipt_sha256':hashlib.sha256(b'read').hexdigest()}};self.assertEqual(cp.refine(c,p,v,['long','band'])['status'],'HOLD_INVALID_REFINEMENT');c['source']['revision']=hashlib.sha256(b'new').hexdigest();self.assertEqual(cp.refine(c,p,v,['long','band'])['status'],'HOLD_STALE_REQUEST')
    def test_all_integer_intervals_exact(self):
        c=fixture();c['targets']['band']['ranges']=[[0,2],[5,6],[9,12]]
        allowed={0,1,2,5,6,9,10,11,12}
        for l in range(13):
            for h in range(l,13):
                c['rows']['a']['bounds']=[l,h];s=cp.project(c,['band'])['results']['band']['states']['a'];world=set(range(l,h+1));self.assertEqual(s,'PROVED_TRUE' if world<=allowed else 'PROVED_FALSE' if not world&allowed else 'UNKNOWN')
    def test_rebind_only_currently_admitted_unchanged_support(self):
        old=fixture();new=copy.deepcopy(old);new['source']['revision']=hashlib.sha256(b'rev2').hexdigest()
        for r in new['rows'].values():r['bounds']=r['support_pin']=None
        new['rows']['b']['semantic_pin']=hashlib.sha256(b'changed').hexdigest()
        result=cp.rebind_bounds(old,new,{k:r['support_pin'] for k,r in old['rows'].items() if k!='c'})
        self.assertEqual(result['retained'],['a']);self.assertEqual(result['case']['rows']['a']['bounds'],[2,6]);self.assertIsNone(result['case']['rows']['b']['bounds']);self.assertIsNone(result['case']['rows']['c']['bounds']);self.assertIsNone(new['rows']['a']['bounds'])
    def test_rebind_wrong_scalar_and_conflicting_current(self):
        old=fixture();new=copy.deepcopy(old);new['scalar']='total';self.assertEqual(cp.rebind_bounds(old,new,{})['status'],'HOLD_CONSUMER_CONTRACT')
        new=copy.deepcopy(old);new['rows']['a']['bounds']=[7,8];new['rows']['a']['support_pin']=hashlib.sha256(b'fresh').hexdigest();self.assertEqual(cp.rebind_bounds(old,new,{'a':old['rows']['a']['support_pin']})['status'],'HOLD_SUPPORT_CONFLICT')
