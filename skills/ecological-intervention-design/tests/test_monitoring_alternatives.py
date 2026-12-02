import copy,sys,unittest
from pathlib import Path
from fractions import Fraction
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from monitoring_alternatives import evaluate, radius, sha

T='2026-01-01T10:00:00Z'
C='2026-01-01T10:10:00Z'
D='2026-01-01T11:00:00Z'

def base():
    st={'id':'S','revision':'1','crs':'LOCAL_MM:test','quantity':'depth','support_kind':'POINT_ZONE','bounds_mm':[10,0,40,40]}
    v={'id':'V','station_id':'S','start':T,'end':D}
    cfg={'id':'cfg','binding':{'datum_id':'source-datum','serial':'demo'},'quantity':'depth','unit':'mm','required_error_terms':['reading'],'max_setup_age_seconds':3600}
    cal={'id':'cal','binding':cfg['binding'],'quantity':'depth','unit':'mm','status':'ADMITTED','evidence_kind':'SYNTHETIC','source':'example','established_at':T,'available_at':T,'valid_from':T,'valid_until':D,'scale':1,'offset':0,'raw_range':[0,100],'hard_errors':{'reading':1}}
    target={'id':'B','crs':st['crs'],'point_mm':[0,0],'at':T,'datum_id':'target-datum','quantity':'depth','unit':'mm','relation':'<=','threshold':20,'max_radius':4}
    bridge={'id':'link','target_id':'B','target_sha256':sha(target),'station_id':'S','station_sha256':sha(st),'source_datum_id':'source-datum','configuration_sha256':sha(cfg),'spatial_rate':'1/10','temporal_rate':'1/600','datum_radius':0,'valid_from':T,'valid_until':D,'available_at':T,'status':'ADMITTED','evidence_kind':'SYNTHETIC','source':'declared local bound'}
    o={'id':'offer','visit_id':'V','configuration_id':'cfg','calibration_id':'cal','point_mm':[20,10],'location_error_mm':[0,0],'start':C,'end':'2026-01-01T10:20:00Z','observed_at':C,'available_at':'2026-01-01T10:20:00Z','offer_known_at':T,'availability':'OFFERED','source':'reserved crew block'}
    # 1+3+1=5; too wide for the initial target.
    plan={'plan_id':'test','revision':'1','stations':[st],'visits':[v]};policy={'policy_id':'test','revision':'1','configurations':[cfg]}
    x={'spec':{'id':'test','revision':'1','evidence_kind':'SYNTHETIC','deadline':D,'targets':[target],'bridges':[bridge],'required_direct_visits':[],'options':[o]},'plan':plan,'policy':policy,'calibrations':[cal],'records':[],'cutoff':C}
    x['measurement_receipt']={'policy_sha256':sha(policy),'calibration_set_sha256':sha([cal]),'record_set_sha256':sha([]),'cutoff':C,'records':[]}
    x['coverage_receipt']={'plan_sha256':sha(plan),'record_set_sha256':sha([]),'cutoff':C,'visits':[{'visit_id':'V','station_id':'S','quantity':'depth','support_sha256':sha(st),'status':'OPEN_UNFILLED','matches':[]}]}
    return x

def set_target(x,**changes):
    t=x['spec']['targets'][0];t.update(changes);x['spec']['bridges'][0]['target_sha256']=sha(t)

def row(x,reading=10):
    s=x['plan']['stations'][0]; cfg=x['policy']['configurations'][0]
    r={'observation_id':'obs','event_id':'event','visit_id':'V','station_id':'S','support_sha256':sha(s),'support_revision':'1','crs':s['crs'],'support_kind':'POINT_ZONE','quantity':'depth','unit':'mm','configuration_id':'cfg','calibration_id':'cal','binding':cfg['binding'],'evidence_kind':'SYNTHETIC','point_mm':[20,10],'location_error_mm':[0,0],'observed_at':C,'result_at':C,'available_at':C,'reading':reading,'source':'fictional','setup_check':{'status':'PASS','binding':cfg['binding'],'checked_at':T,'available_at':T,'source':'fictional','evidence_kind':'SYNTHETIC'}}
    m={'observation_id':'obs','event_id':'event','record_sha256':sha(r),'configuration_id':'cfg','calibration_id':'cal','calibration_sha256':sha(x['calibrations'][0]),'quantity':'depth','unit':'mm','evidence_kind':'SYNTHETIC','status':'ADMITTED_CONDITIONAL','interval':[str(reading-1),str(reading+1)],'observed_at':C}
    x['records']=[r];x['measurement_receipt']['records']=[m];x['coverage_receipt']['visits'][0].update(status='COVERED',matches=[{'observation_id':'obs','event_id':'event','record_sha256':sha(r)}]);
    for k in ['measurement_receipt','coverage_receipt']:x[k]['record_set_sha256']=sha(x['records'])
    return x

