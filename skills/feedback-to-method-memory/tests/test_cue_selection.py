import copy,unittest,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from cue_selection import select,digest

def fixture():
    c={'schema_version':1,'scope':{'project':'lab','branch':'work','operation':'plan-repair'},'facts':{'priority_changed':'YES','direct_sufficient':'NO','closed_study':'NO'},'allowed_moves':['rebase','direct','search'],'direct_alternative':'direct'}
    q={'id':'rebase-cue','scope':dict(c['scope']),'move':'rebase','choice_group':'method','when':{'priority_changed':'YES'},'unless':[{'closed_study':'YES'}],'source':'correction-1','observations':[{'unit':'incident-1','verdict':'SUPPORT','regime':'OWNER_REPORTED','when':{'priority_changed':'YES'},'ref':'owner correction'}]}
    return c,[q]
def run(c,q):return select(c,q,digest(c))
def status(r,id='rebase-cue'):return r['cues'][id]['status']
class Cues(unittest.TestCase):
    def test_applicable_optional(self):
        c,q=fixture();r=run(c,q);self.assertEqual(status(r),'OPTIONAL_CANDIDATE');self.assertEqual(r['direct_alternative'],'direct');self.assertFalse(r['automatic_application'])
    def test_unknown_requirement(self):
        c,q=fixture();del c['facts']['priority_changed'];self.assertEqual(status(run(c,q)),'RECOVER_CONTEXT')
    def test_known_false_not_applicable(self):
        c,q=fixture();c['facts']['priority_changed']='NO';self.assertEqual(status(run(c,q)),'NOT_APPLICABLE')
    def test_unknown_exception(self):
        c,q=fixture();del c['facts']['closed_study'];self.assertEqual(status(run(c,q)),'RECOVER_CONTEXT')
    def test_exception(self):
        c,q=fixture();c['facts']['closed_study']='YES';self.assertEqual(status(run(c,q)),'EXCEPTION_MATCH')
    def test_current_rule_wins(self):
        c,q=fixture();c['allowed_moves']=['direct'];self.assertEqual(status(run(c,q)),'NOT_ALLOWED_BY_CURRENT_TASK')
    def test_counterexample_not_outvoted(self):
        c,q=fixture();q[0]['observations'] += [dict(q[0]['observations'][0],unit=f'positive-{i}') for i in range(8)];q[0]['observations'].append({'unit':'negative','verdict':'COUNTER','regime':'LOCAL_CHECKED','when':{},'ref':'counterexample'});r=run(c,q);self.assertEqual(status(r),'REVIEW_COUNTEREVIDENCE');self.assertEqual(r['cues']['rebase-cue']['counter_units'],['negative'])
    def test_unknown_counter_condition(self):
        c,q=fixture();q[0]['observations'].append({'unit':'negative','verdict':'COUNTER','regime':'OWNER_REPORTED','when':{'hidden':'YES'},'ref':'possible negative'});self.assertEqual(status(run(c,q)),'RECOVER_CONTEXT')
    def test_out_of_scope(self):
        c,q=fixture();q[0]['scope']['branch']='other';self.assertEqual(status(run(c,q)),'OUT_OF_SCOPE')
    def test_no_support_no_assumed_benefit(self):
        c,q=fixture();q[0]['observations']=[];self.assertEqual(status(run(c,q)),'UNSUPPORTED_HYPOTHESIS')
    def test_same_incident_not_multiple(self):
        c,q=fixture();q[0]['observations'].append(dict(q[0]['observations'][0],ref='retelling'));r=run(c,q);self.assertEqual(r['cues']['rebase-cue']['support_units'],['incident-1'])
    def test_contradictory_retelling_retained(self):
        c,q=fixture();q[0]['observations'].append(dict(q[0]['observations'][0],verdict='COUNTER'));self.assertEqual(status(run(c,q)),'REVIEW_COUNTEREVIDENCE')
    def test_rival_methods_not_ranked(self):
        c,q=fixture();q.append(dict(q[0],id='other',move='search'));r=run(c,q);self.assertEqual(r['choice_conflicts']['method'],['rebase','search']);self.assertEqual(status(r),'COMPARE_ALTERNATIVES')
    def test_context_pin(self):
        c,q=fixture();h=digest(c);c['facts']['priority_changed']='NO';self.assertRaises(ValueError,select,c,q,h)
    def test_boolean_vs_integer(self):
        c,q=fixture();c['facts']['flag']=True;q[0]['when']={'flag':1};self.assertEqual(status(run(c,q)),'NOT_APPLICABLE')
    def test_counter_in_other_context_not_global(self):
        c,q=fixture();q[0]['observations'].append({'unit':'negative','verdict':'COUNTER','regime':'LOCAL_CHECKED','when':{'priority_changed':'NO'},'ref':'other case'});self.assertEqual(status(run(c,q)),'OPTIONAL_CANDIDATE')
    def test_direct_sufficient_does_not_force_cue(self):
        c,q=fixture();c['facts']['direct_sufficient']='YES';r=run(c,q);self.assertFalse(r['automatic_application']);self.assertEqual(r['direct_alternative'],'direct')
    def test_no_lawful_direct_alternative(self):
        c,q=fixture();c['allowed_moves']=['rebase'];c['direct_alternative']=None;r=run(c,q);self.assertIsNone(r['direct_alternative']);self.assertEqual(status(r),'OPTIONAL_CANDIDATE')
if __name__=='__main__':unittest.main()
