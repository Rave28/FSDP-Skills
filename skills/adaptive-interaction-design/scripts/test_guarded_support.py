import unittest,copy,itertools
from fractions import Fraction as F
from cognitive_workspace import fact_ref,claim_identity,project
from guarded_support import preview

def fixture():
    scope={'project':'p','workspace':'w','goal':'g'}
    def fact(v):return {'value':v,'source':'fixture','revision':'1','status':'admitted','kind':'domain_premise'}
    s={'schema':1,'scope':scope,'branch':'main','mode':'actual','facts':{'proof':fact('reviewed theorem'),'x':fact({'quantity':'error','unit':'ohm','lo':'0','hi':'2'}),'y':fact({'quantity':'offset','unit':'ohm','lo':'1','hi':'3'})},'claims':{},'effects':{},'planning':{},'rules':[]}
    s['claims']['theorem']={'contract':'reviewed-affine-validity-envelope-v1','level':'reviewed','value':{'scope':scope,'assertion':{'contract':'guarantee','value':'conditional'},'axes':{'x':{'quantity':'error','unit':'ohm'},'y':{'quantity':'offset','unit':'ohm'}},'inequalities':[{'coefficients':{'x':'2','y':'-1'},'rhs':'3','relation':'<='}],'effects':[]},'supports':[[fact_ref(s,'proof')]]}
    return s,claim_identity(s['claims']['theorem'])

class GuardTests(unittest.TestCase):
    def test_exact_new_support(self):
        s,p=fixture();r=preview(s,'theorem',p);self.assertEqual(r['status'],'ELIGIBLE_FOR_REVIEW');self.assertEqual(r['checks'][0]['maximum'],'3')
        old=copy.deepcopy(s);s['facts']['x']['value']['hi']='1';s['facts']['x']['revision']='2';n=preview(s,'theorem',p)
        self.assertNotEqual(n['instance_sha256'],r['instance_sha256']);self.assertEqual(n['assertion'],r['assertion']);self.assertEqual(old['facts']['x']['value']['hi'],'2');self.assertEqual(n['support'][1],fact_ref(s,'x'))
    def test_boundary_strict(self):
        s,p=fixture();s['claims']['theorem']['value']['inequalities'][0]['relation']='<';p=claim_identity(s['claims']['theorem']);self.assertEqual(preview(s,'theorem',p)['status'],'OUTSIDE_CERTIFIED_ENVELOPE')
    def test_scope_proof_axis_and_pin(self):
        for variant in ['scope','proof','axis','pin','unit','missing','float','reverse']:
            with self.subTest(variant=variant):
                s,p=fixture()
                if variant=='scope':s['scope']={**s['scope'],'goal':'different'}
                elif variant=='proof':s['facts']['proof']['revision']='2'
                elif variant=='axis':s['facts']['x']['status']='unadmitted'
                elif variant=='pin':p='0'*64
                elif variant=='unit':s['facts']['x']['value']['unit']='volt'
                elif variant=='missing':del s['facts']['x']
                elif variant=='float':s['facts']['x']['value']['hi']=1.5
                else:s['facts']['x']['value']['lo']='3'
                self.assertEqual(preview(s,'theorem',p)['status'],'HOLD')
    def test_effect_independence(self):
        s,p=fixture();s['effects']['unrelated']={'identity':'a','status':'unknown'};r=preview(s,'theorem',p);self.assertEqual(r['status'],'ELIGIBLE_FOR_REVIEW');self.assertEqual(r['unresolved_effects'],['unrelated'])
        s['claims']['theorem']['value']['effects']=['unrelated'];p=claim_identity(s['claims']['theorem']);self.assertEqual(preview(s,'theorem',p)['status'],'EFFECT_UNRESOLVED')
        s['effects']['unrelated']['status']='verified';self.assertEqual(preview(s,'theorem',p)['status'],'EFFECT_BOUND_REVIEW_REQUIRED')
    def test_box_corner_oracle(self):
        n=0
        for a,b,x,y in itertools.product([-2,-1,1,2],[-2,-1,1,2],range(3),range(3)):
            s,p=fixture();s['facts']['x']['value']['hi']=str(x);s['facts']['y']['value']['hi']=str(y+1)
            s['claims']['theorem']['value']['inequalities'][0]['coefficients']={'x':str(a),'y':str(b)};p=claim_identity(s['claims']['theorem']);r=preview(s,'theorem',p)
            direct=max(a*i+b*j for i in [0,x] for j in [1,y+1]);self.assertEqual(F(r['checks'][0]['maximum']),direct);self.assertEqual(r['status']=='ELIGIBLE_FOR_REVIEW',direct<=3);n+=1
        self.assertEqual(n,144)
    def test_hypothetical_not_admitted_into_actual(self):
        from cognitive_workspace import fork
        s,p=fixture();b=fork(s,'trial',{'x':{'quantity':'error','unit':'ohm','lo':'0','hi':'1'}});r=preview(b,'theorem',p);self.assertEqual(r['basis'],'scenario');self.assertEqual(r['admission'],'DRAFT_ONLY_REVIEW_REQUIRED')

if __name__=='__main__':unittest.main()
