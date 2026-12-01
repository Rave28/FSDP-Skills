import copy, sys, unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from rule_semantics import evaluate, minimum_fields, minimal_certificate, load_json, audit, project, ModelError

def rule(i, effect, when=None, overrides=None, atom='notice', period=None):
    r={'id':i,'atom':atom,'effect':effect,'when':when or {},'overrides':overrides or [],'anchor':'synthetic:'+i}
    if period is not None: r['period']=period
    return r

def model(rules, domains=None):
    return {'domains':domains or {'x':[0,1],'y':[0,1]},'atoms':['notice'],'source':rules,'target':copy.deepcopy(rules)}

class Semantics(unittest.TestCase):
    def test_exception_not_permission(self):
        m=model([rule('base','DUTY'),rule('exc','EXEMPT',{'x':[1]},['base'])])
        self.assertEqual(evaluate(m,'source',{'x':1,'y':0})['norms']['notice'],['EXEMPT'])
    def test_silence(self):
        self.assertEqual(evaluate(model([]),'source',{'x':1,'y':0})['norms']['notice'],['UNSPECIFIED'])
    def test_conflict(self):
        m=model([rule('base','DUTY'),rule('contra','FORBIDDEN')])
        self.assertEqual(evaluate(m,'source',{'x':1,'y':0})['norms']['notice'],['CONFLICT','DUTY','FORBIDDEN'])
    def test_exception_to_exception(self):
        m=model([rule('base','DUTY'),rule('exc','EXEMPT',{'x':[1]},['base']),rule('override','DUTY',{'y':[1]},['exc'])])
        self.assertEqual(evaluate(m,'source',{'x':1,'y':1})['norms']['notice'],['DUTY'])
    def test_transitive_priority_inactive_intermediate(self):
        m=model([rule('base','DUTY'),rule('middle','DUTY',{'x':[1]},['base']),rule('top','EXEMPT',{'y':[1]},['middle'])])
        self.assertEqual(evaluate(m,'source',{'x':0,'y':1})['norms']['notice'],['EXEMPT'])
    def test_version_and_availability(self):
        p={'clock':'event','start':10,'end':20,'published':12,'knowledge_clock':'known'}
        m=model([rule('new','DUTY',period=p)],{'event':[9,10,20],'known':[10,12]})
        e=evaluate(m,'source',{'event':10,'known':10})
        self.assertEqual(e['norms']['notice'],['DUTY']); self.assertEqual(e['unavailable_atoms'],['notice'])
        self.assertEqual(evaluate(m,'source',{'event':20,'known':12})['norms']['notice'],['UNSPECIFIED'])
    def test_unknown_partial_not_false(self):
        m=model([rule('base','DUTY'),rule('exc','EXEMPT',{'x':[1]},['base'])])
        p=project(m,'source',{'y':0})
        self.assertEqual(len(p['joint_outcomes']),2)
    def test_nonempty(self):
        m=model([]); m['exclude']=[{}]
        with self.assertRaises(ModelError): audit(m)
    def test_cycle(self):
        m=model([rule('a','DUTY',overrides=['b']),rule('b','EXEMPT',overrides=['a'])])
        with self.assertRaises(ModelError): audit(m)
    def test_unknown_field(self):
        m=model([rule('a','DUTY',{'typo':[1]})])
        with self.assertRaises(ModelError): audit(m)
    def test_unknown_override(self):
        with self.assertRaises(ModelError): audit(model([rule('a','DUTY',overrides=['missing'])]))
    def test_duplicate_rule(self):
        with self.assertRaises(ModelError): audit(model([rule('a','DUTY'),rule('a','EXEMPT')]))
    def test_effective_vs_known_clock(self):
        p={'clock':'event','start':10,'end':20,'published':0,'knowledge_clock':'known'}
        m=model([rule('new','DUTY',period=p)],{'event':[9,10],'known':[10,12]})
        m['target'][0]['period']['clock']='known'
        self.assertEqual(audit(m)['mismatch_worlds'],2)
    def test_permuted_results_same_marginal(self):
        m=model([rule('a','DUTY',{'x':[0]})]); m['target'][0]['when']['x']=[1]
        a=audit(m)
        self.assertTrue(a['joint_sets_equal']); self.assertEqual(a['mismatch_worlds'],4)
    def test_minimum_fields(self):
        ws=[({'x':x,'y':y}, x^y) for x in range(2) for y in range(2)]
        self.assertEqual(minimum_fields(ws,['x','y'])['fields'],['x','y'])
    def test_unobservable_obstruction(self):
        ws=[({'x':0,'reading':'A'},0),({'x':0,'reading':'B'},1)]
        self.assertEqual(minimum_fields(ws,['x'])['status'],'IMPOSSIBLE_IN_CATALOG')
    def test_minimal_certificate(self):
        ws=[({'x':x,'y':y}, x==1 and y==1) for x in range(2) for y in range(2)]
        self.assertEqual(minimal_certificate(ws,{'x':1,'y':1},['x','y'])['fields'],['x','y'])
    def test_certificate_not_mismatch(self):
        ws=[({'x':0},False)]
        with self.assertRaises(ModelError): minimal_certificate(ws,{'x':0},['x'])
    def test_unavailable_not_actionable(self):
        p={"clock":"event","start":10,"end":20,"published":12,"knowledge_clock":"known"}
        m=model([rule("new","DUTY",period=p)],{"event":[10],"known":[10]})
        self.assertEqual(project(m,"source",{})["status"],"BLOCKED_UNAVAILABLE_RULE_IN_COMPATIBLE_WORLD")
    def test_unknown_partial_key(self):
        with self.assertRaises(ModelError): project(model([]),'source',{'z':0})
    def test_duplicate_json(self):
        with self.assertRaises(ModelError): load_json('{"x":1,"x":2}')
if __name__=='__main__': unittest.main()
