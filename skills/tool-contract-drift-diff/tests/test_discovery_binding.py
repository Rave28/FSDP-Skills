import copy,json,sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from discovery_binding import assess,digest

def sample():
    definition={'schema':{'type':'object','properties':{'path':{'type':'string'}},'required':['path']},'effect':'read'}
    intent={'host':'local','scope':'account-A','session':'s1','server':'files','tool':'read','target':'report','arguments':{'path':'report'},'definition_sha256':digest(definition)}
    snapshot={k:intent[k] for k in ('host','scope','session','server')}
    snapshot.update({'revision':'r2','complete':True,'catalog':{'read':definition},'offered':[],'found':{'read':{'definition_sha256':digest(definition),'host':'local','scope':'account-A','session':'s1','server':'files'}}})
    doc={'intent':intent,'snapshot':snapshot,'authority':{'intent_sha256':digest(intent),'snapshot_sha256':digest(snapshot),'state':'permitted'}}
    return doc

def renew(d): d['authority']['snapshot_sha256']=digest(d['snapshot'])
class DiscoveryTests(unittest.TestCase):
    def check(self,d,status,pin=None): self.assertEqual(assess(d,pin or digest(d['intent']))['status'],status)
    def test_fresh(self): self.check(sample(),'READY_FOR_NATIVE_PREFLIGHT')
    def test_changed_intent(self):
        d=sample();p=digest(d['intent']);d['intent']['arguments']['path']='other'; self.check(d,'INTENT_MISMATCH',p)
    def test_unrelated_change(self):
        d=sample();d['snapshot']['catalog']['other']={'new':True};renew(d);self.check(d,'READY_FOR_NATIVE_PREFLIGHT')
    def test_unrelated_change_old_permission(self):
        d=sample();d['snapshot']['catalog']['other']={'new':True};self.check(d,'AUTHORITY_UNRESOLVED')
    def test_changed_definition(self):
        d=sample();d['snapshot']['catalog']['read']['effect']='write';renew(d);self.check(d,'CONTRACT_CHANGED')
    def test_stale_found(self):
        d=sample();d['snapshot']['found']['read']['definition_sha256']='a'*64;renew(d);self.check(d,'REDISCOVER')
    def test_cross_session_found(self):
        d=sample();d['snapshot']['found']['read']['session']='other';renew(d);self.check(d,'REDISCOVER')
    def test_offered(self):
        d=sample();d['snapshot']['found']={};d['snapshot']['offered']=['read'];renew(d);self.check(d,'READY_FOR_NATIVE_PREFLIGHT')
    def test_catalog_only(self):
        d=sample();d['snapshot']['found']={};renew(d);self.check(d,'DISCOVER_REQUIRED')
    def test_partial(self):
        d=sample();d['snapshot']['catalog']={};d['snapshot']['complete']=False;renew(d);self.check(d,'CATALOG_INCOMPLETE')
    def test_absent_complete(self):
        d=sample();d['snapshot']['catalog']={};renew(d);self.check(d,'ABSENT_IN_DECLARED_SCOPE')
    def test_deny(self):
        d=sample();d['authority']['state']='denied';self.check(d,'AUTHORITY_DENIED')
    def test_unknown(self):
        d=sample();d['authority']['state']='unknown';self.check(d,'AUTHORITY_UNRESOLVED')
    def test_other_action_receipt(self):
        d=sample();d['authority']['intent_sha256']='b'*64;self.check(d,'AUTHORITY_UNRESOLVED')
    def test_wrong_scope(self):
        d=sample();d['snapshot']['scope']='other';renew(d);self.check(d,'SCOPE_MISMATCH')
    def test_malformed(self):
        d=sample();d['snapshot']['complete']='yes';self.assertRaises(ValueError,assess,d,digest(d['intent']))
    def test_not_execution(self):
        d=sample();self.assertEqual(assess(d,digest(d['intent']))['execution'],'NOT_EXECUTED')