class MonitorAlternatives(unittest.TestCase):
    def test_spatial_temporal_and_datum_radius(self):
        x=base();self.assertEqual(radius(x['spec']['targets'][0],x['spec']['bridges'][0],[20,10],[2,3],C,1),Fraction(11,2))
    def test_too_wide_offer_is_not_target_coverage(self):
        r=evaluate(base());self.assertEqual(r['plans'][0]['obligations'],[])
    def test_offer_within_radius_is_planned_not_observed(self):
        x=base();set_target(x,max_radius=5);r=evaluate(x);self.assertEqual(r['targets'][0]['guard_status'],'NO_ADMITTED_EVIDENCE');self.assertEqual(r['plans'][0]['obligations'],['target:B']);self.assertEqual(r['plans'][0]['options'],['offer'])
    def test_close_station_without_bridge_cannot_cover(self):
        x=base();set_target(x,max_radius=10);x['spec']['bridges']=[];self.assertEqual(evaluate(x)['plans'][0]['obligations'],[])
    def test_future_bridge_is_not_known(self):
        x=base();set_target(x,max_radius=10);x['spec']['bridges'][0]['available_at']=D;self.assertEqual(evaluate(x)['plans'][0]['obligations'],[])
    def test_stale_bridge_support_is_not_eligible(self):
        x=base();set_target(x,max_radius=10);x['spec']['bridges'][0]['station_sha256']='0'*64;self.assertEqual(evaluate(x)['plans'][0]['obligations'],[])
    def test_wrong_datum_is_not_eligible(self):
        x=base();set_target(x,max_radius=10);x['spec']['bridges'][0]['source_datum_id']='wrong';self.assertEqual(evaluate(x)['plans'][0]['obligations'],[])
    def test_unknown_availability_is_not_offer(self):
        x=base();set_target(x,max_radius=10);x['spec']['options'][0]['availability']='UNVERIFIED';self.assertEqual(evaluate(x)['plans'][0]['obligations'],[])
    def test_result_after_deadline_not_coverage(self):
        x=base();set_target(x,max_radius=10);x['spec']['options'][0]['available_at']='2026-01-01T11:01:00Z';self.assertEqual(evaluate(x)['plans'][0]['obligations'],[])
    def test_calibration_expiry_half_open(self):
        x=base();set_target(x,max_radius=10);x['calibrations'][0]['valid_until']=C;x['measurement_receipt']['calibration_set_sha256']=sha(x['calibrations']);self.assertEqual(evaluate(x)['plans'][0]['obligations'],[])
    def test_planned_direct_visit_separate_from_target(self):
        x=base();x['spec']['required_direct_visits']=[{'visit_id':'V','configuration_id':'cfg','unit':'mm'}];r=evaluate(x);self.assertEqual(r['plans'][0]['obligations'],['visit:V']);self.assertEqual(r['satisfied_obligations'],[])
    def test_observed_interval_proves_guard(self):
        x=row(base());set_target(x,max_radius=5);r=evaluate(x);self.assertEqual(r['targets'][0]['interval'],['5','15']);self.assertEqual(r['targets'][0]['guard_status'],'SATISFIED_CONDITIONAL');self.assertIn('target:B',r['satisfied_obligations'])
    def test_crossing_threshold_is_not_clear(self):
        x=row(base(),20);set_target(x,max_radius=5);r=evaluate(x);self.assertEqual(r['targets'][0]['guard_status'],'UNRESOLVED_THRESHOLD');self.assertIn('target:B',r['satisfied_obligations'])
    def test_certain_breach(self):
        x=row(base(),26);set_target(x,max_radius=5);self.assertEqual(evaluate(x)['targets'][0]['guard_status'],'BREACH_CONDITIONAL')
    def test_stale_receipt_is_rejected(self):
        x=row(base());x['records'][0]['reading']=99
        with self.assertRaises(ValueError):evaluate(x)
    def test_mismatched_record_receipt_not_admitted(self):
        x=row(base());x['measurement_receipt']['records'][0]['record_sha256']='0'*64
        with self.assertRaises(ValueError):evaluate(x)
    def test_missing_measurement_does_not_satisfy_direct(self):
        x=row(base());x['spec']['required_direct_visits']=[{'visit_id':'V','configuration_id':'cfg','unit':'mm'}];x['measurement_receipt']['records'][0]['status']='HELD';r=evaluate(x);self.assertNotIn('visit:V',r['satisfied_obligations']);self.assertEqual(r['targets'][0]['guard_status'],'NO_ADMITTED_EVIDENCE')
    def test_prior_record_reused_no_extra_visit(self):
        x=row(base());set_target(x,max_radius=5);x['spec']['required_direct_visits']=[{'visit_id':'V','configuration_id':'cfg','unit':'mm'}];r=evaluate(x);self.assertEqual(r['satisfied_obligations'],['target:B','visit:V']);self.assertEqual(r['plans'][0]['options'],[])
    def test_duplicate_option_rejected(self):
        x=base();x['spec']['options'].append(copy.deepcopy(x['spec']['options'][0]));
        with self.assertRaises(ValueError):evaluate(x)
    def test_negative_bridge_bound_rejected(self):
        x=base();x['spec']['bridges'][0]['spatial_rate']=-1
        with self.assertRaises(ValueError):evaluate(x)

    def test_direct_requires_exact_configuration(self):
        x=row(base()); p=copy.deepcopy(x['policy']['configurations'][0]);p['id']='other';x['policy']['configurations'].append(p);x['measurement_receipt']['policy_sha256']=sha(x['policy']);x['spec']['required_direct_visits']=[{'visit_id':'V','configuration_id':'other','unit':'mm'}]
        self.assertNotIn('visit:V',evaluate(x)['satisfied_obligations'])
    def test_prospective_direct_requires_exact_configuration(self):
        x=base(); p=copy.deepcopy(x['policy']['configurations'][0]);p['id']='other';x['policy']['configurations'].append(p);x['measurement_receipt']['policy_sha256']=sha(x['policy']);x['spec']['required_direct_visits']=[{'visit_id':'V','configuration_id':'other','unit':'mm'}]
        self.assertNotIn('visit:V',evaluate(x)['plans'][0]['obligations'])
    def test_missing_source_datum_rejected(self):
        x=base();set_target(x,max_radius=10);x['spec']['bridges'][0]['source_datum_id']=None;x['policy']['configurations'][0]['binding'].pop('datum_id');x['calibrations'][0]['binding']=x['policy']['configurations'][0]['binding'];x['measurement_receipt']['policy_sha256']=sha(x['policy']);x['measurement_receipt']['calibration_set_sha256']=sha(x['calibrations'])
        with self.assertRaises(ValueError):evaluate(x)
    def test_expired_bridge_not_used(self):
        x=base();set_target(x,max_radius=10);x['spec']['bridges'][0]['valid_until']=C
        self.assertEqual(evaluate(x)['plans'][0]['obligations'],[])
    def test_late_offer_notice_held(self):
        x=base();set_target(x,max_radius=10);x['spec']['options'][0]['offer_known_at']=D
        self.assertEqual(evaluate(x)['plans'][0]['obligations'],[])
    def test_position_uncertainty_outside_support_held(self):
        x=base();set_target(x,max_radius=10);x['spec']['options'][0]['location_error_mm']=[11,0]
        self.assertEqual(evaluate(x)['plans'][0]['obligations'],[])
    def test_held_calibration_invalidated(self):
        x=base();set_target(x,max_radius=10);x['calibrations'][0].update(invalidated_at=T,invalidation_available_at=C);x['measurement_receipt']['calibration_set_sha256']=sha(x['calibrations'])
        self.assertEqual(evaluate(x)['plans'][0]['obligations'],[])
    def test_guard_equality_is_satisfied(self):
        x=row(base(),15);set_target(x,max_radius=5);self.assertEqual(evaluate(x)['targets'][0]['guard_status'],'SATISFIED_CONDITIONAL')
    def test_ge_guard(self):
        x=row(base(),25);set_target(x,relation='>=',max_radius=5);self.assertEqual(evaluate(x)['targets'][0]['guard_status'],'SATISFIED_CONDITIONAL')
    def test_bridge_revision_cannot_be_resigned_by_target_change(self):
        x=row(base());x['spec']['targets'][0]['at']='2026-01-01T10:01:00Z';self.assertEqual(evaluate(x)['targets'][0]['guard_status'],'NO_ADMITTED_EVIDENCE')
    def test_same_visit_not_scheduled_twice(self):
        from monitoring_alternatives import frontier
        a=dict(id='a',visit_id='V',start=T,end=C,obligations=['target:A']);b=dict(id='b',visit_id='V',start=C,end=D,obligations=['target:B'])
        self.assertEqual({tuple(p['obligations']) for p in frontier([a,b],[])},{('target:A',),('target:B',)})
    def test_shared_crew_conflict_preserves_both_alternatives(self):
        from monitoring_alternatives import frontier
        a=dict(id='a',visit_id='V1',start=T,end=C,obligations=['target:A']);b=dict(id='b',visit_id='V2',start=T,end=C,obligations=['target:B'])
        self.assertEqual({tuple(p['obligations']) for p in frontier([a,b],['visit:protected'])},{('target:A','visit:protected'),('target:B','visit:protected')})
    def test_disjoint_blocks_are_jointly_covered(self):
        from monitoring_alternatives import frontier
        a=dict(id='a',visit_id='V1',start=T,end=C,obligations=['target:A']);b=dict(id='b',visit_id='V2',start=C,end=D,obligations=['target:B'])
        self.assertEqual(frontier([a,b],[]),[{'obligations':['target:A','target:B'],'options':['a','b']}])

    def test_bridge_invalidated_by_changed_configuration(self):
        x=base();set_target(x,max_radius=10);x['policy']['configurations'][0]['max_setup_age_seconds']=1800;x['measurement_receipt']['policy_sha256']=sha(x['policy']);self.assertEqual(evaluate(x)['plans'][0]['obligations'],[])
