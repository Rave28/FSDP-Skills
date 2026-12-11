import copy, itertools, unittest
from fractions import Fraction as F
from cognitive_workspace import fact_ref, claim_identity, project, fork, return_candidates
from guarded_support import preview as box_preview
from joint_guard import preview, vertices

def row(a,b,r,rel='<='):return {'coefficients':{'x':str(a),'y':str(b)},'rhs':str(r),'relation':rel}
def fixture():
    scope={'project':'p','workspace':'w','goal':'g'};binding='same-configuration'
    axes={'x':{'quantity':'x','unit':'V'},'y':{'quantity':'y','unit':'V'}}
    def fact(v):return {'value':v,'source':'fixture','revision':'1','status':'admitted','kind':'domain_premise','binding':binding}
    s={'schema':1,'scope':scope,'branch':'main','mode':'actual','parent':None,'facts':{'proof':fact('reviewed theorem'),'x':fact({**axes['x'],'lo':'0','hi':'2'}),'y':fact({**axes['y'],'lo':'0','hi':'2'}),'relation':fact({'axes':axes,'inequalities':[row(1,-1,0),row(-1,1,0)]})},'claims':{},'effects':{},'planning':{},'rules':[]}
    v={'scope':scope,'binding':binding,'assertion':{'contract':'difference bound','value':'pass'},'axes':axes,'relations':['relation'],'inequalities':[row(1,-1,0),row(-1,1,0)],'effects':[]}
    s['claims']['th']={'contract':'reviewed-affine-joint-envelope-2d-v1','level':'reviewed','value':v,'supports':[[fact_ref(s,'proof')]]}
    return s

def check(s):return preview(s,'th',claim_identity(s['claims']['th']))
class JointTests(unittest.TestCase):
    def test_box_false_hold_joint_success(self):
        s=fixture();r=check(s);self.assertEqual(r['status'],'ELIGIBLE_FOR_REVIEW');self.assertEqual(len(r['vertices']),2)
        s['claims']['box']=copy.deepcopy(s['claims']['th']);s['claims']['box']['contract']='reviewed-affine-validity-envelope-v1'
        for k in ('relations','binding'):del s['claims']['box']['value'][k]
        self.assertEqual(box_preview(s,'box',claim_identity(s['claims']['box']))['status'],'OUTSIDE_CERTIFIED_ENVELOPE')
    def test_point_empty_and_strict(self):
        s=fixture();s['facts']['x']['value'].update(lo='1',hi='1');self.assertEqual(len(check(s)['vertices']),1)
        s['claims']['th']['value']['inequalities'][0]['relation']='<';self.assertEqual(check(s)['status'],'OUTSIDE_CERTIFIED_ENVELOPE')
        s['facts']['y']['value'].update(lo='2',hi='2');self.assertEqual(check(s)['status'],'HOLD_INCONSISTENT_JOINT_DOMAIN')
    def test_missing_mismatched_and_unadmitted(self):
        for k in ('missing','unadmitted','binding','units','float','reversed','proof','axis','strict_relation','relation_axes','stale_pin'):
            with self.subTest(k=k):
                s=fixture();pin=claim_identity(s['claims']['th'])
                if k=='missing':del s['facts']['relation']
                elif k=='unadmitted':s['facts']['relation']['status']='unadmitted'
                elif k=='binding':s['facts']['relation']['binding']='other'
                elif k=='units':s['facts']['x']['value']['unit']='ohm'
                elif k=='float':s['facts']['x']['value']['hi']=2.0
                elif k=='reversed':s['facts']['x']['value']['lo']='3'
                elif k=='proof':s['facts']['proof']['revision']='2'
                elif k=='axis':s['facts']['y']['binding']='other'
                elif k=='strict_relation':s['facts']['relation']['value']['inequalities'][0]['relation']='<'
                elif k=='relation_axes':s['facts']['relation']['value']['axes']['x']['unit']='ohm'
                elif k=='stale_pin':pin='0'*64
                self.assertEqual(preview(s,'th',pin)['status'],'HOLD')
    def test_revisions_and_return(self):
        s=fixture();r=check(s);s['claims']['target']={'contract':'difference bound','value':'pass','level':'reviewed','supports':[r['support']]}
        b=fork(s,'other',{'x':{'quantity':'x','unit':'V','lo':'0','hi':'3'}})
        self.assertEqual(project(b)['target']['status'],'HOLD');n=check(b);self.assertEqual(n['status'],'ELIGIBLE_FOR_REVIEW');self.assertNotEqual(n['instance_sha256'],r['instance_sha256'])
        b['claims']['target']['supports'].append(n['support']);self.assertEqual(project(b)['target']['status'],'SUPPORTED')
        b['claims']['branch_only']={'contract':'difference bound','value':'pass','level':'reviewed','supports':[n['support']]}
        self.assertEqual(return_candidates(s,s,b,['branch_only'])['candidates'][0]['status'],'TARGET_SUPPORT_MISSING')
        self.assertEqual(project(s)['target']['status'],'SUPPORTED')
    def test_multiple_relations_joint_inconsistency(self):
        s=fixture();s['facts']['extra']=copy.deepcopy(s['facts']['relation']);s['facts']['extra']['value']['inequalities']=[row(1,-1,-1)]
        s['claims']['th']['value']['relations'].append('extra');self.assertEqual(check(s)['status'],'HOLD_INCONSISTENT_JOINT_DOMAIN')
    def test_effects(self):
        s=fixture();s['effects']['pending']={'identity':'x','status':'unknown'}
        self.assertEqual(check(s)['unresolved_effects'],['pending']);s['claims']['th']['value']['effects']=['pending'];self.assertEqual(check(s)['status'],'EFFECT_UNRESOLVED')
        s['effects']['pending']['status']='verified';self.assertEqual(check(s)['status'],'EFFECT_BOUND_REVIEW_REQUIRED')
    def test_exact_intersection_vs_integral_grid(self):
        # Triangle x+y<=m with integral bounds and rhs: vertices integral; grid oracle exact.
        n=0
        for x,y,m,a,b in itertools.product(range(1,4),range(1,4),range(-1,5),[-2,1],[-1,2]):
            s=fixture();s['facts']['x']['value']['hi']=str(x);s['facts']['y']['value']['hi']=str(y);s['facts']['relation']['value']['inequalities']=[row(1,1,m)];s['claims']['th']['value']['inequalities']=[row(a,b,1)]
            pts=[(i,j) for i in range(x+1) for j in range(y+1) if i+j<=m];r=check(s)
            if not pts:self.assertEqual(r['status'],'HOLD_INCONSISTENT_JOINT_DOMAIN')
            else:self.assertEqual(F(r['checks'][0]['maximum']),max(a*i+b*j for i,j in pts))
            n+=1
        self.assertEqual(n,216)
if __name__=='__main__':unittest.main()
