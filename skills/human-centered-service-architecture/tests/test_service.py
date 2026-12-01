import json,sys,unittest,random
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from service import Service,run
ROOT=Path(__file__).resolve().parents[1]
class TestService(unittest.TestCase):
 def test_example(self):
  r=run(json.loads((ROOT/'examples/library-pickup.json').read_text()));t=r['trace'];self.assertEqual(t[1]['after'],t[0]['after']);self.assertEqual(t[2]['reply']['status'],'WAITING');self.assertEqual(t[5]['reply']['status'],'HELD');self.assertEqual(t[7]['reply']['status'],'COLLECTED');self.assertEqual(t[8]['reply']['collection'],'NOT_AUTHORIZED_BY_CURRENT_STATE');self.assertEqual(t[-1]['reply']['status'],'EXPIRED');self.assertEqual(r['final']['uncommitted_stock'],1)
 def test_retry_conflict(self):
  s=Service(1,[1,1]);s.apply(dict(op='request',id='r',slot=0));snap=s.snapshot();self.assertEqual(s.apply(dict(op='request',id='r',slot=1))['status'],'REQUEST_ID_CONFLICT');self.assertEqual(s.snapshot(),snap)
 def test_no_ghost(self):
  s=Service(0,[2]);self.assertEqual(s.apply(dict(op='status',id='x'))['status'],'UNKNOWN_NO_COMMITMENT');self.assertEqual(s.apply(dict(op='request',id='x',slot=0))['status'],'WAITING')
 def test_late(self):
  s=Service(1,[1,1]);s.advance(1);self.assertEqual(s.apply(dict(op='request',id='x',slot=0))['status'],'EXPIRED')
 def test_cancel_collected(self):
  s=Service(1,[1]);s.apply(dict(op='request',id='a',slot=0));s.apply(dict(op='collect',id='a'));self.assertEqual(s.apply(dict(op='cancel',id='a'))['status'],'COLLECTED');self.assertEqual(s.held(),1)
 def test_bad_input(self):self.assertRaises(ValueError,Service,1,[True])
 def test_many_traces(self):
  rng=random.Random(16)
  for _ in range(100):
   s=Service(rng.randrange(4),[rng.randrange(3) for _ in range(3)])
   for j in range(50):
    op=rng.choice(['request','cancel','collect','status','advance']);i=str(rng.randrange(8));e={'op':op,'id':i,'slot':rng.randrange(3),'to':rng.randrange(s.now,4)};s.apply(e);s.check()
    # Independent recount from public records.
    v=s.snapshot();rs=v['records'];self.assertEqual(v['uncommitted_stock'],s.stock-sum(x['status'] in ['COLLECTED','HELD'] for x in rs));self.assertGreaterEqual(v['uncommitted_stock'],0)
    for k,c in enumerate(s.slots):self.assertLessEqual(sum(x['slot']==k and x['status'] in ['COLLECTED','HELD'] for x in rs),c)
