import sqlite3,sys,tempfile,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from semantic_commit import init,read,change,proposal,commit,strict_guard
from protected_view import Slot,propose,apply

class EffectTransfer(unittest.TestCase):
    def test_work_order_repair_preserves_other_current_slot(self):
        old=(Slot('instruction',False,'inspect weekly'),Slot('rated-power',True,'80W'),Slot('receipt',False,'old receipt'))
        p=propose(old,'instruction','inspect daily',['rated-power'])
        new=(old[0],old[1],Slot('receipt',False,'new receipt'))
        s,after=apply(new,p,target='instruction',required_deps=['rated-power'])
        self.assertEqual(s,'PROPOSED');self.assertEqual(after[1:],new[1:]);self.assertEqual(after[0].text,'inspect daily')
        self.assertEqual(apply((new[0],Slot('rated-power',True,'50W'),new[2]),p,target='instruction',required_deps=['rated-power'])[0],'HOLD')
        self.assertEqual(apply(new,propose(old,'instruction','inspect daily',[]),target='instruction',required_deps=['rated-power'])[0],'HOLD')
    def test_effect_relative_vs_direct_atomic_reread(self):
        # New synthetic allocation request 54, with independently revised resource use.
        for updates,expected in [({'reserved':43},True),({'reserved':48},False),({'capacity':94,'reserved':40},True),({'allocated':28},False),({'scope':'second'},False),({'note':'new'},True)]:
            with self.subTest(updates=updates),tempfile.TemporaryDirectory() as d:
                path=Path(d)/'fixture.sqlite';init(path);base=read(path);intent=proposal(base,54);change(path,**updates);before=read(path)
                # Strong direct oracle: exact effect against ALL current required bindings, not old snapshot equality.
                direct=(before['allocated']==base['allocated'] and before['target_epoch']==base['target_epoch'] and before['scope']==base['scope'] and before['policy_version']==base['policy_version'] and 54+before['reserved']<=before['capacity'])
                self.assertEqual(direct,expected);status=commit(path,intent);after=read(path)
                self.assertEqual(status=='COMMITTED',direct)
                self.assertEqual(after,dict(before,allocated=54,target_epoch=before['target_epoch']+1) if direct else before)
    def test_target_and_policy_aba(self):
        for fields in [('allocated',31,30),('scope','other','fixture')]:
            with self.subTest(fields=fields),tempfile.TemporaryDirectory() as d:
                p=Path(d)/'fixture.sqlite';init(p);req=proposal(read(p),52);name,x,y=fields;change(p,**{name:x});change(p,**{name:y});before=read(p)
                self.assertNotEqual(commit(p,req),'COMMITTED');self.assertEqual(read(p),before)
    def test_triggered_unexpected_mutation_rolls_back(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'fixture.sqlite';init(p);req=proposal(read(p),51);before=read(p)
            with sqlite3.connect(p) as c:c.execute("CREATE TRIGGER unexpected AFTER UPDATE OF allocated ON allocation BEGIN UPDATE allocation SET note='bad' WHERE id=1; END")
            self.assertEqual(commit(p,req),'HOLD_POSTCONDITION');self.assertEqual(read(p),before)
if __name__=='__main__':unittest.main()
